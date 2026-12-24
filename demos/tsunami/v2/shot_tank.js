// 镜头二：两只玻璃水槽，同一道浪，只改海湾宽窄。水面高度直接读 sim.py 的浅水方程结果
const ShotTank = (() => {
  const FS = GLX.LIB + `
uniform sampler2D D;uniform float k0,k1;
const float HW=.64,LZ=4.7,SW=.42,GAP=.80,TOP=1.16;
vec4 dat(float z){return texture(D,vec2(clamp(z/LZ,0.,1.)*(95./96.)+.5/96.,.5));}
float bw(float z){return dat(z).y;}
float ter(vec2 p,int id){vec4 q=dat(p.y);float b=q.x+.006*(ns(p*9.)-.5);if(id==0)return b;
 float w=HW*q.y,dd=abs(p.x)-w+.05*(fb3(p*3.1+3.)-.5)*smoothstep(1.,.7,q.y);float top=.93+.085*(fb3(p*vec2(2.2,1.7)+7.)-.35)+.02*(ns(p*17.)-.5);return mix(b,top,smoothstep(-.012,.075,dd)*step(q.y,.995));}
float wat(vec2 p,int id){vec4 q=dat(p.y);float e=id==0?q.z:q.w;return SW+e*.125+.0016*(ns(p*vec2(7.,10.)+T*.9)+ns(p*vec2(15.,19.)-T*1.3)-1.)*smoothstep(0.,.6,LZ-p.y);}
float sb(vec3 d,vec3 c,vec3 ux,vec2 h,float s){vec3 w=normalize(c),u=normalize(ux-w*dot(ux,w)),v=cross(w,u);float z=dot(d,w);if(z<.05)return 0.;vec2 q=abs(vec2(dot(d,u),dot(d,v))/z)-h;return smoothstep(s,-s,max(q.x,q.y));}
vec3 env(vec3 d){vec3 c=vec3(.004,.006,.010)*(1.+d.y);c+=vec3(.75,.90,1.)*2.4*sb(d,vec3(-.55,1.,.75),vec3(1,0,0),vec2(.42,.12),.05);c+=vec3(.55,.80,1.)*1.1*sb(d,vec3(.1,1.,-.35),vec3(1,0,0),vec2(.7,.10),.10);c+=vec3(1.,.60,.26)*1.8*sb(d,vec3(1.,.45,.5),vec3(0,1,0),vec2(.5,.07),.06);c+=vec3(.20,.50,.8)*.7*sb(d,vec3(-1.,.28,.1),vec3(0,1,0),vec2(.6,.10),.10);return c;}
vec3 tint(int id){return id==0?vec3(.10,.42,1.):vec3(.06,.86,.84);}
vec3 rock(vec3 p,int id,float wl){vec2 e=vec2(.012,0);float h=ter(p.xz,id);vec3 n=normalize(vec3(h-ter(p.xz+e.xy,id),e.x,h-ter(p.xz+e.yx,id)));float g=fb3(p.xz*vec2(11.,13.)+p.y*9.);vec3 a=mix(vec3(.030,.030,.032),vec3(.125,.115,.105),g);a*=.75+.4*ns(vec2(p.x*3.,p.y*46.));if(n.y>.72)a=mix(a,vec3(.030,.042,.030)*(.35+1.3*fb3(p.xz*vec2(16.,14.))),smoothstep(.72,.95,n.y)*step(.80,p.y));
 vec3 c=a*(vec3(.80,.92,1.)*2.0*max(dot(n,normalize(vec3(-.45,.85,.55))),0.)+vec3(1.,.55,.24)*1.1*max(dot(n,normalize(vec3(.9,.4,.35))),0.)+vec3(.05,.07,.10));c+=a*tint(id)*2.2*exp(-abs(p.y-wl)*13.);
 if(id==1&&p.y>.80){vec2 g2=p.xz*vec2(9.,7.),i=floor(g2),f=fract(g2)-.5;float on=step(.70,hash(i+2.))*smoothstep(2.3,.3,p.z)*smoothstep(HW*.75,.12,abs(p.x));float r=length(f-(vec2(hash(i),hash(i+5.))-.5)*.5);c+=vec3(1.,.58,.22)*on*(exp(-r*r*160.)*5.+exp(-r*r*14.)*.22);}
 return c;}
vec3 vol(vec3 p,vec3 d,int id,vec3 b0,vec3 b1,float eta){float t=.004,hit=0.;vec3 q=p;for(int i=0;i<26;i++){q=p+d*t;if(any(lessThan(q,b0))||any(greaterThan(q,b1))||q.y>wat(q.xz,id)+.02)break;float h=q.y-ter(q.xz,id);if(h<.004){hit=1.;break;}t+=max(h*.55,.02);}
 vec3 tc=tint(id),ab=exp(-t*(vec3(2.4,1.0,.75)));float sh=exp(-(wat(p.xz,id)-p.y)*2.2);vec3 s=tc*(.016+.105*sh)*(1.-exp(-t*2.6));
 float ca=0.;for(int i=0;i<2;i++){float f=float(i);vec3 m=p+d*(t*(.25+.5*f));vec2 cq=vec2(m.x*5.+m.y*1.6+f*3.,m.z*5.-m.y*1.2+T*.30);float u=1.-abs(2.*fb3(cq+.6*ns(cq*1.7+T*.2))-1.);ca+=pow(u,9.)*.8;}s+=tc*ca*.34*sh*(1.-exp(-t*3.));
 for(int i=0;i<4;i++){float f=float(i);vec3 m=p+d*(t*(f+.5)/4.);vec2 g=(vec2(m.x+m.z*.31,m.y*.4+m.z)*13.)+vec2(f*4.3+T*.25,f*7.7);vec2 id2=floor(g),fr=fract(g)-.5;float r=length(fr-(vec2(hash(id2),hash(id2+4.))-.5)*.7);s+=vec3(.7,1.,1.)*step(.80,hash(id2+9.))*exp(-r*r*620.)*.8;}
 vec3 c=s;if(hit>.5)c+=rock(q,id,wat(q.xz,id))*ab*.9;return c*(1.+eta*.35);}
// 单只水槽：把结果叠到背景 bg 上
bool tank(vec3 o,vec3 d,int id,vec3 bg,out vec3 col,out float tn){float cx=id==0?-GAP:GAP;vec3 p0=o-vec3(cx,0,0),b0=vec3(-HW,0,0),b1=vec3(HW,TOP,LZ),mid=(b0+b1)*.5,hf=(b1-b0)*.5;
 vec2 bs=bx(p0,d,vec3(0,-.07,LZ*.5),vec3(HW+.05,.07,LZ*.5+.05));vec2 b=bx(p0,d,mid,hf);tn=1e9;col=bg;bool any_=false;
 if(bs.x<bs.y&&bs.x>0.&&!(b.x<b.y&&b.x>0.&&b.x<bs.x)){vec3 q=p0+d*bs.x;vec3 n=q.y>-.002?vec3(0,1,0):(abs(q.z+.05)<.002?vec3(0,0,-1):vec3(sign(q.x),0,0));vec3 r=reflect(d,n);col=vec3(.006,.007,.009)+env(r)*.20+tint(id)*.10*smoothstep(-.09,-.0,q.y);tn=bs.x;return true;}
 if(b.x>=b.y||b.y<0.)return false;tn=max(b.x,0.);vec3 p=p0+d*tn,u=(p-mid)/hf,au=abs(u);vec3 n=au.x>au.y&&au.x>au.z?vec3(sign(u.x),0,0):au.y>au.z?vec3(0,sign(u.y),0):vec3(0,0,sign(u.z));
 bool open=n.y>.5;vec3 c;float w=wat(p.xz,id),h=ter(p.xz,id);float ln=0.;
 if(!open&&p.y<h){c=mix(vec3(.050,.046,.044),vec3(.012,.012,.014),smoothstep(0.,.5,h-p.y))*(.55+.9*fb3(vec2((p.x+p.z)*6.,p.y*34.)));c+=tint(id)*.16*exp(-(h-p.y)*40.);}
 else if(!open&&p.y<w){c=vol(p,refract(d,n,1./1.25),id,b0,b1,max(w-SW,0.));}
 else{float t=tn,tp=tn;bool hit=false;for(int i=0;i<74;i++){vec3 q=p0+d*t;float g=q.y-max(ter(q.xz,id),wat(q.xz,id));if(g<.0008){hit=true;break;}tp=t;t+=clamp(g*.50,.004,.12);if(t>b.y)break;}
  if(hit){float a=tp,e=t;for(int i=0;i<7;i++){float m=.5*(a+e);vec3 q=p0+d*m;if(q.y<max(ter(q.xz,id),wat(q.xz,id)))e=m;else a=m;}t=e;}
  if(!hit||t>b.y){c=bg*vec3(.86,.93,.95);vec3 q=p0+d*b.y;vec3 uu=abs((q-mid)/hf);vec3 ed=(1.-uu)*hf;float m1=ed.x+ed.y+ed.z-max(ed.x,max(ed.y,ed.z));c+=vec3(.5,.75,.9)*.16*smoothstep(.018,.0,m1);float w2=wat(q.xz,id);c+=tint(id)*.0;}
  else{vec3 q=p0+d*t;float W=wat(q.xz,id),B=ter(q.xz,id);if(W>B){vec2 e=vec2(.018,0);vec3 N=normalize(vec3(W-wat(q.xz+e.xy,id),e.x,W-wat(q.xz+e.yx,id)));vec3 r=reflect(d,N);float fr=.03+.97*pow(1.-max(dot(N,-d),0.),5.);vec3 rf=d;rf=refract(d,N,1./1.33);float eta=max(W-SW,0.);
    c=vol(q,rf,id,b0,b1,eta)*(1.-fr)+env(r)*fr*1.2;c+=tint(id)*(smoothstep(.02,.16,eta)*.17+pow(clamp(eta*2.6,0.,1.),2.)*.55)+vec3(.6,.9,1.)*pow(clamp(eta*2.2,0.,1.),3.)*.30;float edge=W-B;c+=mix(tint(id),vec3(1),.55)*exp(-edge*70.)*.55*step(.2,W);
    float slope=length(vec2(W-wat(q.xz+vec2(0,.05),id)))/.05;c+=vec3(.75,.95,1.)*smoothstep(.35,1.1,slope)*.5*(.5+.8*ns(q.xz*vec2(30.,40.)+T));}
   else c=rock(q,id,W);}
 }
 if(!open){ln=exp(-abs(p.y-w)/.0045)*smoothstep(-.012,.004,w-h)*2.2+exp(-abs(p.y-w)/.03)*smoothstep(-.012,.004,w-h)*.30;c+=mix(tint(id),vec3(.85,1.,1.),.45)*ln;
  if(n.z<-.5){float y=(p.y-SW)/.125,m=abs(fract(y+.5)-.5)*.125;float big=step(abs(p.x+HW-.045),.045);c+=vec3(.75,.88,1.)*.55*smoothstep(.0035,.0015,m)*big*step(-.1,y)*step(y,5.3);}}
 vec3 ed=(1.-au)*hf;float e1=au.x>au.y&&au.x>au.z?min(ed.y,ed.z):au.y>au.z?min(ed.x,ed.z):min(ed.x,ed.y);float rimL=smoothstep(.016,.004,e1);c+=vec3(.62,.84,1.)*rimL*(open?.55:.42)*(.4+.9*env(reflect(d,normalize(n+u*.35))).b);
 if(!open){float fr=.04+.96*pow(1.-abs(dot(d,n)),5.);c=c*(1.-fr)+env(reflect(d,n))*fr*1.4;}
 col=c;return true;}
vec3 scene(vec3 o,vec3 d,vec3 bg){vec3 c=bg,k;float a,b;vec3 c1;bool h0=false;float cxs=o.x+d.x*3.;bool leftNear=o.x<0.;int f=leftNear?1:0,g=leftNear?0:1;if(tank(o,d,f,c,k,a))c=mix(bg,k,f==0?k0:k1);if(tank(o,d,g,c,k,b))c=mix(c,k,g==0?k0:k1);return c;}
void main(){vec3 d=ray(),o=ro;vec3 bg=vec3(.0015,.0025,.0045);if(d.y<0.){float t=(-.14-o.y)/d.y;vec3 q=o+d*t;vec3 n=normalize(vec3((rn(1.)-.5)*.11,1.,(rn(2.)-.5)*.11));vec3 r=reflect(d,n);float fr=.06+.94*pow(1.-max(-d.y,0.),5.);
  vec3 fl=vec3(.0045,.0055,.0075)*(.7+.6*fb3(q.xz*3.));float d0=length(vec2(max(abs(q.x+GAP)-HW,0.),max(abs(q.z-LZ*.5)-LZ*.5,0.))),d1=length(vec2(max(abs(q.x-GAP)-HW,0.),max(abs(q.z-LZ*.5)-LZ*.5,0.)));float cs=.35+1.5*pow(fb3(q.xz*4.+T*.15),2.);fl+=tint(0)*.050*exp(-d0*3.)*cs*k0+tint(1)*.055*exp(-d1*3.)*cs*k1;
  vec3 rf=scene(q,r,env(r)*.10);bg=fl+rf*(fr+.16);bg*=exp(-pow(length(q.xz-vec2(0,2.))/6.2,3.));}
 vec3 c=scene(o,d,bg);outc(c);}`;
  let P, tx; const gl = GLX.gl, N = 96, buf = new Float32Array(N * 4), xs = SIM.x, dx = xs[1] - xs[0], xa = 20500, xb = 32010, LZ = 4.7;
  const E = (t, a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k;
  const at = (r, x) => { const i = Math.min(xs.length - 1.001, Math.max(0, (x - xs[0]) / dx)), k = i | 0, a = r[k], b = r[k + 1]; return a == null ? 0 : b == null ? a : mix(a, b, i - k); };
  const row = (n, s, x) => { const i = Math.min(SIM[n].length - 1.001, s / SIM.dt), k = i | 0; return mix(at(SIM[n][k], x), at(SIM[n][k + 1], x), i - k); };
  // 模拟时间：先看浪走进来，最后停在各自最高点
  const simT = t => t < 3.0 ? mix(700, 1290, Math.min(1, t / 3.0)) : mix(1290, 1572, 1 - (1 - Math.min(1, (t - 3.0) / 1.9)) ** 2);
  const peak = (n, s) => { let m = 0, p = xa; for (let x = xa; x <= xb; x += 60) { const v = row(n, s, x); if (v > m) { m = v; p = x; } } const e = row(n, s, xb); return e > m ? [e, xb] : [m, p]; };
  const hold = {}; for (const n of ['flat', 'bay']) { let b = 0, w = 0; for (let s = 1200; s <= 1640; s += 5) { const v = row(n, s, xb); if (v > b) { b = v; w = s; } } hold[n] = w; }
  const st = (n, t) => Math.min(simT(t), hold[n]);
  function shot(t) {
    P ??= GLX.prog(FS); const sf = st('flat', t), sb = st('bay', t); for (let i = 0; i < N; i++) { const x = xb - i / (N - 1) * (xb - xa), z = at(SIM.z, x); buf[i * 4] = .42 - .37 * Math.min(1, Math.max(0, -z) / 73) ** .75; buf[i * 4 + 1] = at(SIM.b, x); buf[i * 4 + 2] = row('flat', sf, x); buf[i * 4 + 3] = row('bay', sb, x); }
    gl.activeTexture(gl.TEXTURE7); if (!tx) tx = GLX.tex(N, 1, gl.RGBA16F, gl.RGBA, gl.FLOAT, buf); else { gl.bindTexture(gl.TEXTURE_2D, tx); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, N, 1, gl.RGBA, gl.FLOAT, buf); }
    const k = E(t, 0, 6.2), cam = GLX.cam([mix(-1.25, .50, k), mix(5.5, 4.35, k), mix(-5.9, -5.9, k)], [mix(-.05, .02, k), mix(-.20, -.34, k), mix(1.10, .86, k)], 46);
    return { prog: P, cam, uni: { D: { tex: tx }, k0: 1, k1: 1 } };
  }
  const crest = (n, t) => { const [m, x] = peak(n, st(n, t)); return { m, p: [n === 'flat' ? -.80 : .80, .42 + m * .125, (xb - x) / (xb - xa) * LZ] }; };
  return { shot, crest, hold };
})();
