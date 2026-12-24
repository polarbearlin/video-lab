// 纯代码出图管线：HDR 多次采样累积（抗锯齿 + 运动模糊 + 柔光）→ 泛光 → 电影色调 → 1080×1920
const GLX = (() => {
  const q = new URLSearchParams(location.search), RW = +(q.get('w') || 720), RH = RW * 16 / 9, cv = document.createElement('canvas'); cv.width = RW; cv.height = RH;
  const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false }); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear');
  const VS = '#version 300 es\nin vec2 p;out vec2 uv;void main(){uv=p*.5+.5;gl_Position=vec4(p,0,1);}';
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o) + '\n' + s.split('\n').map((l, i) => i + 1 + ': ' + l).filter((l, i) => gl.getShaderInfoLog(o).includes(':' + (i + 1) + ':')).join('\n')); return o; };
  const vs = sh(gl.VERTEX_SHADER, VS); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  const prog = fs => { const P = gl.createProgram(); gl.attachShader(P, vs); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;precision highp int;in vec2 uv;out vec4 O;\n' + fs)); gl.bindAttribLocation(P, 0, 'p'); gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(P)); const U = {}; return { P, l: n => U[n] ??= gl.getUniformLocation(P, n) }; };
  const tex = (w, h, i = gl.RGBA16F, f = gl.RGBA, t = gl.HALF_FLOAT, d = null, flt = gl.LINEAR) => { const x = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, x); gl.texImage2D(gl.TEXTURE_2D, 0, i, w, h, 0, f, t, d); for (const [a, b] of [[gl.TEXTURE_MIN_FILTER, flt], [gl.TEXTURE_MAG_FILTER, flt], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, a, b); return x; };
  const target = (w, h) => { w = Math.max(1, Math.round(w)); h = Math.max(1, Math.round(h)); const t = tex(w, h), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }; };
  const set = (p, o) => { let u = 0; for (const k in o) { const v = o[k], l = p.l(k); if (v && v.tex) { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, v.tex); gl.uniform1i(l, u++); } else if (Array.isArray(v)) gl[`uniform${v.length}fv`](l, v); else gl.uniform1f(l, v); } };
  const go = (p, o, dst, blend) => { gl.useProgram(p.P); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.viewport(0, 0, dst ? dst.w : RW, dst ? dst.h : RH); set(p, o); if (blend) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); } else gl.disable(gl.BLEND); gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const acc = target(RW, RH), mip = [2, 4, 8, 16, 32, 64].map(k => target(RW / k, RH / k)), up = mip.map(m => target(m.w, m.h));
  const DN = prog(`uniform sampler2D s;uniform vec2 px;uniform float th;void main(){vec3 c=texture(s,uv).rgb*4.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,i%2==0?-1.:1.);c+=texture(s,uv+o*px).rgb*2.;}c+=texture(s,uv+vec2(2,0)*px).rgb+texture(s,uv-vec2(2,0)*px).rgb+texture(s,uv+vec2(0,2)*px).rgb+texture(s,uv-vec2(0,2)*px).rgb;c/=16.;if(th>0.){float l=max(c.r,max(c.g,c.b));c*=smoothstep(th*.4,th*1.6,l);c=min(c,vec3(12.));}O=vec4(c,1);}`);
  const UP = prog(`uniform sampler2D a,b;uniform vec2 px;uniform float k;void main(){vec3 c=vec3(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)c+=texture(b,uv+vec2(x,y)*px).rgb*float((2-abs(x))*(2-abs(y)));O=vec4(texture(a,uv).rgb+c/16.*k,1);}`);
  const FIN = prog(`uniform sampler2D s,b;uniform vec2 R;uniform float seed,bl,ex,vig,sat;float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 q=uv-.5;vec2 ca=q*dot(q,q)*.0045;vec3 c=vec3(texture(s,uv+ca).r,texture(s,uv).g,texture(s,uv-ca).b)+texture(b,uv).rgb*bl;c*=ex*(1.-vig*smoothstep(.12,.62,dot(q*vec2(.9,.72),q*vec2(.9,.72))*2.6));c=aces(c);float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sat);c=pow(c,vec3(1./2.2));c+=(vec3(-.006,.001,.010))*(1.-smoothstep(0.,.35,l));
float g=h(gl_FragCoord.xy+seed*7.13)+h(gl_FragCoord.xy*1.31+seed*3.7)-1.;c+=g*.020*(1.-.6*l);O=vec4(clamp(c,0.,1.),1);}`);
  const hal = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = i / b | 0; } return r; };
  // 相机：ro 位置、ta 目标、fov 竖直视角（度）
  const cam = (ro, ta, fov, roll = 0) => { const s = (a, b) => a.map((v, i) => v - b[i]), n = v => { const l = Math.hypot(...v); return v.map(k => k / l); }, x = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; const w = n(s(ta, ro)), u = n(x([Math.sin(roll), Math.cos(roll), 0], w)), v = x(w, u), F = 1 / Math.tan(fov * Math.PI / 360); return { ro, u, v, w, F }; };
  const proj = (c, p) => { const d = p.map((v, i) => v - c.ro[i]), k = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], z = k(d, c.w); return { x: 540 + k(d, c.u) / z * c.F * 960, y: 960 - k(d, c.v) / z * c.F * 960, z, k: c.F * 960 / z }; };
  // shot(t) 返回 {prog, uni, cam}；n 次子采样，快门 180°
  function render(shot, t, n, post = {}) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, acc.f); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    for (let i = 0; i < n; i++) { const tt = t + ((i + .5) / n - .5) / 48, s = shot(tt), c = s.cam; go(s.prog, { ...s.uni, R: [RW, RH], T: s.uni.__T ?? tt, seed: i + Math.round(t * 24) * 16, inv: 1 / n, jit: [hal(i + 1, 2) - .5, hal(i + 1, 3) - .5], ro: c.ro, cu: c.u, cv: c.v, cw: c.w, F: c.F }, acc, true); }
    let src = acc; mip.forEach((m, i) => { go(DN, { s: { tex: src.t }, px: [1 / src.w, 1 / src.h], th: i ? 0 : (post.th ?? .9) }, m); src = m; });
    let b = mip[mip.length - 1]; for (let i = mip.length - 2; i >= 0; i--) { go(UP, { a: { tex: mip[i].t }, b: { tex: b.t }, px: [1 / b.w, 1 / b.h], k: post.spread ?? .85 }, up[i]); b = up[i]; }
    go(FIN, { s: { tex: acc.t }, b: { tex: b.t }, R: [RW, RH], seed: Math.round(t * 24) % 97, bl: post.bl ?? .22, ex: post.ex ?? 1, vig: post.vig ?? .55, sat: post.sat ?? 1.06 }, null); gl.finish(); return cv;
  }
  const LIB = `uniform vec2 R,jit;uniform float T,seed,inv,F;uniform vec3 ro,cu,cv,cw;
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float h1(float n){return fract(sin(n*127.1)*43758.5453);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float fb3(vec2 p){float s=0.,a=.55;for(int i=0;i<3;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float rn(float k){uvec3 v=uvec3(gl_FragCoord.xy,uint(seed)*7u+uint(k)*131u)*uvec3(1597334677u,3812015801u,2798796415u);uint n=(v.x^v.y^v.z)*1597334677u;n^=n>>16;n*=2246822519u;n^=n>>13;return float(n)/4294967295.;}
vec3 ray(){vec2 u=((gl_FragCoord.xy+jit)*2.-R)/R.y;return normalize(cu*u.x+cv*u.y+cw*F);}
void outc(vec3 c){O=vec4(min(max(c,0.),vec3(30.))*inv,1);}
float wv(vec2 p,int n){float it=0.,f=.55,s=1.1,w=1.,sw=0.,sm=0.;for(int i=0;i<n;i++){vec2 d=vec2(sin(it),cos(it));float x=dot(d,p)*f+T*s;float v=exp(sin(x)-1.);p-=d*v*cos(x)*w*.36;sm+=v*w;sw+=w;w*=.82;f*=1.19;s*=1.07;it+=1232.399963;}return sm/sw;}
vec2 bx(vec3 o,vec3 d,vec3 c,vec3 h){vec3 m=1./d,n=m*(o-c),k=abs(m)*h;vec3 a=-n-k,b=-n+k;return vec2(max(max(a.x,a.y),a.z),min(min(b.x,b.y),b.z));}
float glow(vec3 o,vec3 d,vec3 l,float t){vec3 q=o-l;float b=dot(d,q),h=sqrt(max(dot(q,q)-b*b,1e-4));return (atan((t+b)/h)-atan(b/h))/h;}
float cap(vec3 p,vec3 a,vec3 b,float r){vec3 q=p-a,e=b-a;return length(q-e*clamp(dot(q,e)/dot(e,e),0.,1.))-r;}
float cone2(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,e=b-a;float h=clamp(dot(q,e)/dot(e,e),0.,1.);return length(q-e*h)-mix(r,s,h);}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float bo(vec3 p,vec3 h){vec3 q=abs(p)-h;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
`;
  const SKY = `uniform vec3 mD;
// 天空：月亮、银边云、层叠远山、村庄灯火
vec3 sky(vec3 d,float dk){float y=max(d.y,0.);vec3 c=mix(vec3(.030,.058,.092),vec3(.0035,.0085,.020),pow(clamp(y*2.1,0.,1.),.62));float m=max(dot(d,mD),0.);
 vec2 cp=d.xz/(d.y+.20)*1.05+vec2(T*.006,0);float k=fbm(cp),k2=fbm(cp+mD.xz*.10+7.*0.),cl=smoothstep(.44,.80,k);float ed=clamp((k-k2)*3.+.5,0.,1.);
 vec3 mc=vec3(1.,.93,.80);c=mix(c,vec3(.016,.026,.040)+mc*(.055+.42*ed*(1.-cl*.65))*pow(m,7.)*(.35+.65*y*3.),cl*.86);
 c+=(mc*(pow(m,3000.)*.35+pow(m,260.)*.10)+vec3(.40,.62,.95)*pow(m,26.)*.055)*(1.-.55*cl);
 float md=length(cross(d,mD))/.0235;c+=dk*mc*3.4*smoothstep(1.03,.97,md)*step(0.,m)*(1.-.34*smoothstep(.42,.72,fbm((d.xy-mD.xy)*62.+3.)))*(1.-.72*cl);
 if(d.y<.12){float x=d.x/d.z;for(int i=0;i<3;i++){float f=float(i),hh=(.050-.013*f)*(.42+.9*fb3(vec2(x*(3.2+f*1.7)+f*9.3,f*3.)))+.010*ns(vec2(x*46.,f));float mist=exp(-max(d.y,0.)*(70.-14.*f));vec3 rc=mix(vec3(.013,.023,.036)*(1.1-.33*f),vec3(.036,.062,.092),mist*(.85-.27*f));c=mix(c,rc,smoothstep(.0008,-.0008,d.y-hh));}}
 return c;}
`;
  const wvJS = (px, py, T, n = 8) => { let it = 0, f = .55, s = 1.1, w = 1, sw = 0, sm = 0; for (let i = 0; i < n; i++) { const dx = Math.sin(it), dy = Math.cos(it), x = (dx * px + dy * py) * f + T * s, v = Math.exp(Math.sin(x) - 1), k = v * Math.cos(x) * w * .36; px -= dx * k; py -= dy * k; sm += v * w; sw += w; w *= .82; f *= 1.19; s *= 1.07; it += 1232.399963; } return sm / sw; };
  return { gl, prog, tex, render, cam, proj, LIB, SKY, wvJS, RW, RH };
})();
