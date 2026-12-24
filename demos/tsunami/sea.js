// 海面着色器：夜海 / 晨海 / 俯视 / 浪墙，一套代码换参数。波形用 exp(sin) 叠加并逐层拖拽相位（思路来自 afl_ext 的 MIT 海面示例，自行实现）。
const Sea = (() => {
  const W = 540, H = 960, cv = document.createElement('canvas'); cv.width = W; cv.height = H;
  const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
  const VS = `#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0,1);}`;
  const FS = `#version 300 es
precision highp float;out vec4 O;
uniform vec2 R;uniform float T,fov,amp,fog,wz,wh,ww,band,bandA,moonS,cloud,foam,rough;uniform vec3 ro,skT,skH,deep,scat,mD,mC;uniform vec2 ang;
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
float wv(vec2 p,int n){float it=0.,f=.55,s=1.1,w=1.,sw=0.,sm=0.;for(int i=0;i<n;i++){vec2 d=vec2(sin(it),cos(it));float x=dot(d,p)*f+T*s;float v=exp(sin(x)-1.);p-=d*v*cos(x)*w*.36;sm+=v*w;sw+=w;w*=.82;f*=1.19;s*=1.07;it+=1232.399963;}return sm/sw;}
float wall(vec2 p){if(wh<=0.)return 0.;float e=wz+3.*sin(p.x*.045)+5.*(ns(p*vec2(.05,.02)+3.)-.5);float k=smoothstep(e,e+ww,p.y);return wh*k*(1.+.10*(ns(vec2(p.x*.09,T*.25))-.5)+.05*(ns(vec2(p.x*.5,T*.6))-.5));}
float hh(vec2 p,int n){float w=wall(p);if(wh<=0.)return (wv(p,n)-.42)*amp;float k=clamp(w/wh,0.,1.);return (wv(p,n)-.42)*amp*(1.-.93*smoothstep(.0,.25,k))+w+.55*k*(ns(vec2(p.x*.55,T*.5))+.5*ns(vec2(p.x*1.7,T*.9))-.75);}
float disc=1.;vec3 sky(vec3 d){float y=max(d.y,0.);vec3 c=mix(skH,skT,pow(clamp(y*1.9,0.,1.),.55));float m=max(dot(d,mD),0.);
 float cl=smoothstep(.42,.86,fbm(d.xz/(d.y+.16)*1.3+vec2(T*.01,0)));c=mix(c,skH*.9+mC*.12*pow(m,3.),cl*cloud);
 c+=mC*(disc*smoothstep(.99982-.0009*moonS,.99992-.0009*moonS,m)*1.3+pow(m,900./moonS)*.35+pow(m,40.)*.10)*(1.-.6*cl*cloud);return c;}
void main(){vec2 u=(gl_FragCoord.xy*2.-R)/R.y;vec3 d=normalize(vec3(u*tan(fov*.5),1.));
 float cp=cos(ang.x),sp=sin(ang.x);d=vec3(d.x,d.y*cp+d.z*sp,-d.y*sp+d.z*cp);float cy=cos(ang.y),sy=sin(ang.y);d=vec3(d.x*cy+d.z*sy,d.y,-d.x*sy+d.z*cy);
 disc=0.;vec3 c=sky(d);disc=1.;vec3 mv=vec3(mD.x*cy-mD.z*sy,mD.y,mD.x*sy+mD.z*cy);mv=vec3(mv.x,mv.y*cp-mv.z*sp,mv.y*sp+mv.z*cp);vec2 mu=mv.xy/mv.z/tan(fov*.5);float md=length(u-mu)/(.044*sqrt(moonS)/tan(fov*.5));c+=mC*1.25*smoothstep(1.02,.97,md)*(1.-.22*smoothstep(.45,.75,fbm((u-mu)*26.+4.)));float top=amp*.75+wh*1.1;float t=0.,tp=0.;bool hit=false;
 if(ro.y>top&&d.y<0.)t=(top-ro.y)/d.y;
 if(d.y<0.||wh>0.){tp=t;for(int i=0;i<90;i++){vec3 q=ro+d*t;float h=q.y-hh(q.xz,8);if(h<.0012*t+.002){hit=true;break;}tp=t;t+=max(h*.55,.004*t+.004);if(t>fog*7.||(q.y>top&&d.y>0.))break;}}
 if(hit&&wh>0.){float a=tp,b=t;for(int i=0;i<14;i++){float m=.5*(a+b);vec3 q=ro+d*m;if(q.y<hh(q.xz,8))b=m;else a=m;}t=b;}
 if(hit){vec3 q=ro+d*t;float e=.003*t+.012;int n=22;float h=hh(q.xz,n);vec3 N=normalize(vec3(h-hh(q.xz+vec2(e,0),n),e,h-hh(q.xz+vec2(0,e),n)));
  N=normalize(mix(N,vec3(0,1,0),clamp(t/(fog*2.6),0.,.8)*(1.-step(.001,wh)*.7)));
  vec3 r=reflect(d,N);r.y=abs(r.y);float F=.03+.97*pow(1.-max(dot(N,-d),0.),5.);
  float wk=wh>0.?clamp(wall(q.xz)/wh,0.,1.):0.;
  float th=clamp((h-wall(q.xz))/amp+.45,0.,1.);
  vec3 w=deep+scat*(.10+.5*th*th)*(.5+.5*max(dot(N,mD),0.));
  if(wk>0.02){float st=fbm(vec2(q.x*1.1,q.y*.16-T*.5)),s3=fbm(vec2(q.x*3.2,q.y*.35-T*1.1)),s2=fbm(q.xy*vec2(.16,.10)+3.);
   w=deep*1.2+scat*(.08+1.05*pow(wk,4.))*(.35+.9*st);w+=(skH*.8+mC*.10)*smoothstep(.52,.78,s3*.6+st*.4)*smoothstep(.05,.9,wk)*.8;w*=.45+1.*s2;}
  c=mix(w,sky(r),F*(wk>.02?.45:.92));
  float sp2=pow(max(dot(r,mD),0.),rough);c+=mC*sp2*1.6;
  float fm=0.;if(wh>0.){float g=fbm(q.xy*vec2(1.5,1.3)+vec2(0,T*1.3)),g2=fbm(q.xy*vec2(6.,4.)+vec2(0,T*3.));fm=smoothstep(.80,1.0,wk+.42*(g-.5))*(.35+1.1*g2);fm=max(fm,smoothstep(.10,.0,abs(wk-.03))*step(.004,wk)*(.2+.9*g2)*.8);fm=clamp(fm,0.,1.);}
  fm=max(fm,foam*smoothstep(.62,.9,th)*smoothstep(.45,.75,fbm(q.xz*1.7)));c=mix(c,skH*1.15+mC*.22,fm*.72);
  if(bandA>0.){float b=exp(-pow((q.z-band)/26.,2.));c+=(scat*.9+mC*.10)*b*bandA*(.55+.45*th);}
  c=mix(c,skH,1.-exp(-pow(t/fog,1.6)));}
 c=c/(1.+c*.28);O=vec4(pow(max(c,0.),vec3(.4545)),1.);}`;
  const sh = (k, s) => { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(o)); return o; };
  const P = gl.createProgram(); gl.attachShader(P, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(P, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(P); gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  const a = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0); gl.viewport(0, 0, W, H);
  const U = {}, loc = n => U[n] ??= gl.getUniformLocation(P, n), nz = v => { const l = Math.hypot(...v); return v.map(k => k / l); };
  const base = { fov: 1, amp: .8, fog: 90, wz: 0, wh: 0, ww: 10, band: 0, bandA: 0, moonS: 1, cloud: .7, foam: .3, rough: 260, ro: [0, 2.2, 0], ang: [0, 0] };
  const looks = {
    night: { skT: [.004, .010, .026], skH: [.030, .058, .098], deep: [.003, .010, .020], scat: [.018, .075, .125], mC: [.95, .90, .78], mD: nz([-.16, .30, 1]) },
    dawn: { skT: [.16, .20, .26], skH: [.52, .50, .47], deep: [.030, .050, .062], scat: [.09, .15, .17], mC: [.95, .80, .62], mD: nz([.5, .16, 1]) },
    top: { skT: [.012, .034, .066], skH: [.05, .10, .16], deep: [.004, .018, .036], scat: [.022, .085, .14], mC: [.34, .40, .46], mD: nz([-.30, .62, .9]) } };
  function draw(look, o, T) {
    const s = { ...base, ...looks[look], ...o, T };
    gl.uniform2f(loc('R'), W, H);
    for (const k in s) { const v = s[k]; if (Array.isArray(v)) v.length === 3 ? gl.uniform3fv(loc(k), v) : gl.uniform2fv(loc(k), v); else gl.uniform1f(loc(k), v); }
    gl.drawArrays(gl.TRIANGLES, 0, 3); gl.finish(); return cv;
  }
  // 和着色器同一套相机：世界坐标 → 1080×1920 屏幕坐标
  function proj(p, o) {
    const s = { ...base, ...o }, cp = Math.cos(s.ang[0]), sp = Math.sin(s.ang[0]), cy = Math.cos(s.ang[1]), sy = Math.sin(s.ang[1]);
    let x = p[0] - s.ro[0], y = p[1] - s.ro[1], z = p[2] - s.ro[2]; const x1 = x * cy - z * sy, z1 = x * sy + z * cy, y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp, k = 960 / Math.tan(s.fov / 2) / z2;
    return { x: 540 + x1 * k, y: 960 - y2 * k, k, z: z2 };
  }
  return { draw, proj };
})();
