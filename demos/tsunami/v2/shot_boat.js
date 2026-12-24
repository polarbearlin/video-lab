// 镜头一：夜海木船 → 海面被“切开”，露出发光的横截面（一镜到底）
const ShotBoat = (() => {
  const FS = GLX.LIB + GLX.SKY + `
uniform float amp,lift,zc,sec,yaw,by,pit,rol,bedY;
const vec3 LP=vec3(2.55,1.36,0.);const vec3 WARM=vec3(1.,.50,.17),MOON=vec3(.62,.78,1.);
mat3 BM;vec3 bO;
void setB(){float a=cos(yaw),b=sin(yaw),c=cos(pit),d=sin(pit),e=cos(rol),f=sin(rol);BM=mat3(a,0,-b,0,1,0,b,0,a)*mat3(c,d,0,-d,c,0,0,0,1)*mat3(1,0,0,0,e,f,0,-f,e);bO=vec3(0,by,0);}
vec3 toB(vec3 p){return (p-bO)*BM;}
float H(vec2 p,int n){return (wv(p,n)-.42)*amp+lift;}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 map(vec3 p){
 float u=clamp(p.x/3.4,-1.,1.),fb=max(u,0.),B=.76*(1.-.96*pow(fb,2.5))*(1.-.22*pow(max(-u,0.),2.)),ys=.46+.62*fb*fb*fb+.10*u*u,yb=-.22+.80*pow(fb,3.),v=clamp((p.y-yb)/(ys-yb),0.,1.2),w=B*mix(.60,1.,v);
 float az=abs(p.z),pl=.010*abs(fract(v*3.)-.5);
 float o=max(max((az-w+pl)*.9,p.y-ys),max(yb-p.y,abs(p.x)-3.36)),in_=max(max((az-w+.055)*.9,yb+.10-p.y),abs(p.x)-3.22);
 vec2 r=vec2(max(o,-in_),1.);
 r=U(r,vec2(max(max(abs(p.y-ys)-.026,abs(az-w+.02)-.055),abs(p.x)-3.40),1.));
 vec3 q=p;q.x=abs(p.x+.1)-1.45;r=U(r,vec2(max(max(abs(q.x)-.11,abs(p.y-ys+.13)-.022),az-w+.03),1.));
 r=U(r,vec2(max(max(abs(p.x-2.25)-.05,abs(p.y-ys+.05)-.05),az-w+.02),1.));
 // 橹
 r=U(r,vec2(cap(p,vec3(-.9,.62,.52),vec3(-3.7,.70,.40),.032),6.));r=U(r,vec2(max(cap(p*vec3(1,1,.35),vec3(-3.5,.70,.14),vec3(-4.6,.72,.13),.075),abs(p.z-.40)-.02),6.));
 // 灯杆
 r=U(r,vec2(cap(p,vec3(2.2,.3,0),vec3(2.22,1.86,0),.024),6.));r=U(r,vec2(cap(p,vec3(2.18,1.84,0),vec3(2.60,1.80,0),.017),6.));r=U(r,vec2(cap(p,vec3(2.55,1.80,0),vec3(2.55,1.60,0),.007),6.));
 vec3 l=p-LP;float rl=length(l.xz);float bod=max(length(vec3(l.x,l.y*.70,l.z))-.155,abs(l.y)-.185);r=U(r,vec2(bod*.8,5.));r=U(r,vec2(max(abs(abs(l.y)-.19)-.016,rl-.088),6.));
 // 人：蓑衣、斗笠
 vec3 h=p-vec3(-1.42,.36,0);if(length(h-vec3(.2,.5,0))<1.25){
  float st=.012*ns(vec2(atan(h.z,h.x)*9.,h.y*5.));
  float bodyd=cone2(h,vec3(-.02,.10,0),vec3(.13,.66,0),.30,.155)-st;bodyd=smin(bodyd,cone2(h,vec3(.08,.60,-.21),vec3(.08,.60,.21),.125,.125)-st,.12);
  vec3 g=h;g.z=abs(h.z);float arm=min(cap(g,vec3(.10,.58,.23),vec3(.34,.28,.27),.072),cap(g,vec3(.34,.28,.27),vec3(.58,.36,.10),.05));
  float leg=min(cap(g,vec3(.06,.06,.13),vec3(.52,.24,.15),.095),cap(g,vec3(.52,.24,.15),vec3(.56,-.18,.14),.07));
  r=U(r,vec2(smin(bodyd,arm,.05)*.85,2.));r=U(r,vec2(leg,7.));
  r=U(r,vec2(length((h-vec3(.215,.87,0))*vec3(1.,.86,1.05))-.108,4.));r=U(r,vec2(cap(h,vec3(.15,.70,0),vec3(.20,.82,0),.055),4.));
  vec3 k=h-vec3(.205,1.13,0);k.xy=mat2(cos(.16),sin(.16),-sin(.16),cos(.16))*k.xy;float rr=length(k.xz);r=U(r,vec2(max(abs(k.y+rr*.60)*.857-.012-.003*sin(rr*150.),rr-.365)*.9,3.));
 }
 return r;}
vec3 nB(vec3 p){vec2 e=vec2(.0025,-.0025);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
vec2 trB(vec3 o,vec3 d,float mx,int n){vec2 b=bx(o,d,vec3(-.35,.75,0),vec3(4.3,1.35,1.));if(b.x>b.y||b.y<0.)return vec2(-1.);float t=max(b.x,0.);for(int i=0;i<n;i++){vec2 r=map(o+d*t);if(r.x<.0012+.0006*t*.1)return vec2(t,r.y);t+=r.x*.82;if(t>min(b.y,mx))break;}return vec2(-1.);}
float shB(vec3 o,vec3 d,float mx,float k){float s=1.,t=.03;for(int i=0;i<14;i++){float h=map(o+d*t).x;s=min(s,k*h/t);t+=clamp(h,.03,.22);if(s<.02||t>mx)break;}return clamp(s,0.,1.);}
vec3 shadeB(vec3 p,vec3 d,float m,bool full){
 float fl=.93+.07*sin(T*9.)*sin(T*5.3);
 if(m==5.){vec3 l=p-LP;float rib=.72+.28*smoothstep(-.6,.5,sin(l.y*95.)),e=mix(.55,1.35,smoothstep(.19,-.10,l.y))*(.8+.2*max(-dot(d,normalize(l)),0.));return vec3(1.,.55,.20)*7.5*e*rib*fl;}
 vec3 n=nB(p),a=vec3(.20,.13,.085);float ro_=.5;
 if(m==1.){float g=fb3(vec2(p.x*1.7,p.y*22.+p.z*9.));a=mix(vec3(.13,.080,.050),vec3(.34,.225,.14),g);a*=.75+.5*ns(vec2(p.x*.8,p.y*14.));}
 if(m==2.){float s=ns(vec2(atan(p.z,p.x+1.42)*34.,p.y*5.));a=mix(vec3(.17,.125,.065),vec3(.50,.40,.22),s);n=normalize(n+.35*(vec3(s,ns(p.yz*30.),ns(p.zx*31.))-.5));}
 if(m==3.){a=vec3(.52,.42,.26)*(.7+.5*ns(p.xz*40.));}
 if(m==4.)a=vec3(.52,.32,.21);if(m==6.)a=vec3(.10,.065,.042);if(m==7.)a=vec3(.06,.075,.11);
 vec3 L=LP-p;float D=length(L);L/=D;float s=full?shB(p+n*.01,L,D-.24,9.):.7;float wl=max(dot(n,L)*.85+.15,0.);
 vec3 c=a*WARM*wl*s*7.0*fl/(D*D+.12);
 vec3 mb=mD*BM;float sm=full?shB(p+n*.01,mb,1.6,7.):.6;c+=a*MOON*max(dot(n,mb),0.)*sm*1.15;
 float ao=full?clamp(map(p+n*.10).x/.10,.15,1.):.7;c+=a*mix(vec3(.030,.055,.075),vec3(.075,.115,.17),n.y*.5+.5)*ao*1.6;
 float rim=pow(1.-max(dot(n,-d),0.),3.);c+=MOON*rim*.30*max(dot(d,mb)*.5+.5,0.)*sm*ao;
 vec3 hv=normalize(L-d);c+=WARM*pow(max(dot(n,hv),0.),40.)*s*.9*fl/(D*D+.2)*(m==1.?1.:.3);return c;}
vec3 nW(vec2 p,float t){float e=.0022*t+.010;int n=t<16.?26:18;float h=H(p,n);vec3 N=normalize(vec3(h-H(p+vec2(e,0),n),e,h-H(p+vec2(0,e),n)));return normalize(mix(N,vec3(0,1,0),clamp(t/320.,0.,.86)));}
vec3 water(vec3 q,vec3 d,float t){vec3 N=nW(q.xz,t);vec3 r=reflect(d,N);r.y=abs(r.y)+.004;float fr=.022+.978*pow(1.-max(dot(N,-d),0.),5.);
 vec3 rf=sky(r,0.);vec3 o=toB(q),rb=r*BM;vec2 b=trB(o,rb,14.,30);if(b.x>0.)rf=shadeB(o+rb*b.x,rb,b.y,false);
 vec3 lw=BM*LP+bO;rf+=WARM*.045*glow(q,r,lw,30.);
 float sp=pow(max(dot(r,mD),0.),700.)*3.2+pow(max(dot(r,mD),0.),70.)*.10;rf+=vec3(1.,.92,.78)*sp;
 float th=clamp((q.y-lift)/amp+.5,0.,1.);vec3 bd=vec3(.0022,.0105,.0165)+vec3(.006,.040,.052)*th*th*(.4+.8*max(dot(d,mD),0.));
 vec3 L=lw-q;float D2=dot(L,L);bd+=vec3(.20,.17,.075)*WARM*(.25+.75*max(dot(N,normalize(L)),0.))*.62/(D2+.5);
 return mix(bd,rf,fr);}
float bed(float x){return bedY+.55*(fb3(vec2(x*.33,2.))-.5)+.13*(ns(vec2(x*2.4,5.))-.5);}
vec3 section(vec3 c,vec3 d,float hs){float dep=hs-c.y,x=c.x;
 float b=bed(x);if(c.y<b){float k=b-c.y;vec3 r=mix(vec3(.050,.044,.040),vec3(.012,.013,.016),smoothstep(0.,1.4,k));r*=.55+.9*fb3(vec2(x*2.2,c.y*9.+fb3(vec2(x*.8,1.))*4.));r+=vec3(.05,.17,.20)*exp(-k*16.)*1.3;return r*exp(-k*1.05);}
 float ab=exp(-dep*.30);vec3 w=mix(vec3(.0012,.0085,.0170),vec3(.010,.115,.165),ab);
 float s=0.;for(int i=0;i<3;i++){float f=float(i);float u=x+dep*(.30+.05*f)+f*3.7;float v=ns(vec2(u*(1.4+f*1.5),T*.22+f*5.))*ns(vec2(u*(3.3+f),T*.16+9.));s+=pow(v,2.2)*(1.4-.3*f);}
 w+=vec3(.05,.36,.46)*s*exp(-dep*.34)*1.5;
 w+=vec3(.03,.20,.27)*exp(-dep*3.2);
 vec3 lw=BM*LP+bO;float dl=length(vec2(x-lw.x,(c.y-hs)*.62));w+=WARM*vec3(.9,1.,.9)*.17*exp(-dl*.95);
 vec3 o=toB(c),rb=d*BM;vec2 bb=trB(o,rb,9.,34);if(bb.x>0.){vec3 pp=o+rb*bb.x;float e=exp(-bb.x*.22);vec3 n=nB(pp);w=mix(w,vec3(.004,.012,.017)+vec3(.02,.11,.14)*max(-n.y*.2+.25,0.),e*.94);}
 float bn=smoothstep(1.3,0.,c.y-b);w+=vec3(.010,.050,.060)*bn*(.5+.8*fb3(vec2(x*1.3+T*.05,c.y*2.)));
 for(int i=0;i<8;i++){float f=float(i),tk=(.25+f*1.15)/max(d.z,.2);vec3 p=c+d*tk;if(p.y>hs-.05||p.y<bed(p.x))continue;float gs=.50+.07*f;vec2 g=p.xy/gs+vec2(f*7.7+T*.035*(1.+f*.2),f*3.1+sin(T*.2+f)*.08);vec2 id=floor(g),fr=fract(g)-.5;vec2 rr=vec2(hash(id+f*1.7),hash(id*1.3+f*5.1))-.5;float r=length((fr-rr*.75)*gs);float sz=.006+.013*pow(hash(id+3.3),6.);float br=pow(hash(id*2.1+8.),1.5)*(.55+.45*sin(T*(1.+2.*hash(id))+hash(id)*40.));w+=mix(vec3(.45,.95,1.),vec3(1.,.82,.55),step(.86,hash(id+9.)))*br*exp(-r*r/(sz*sz))*1.7*exp(-f*.16)*exp(-dep*.10);}
 return w;}
void main(){setB();vec3 d=ray();vec3 o=ro;vec3 lw=BM*LP+bO;vec3 c;float t=0.,far=900.;bool cut=false;float line=0.;
 if(ro.z<zc&&d.z>0.){float tc=(zc-ro.z)/d.z;vec3 q=ro+d*tc;float hs=H(q.xz,14);float px=tc/(F*R.y*.5);line=exp(-pow(abs(q.y-hs)/(px*1.5),1.4))*1.9+exp(-abs(q.y-hs)/(px*9.))*.16;if(q.y<hs){cut=true;c=section(q,d,hs);t=tc;}else o=q;t=tc;far=900.;}
 if(!cut){vec3 ob=toB(ro),db=d*BM;vec2 b=trB(ob,db,200.,64);float tb=b.x>0.?b.x:1e9;
  bool hit=false;float tw=t,top=lift+amp*.62;if(d.y<0.){if(ro.y+d.y*tw>top)tw=(top-ro.y)/d.y;float tp=tw;for(int i=0;i<70;i++){vec3 q=ro+d*tw;float h=q.y-H(q.xz,tw<30.?8:5);if(h<.0008*tw){hit=true;break;}tp=tw;tw+=max(h/(-d.y+.42*amp+.05),.002*tw);if(tw>far||tw>tb)break;}
   if(hit){float a=tp,e=tw;for(int i=0;i<5;i++){float m=.5*(a+e);vec3 q=ro+d*m;if(q.y<H(q.xz,8))e=m;else a=m;}tw=e;}else if(tw>far){hit=true;tw=far;}}
  if(tb<1e8&&(!hit||tb<tw)){c=shadeB(ob+db*tb,db,b.y,true);t=tb;}
  else if(hit){vec3 q=ro+d*tw;c=water(q,d,tw);t=tw;vec3 fg=vec3(.032,.056,.086)*(1.+1.1*pow(max(dot(d,mD),0.),12.));c=mix(c,fg,1.-exp(-pow(tw/330.,1.4)));}
  else{c=sky(d,1.);t=200.;}
 }
 float g=glow(ro,d,lw,t);c+=WARM*(.020*g+.0016*g*g)*(cut?.35:1.);
 c+=vec3(.55,.95,1.)*line*sec;outc(c);}`;
  let P; const n = v => { const l = Math.hypot(...v); return v.map(k => k / l); }, E = (t, a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * k * (k * (6 * k - 15) + 10); }, mix = (a, b, k) => a + (b - a) * k;
  const amp = .50, bedY = -5.4;
  function shot(t) {
    P ??= GLX.prog(FS); const k = E(t, 2.7, 6.4), u = t, lift = .42 * E(t, 6.6, 9.2), Tw = t + 20;
    const ro = [mix(-2.1 + u * .16, -1.0 + u * .06, k), mix(1.9, 1.15, k), mix(-22.4 + u * .34, -27, k)], ta = [mix(.12, .1, k), mix(1.35, -1.85, k), 0], cam = GLX.cam(ro, ta, 38);
    const h = (x, z) => (GLX.wvJS(x, z, Tw) - .42) * amp, by = (h(0, 0) + h(1.6, -.6) + h(-1.6, .6)) / 3 + lift + .02, pit = (h(1.9, -.7) - h(-1.9, .7)) / 4.4, rol = (h(.3, .6) - h(-.3, -.6)) * .35;
    return { prog: P, cam, by, lift, uni: { amp, lift, zc: mix(ro[2] + .4, -2.7, E(t, 3.1, 5.9)), sec: E(t, 3.3, 4.6), yaw: .36, by, pit, rol, bedY, mD: n([-.040, .172, 1]), __T: Tw } };
  }
  return { shot, lamp: s => { const a = .36, x = 2.55, y = 1.36; return [Math.cos(a) * x, y + s.by, -Math.sin(a) * x]; }, bedY };
})();
