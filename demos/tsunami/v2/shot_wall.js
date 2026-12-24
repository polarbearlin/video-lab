// 镜头三：码头上提灯的人，和冲进海湾的浪
const ShotWall = (() => {
  const FS = GLX.LIB + GLX.SKY + `
uniform float wz,wh;const float Y0=-1.05;const vec3 MAN=vec3(1.45,0,4.);const vec3 LP=vec3(1.45+.52,.74,3.82);const vec3 WARM=vec3(1.,.50,.17),MOON=vec3(.66,.82,1.);
float crest(float x){return Y0+wh*(1.+.13*(ns(vec2(x*.055,T*.10))-.5)+.05*(ns(vec2(x*.23,T*.35+4.))-.5))+.55*(fb3(vec2(x*.9,T*1.1))-.5);}
float face(vec2 p,float h){float g=clamp(h,0.,1.1);float S=-8.5*pow(1.-min(g,1.),3.2)+2.6*sin(3.1416*min(g,1.))-3.0*pow(g,7.);vec2 q=vec2(p.x*.10,p.y*.13-T*.16);S+=2.4*(fb3(q)-.5);vec2 q2=vec2(p.x*.42,p.y*.22-T*.55);S+=.85*(fb3(q2+S*.05)-.5);return wz+S+.0045*p.x*p.x*.6;}
float fw(vec3 p){float yc=crest(p.x),h=(p.y-Y0)/(yc-Y0);return max((p.y-yc)*.8,(face(p.xy,h)-p.z)*.42);}
float sea(vec2 p,int n){float k=smoothstep(wz-6.,wz-22.,p.y);return Y0+(wv(p*1.15,n)-.42)*(.62*k+.10);}
float stones(vec2 p){vec2 g=p*vec2(1.25,.80);g.x+=.5*mod(floor(g.y),2.);vec2 f=abs(fract(g)-.5);return smoothstep(.5,.455,max(f.x,f.y));}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 man(vec3 p){vec3 h=p-MAN;vec2 r=vec2(1e3,0);if(length(h-vec3(.15,.9,0))>1.6)return vec2(length(h-vec3(.15,.9,0))-1.3,0);
 float st=.016*ns(vec2(atan(h.z,h.x)*10.,h.y*5.));float b=cone2(h,vec3(0,.74,0),vec3(0,1.24,.03),.31,.17)-st;b=smin(b,cone2(h,vec3(-.17,1.22,0),vec3(.17,1.22,0),.12,.12)-st,.12);r=vec2(b*.8,2.);
 vec3 g=h;g.x=abs(g.x);r=U(r,vec2(cone2(g,vec3(.11,.72,0),vec3(.12,.06,0),.105,.06),7.));r=U(r,vec2(cap(g,vec3(.12,.05,0),vec3(.12,.045,.12),.05),7.));
 r=U(r,vec2(min(cap(h,vec3(.21,1.20,0),vec3(.42,1.0,-.05),.062),cap(h,vec3(.42,1.0,-.05),vec3(.52,1.08,-.16),.048)),2.));r=U(r,vec2(cap(h,vec3(-.22,1.18,0),vec3(-.30,.80,.05),.06),2.));
 r=U(r,vec2(length(h-vec3(0,1.46,.02))-.105,4.));vec3 k=h-vec3(0,1.72,.02);k.yz=mat2(cos(.14),-sin(.14),sin(.14),cos(.14))*k.yz;float rr=length(k.xz);r=U(r,vec2(max(abs(k.y+rr*.60)*.857-.012-.003*sin(rr*150.),rr-.36)*.9,3.));
 r=U(r,vec2(cap(p,LP+vec3(0,.36,0),LP+vec3(0,.18,0),.008),6.));vec3 l=p-LP;r=U(r,vec2(max(length(vec3(l.x,l.y*.72,l.z))-.145,abs(l.y)-.17)*.8,5.));r=U(r,vec2(max(abs(abs(l.y)-.175)-.015,length(l.xz)-.08),6.));return r;}
vec2 pier(vec3 p){vec3 q=p-vec3(1.1,-1.6,-8.);float d=bo(q,vec3(1.75,1.6,14.6));if(d<.3)d-=.030*stones(p.xz+vec2(0,step(p.y,-.05)*p.y))-.02*ns(p.xz*5.);return vec2(d*.85,1.);}
vec2 map(vec3 p){vec2 r=pier(p);r=U(r,man(p));vec3 b=p-vec3(2.45,.0,5.6);r=U(r,vec2(min(cap(b,vec3(0,-.2,0),vec3(0,.52,0),.11),length((b-vec3(0,.54,0))*vec3(1,1.3,1))-.125),6.));return r;}
vec3 nm(vec3 p){vec2 e=vec2(.003,-.003);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
float shd(vec3 o,vec3 d,float mx,float k){float s=1.,t=.03;for(int i=0;i<18;i++){float h=map(o+d*t).x;s=min(s,k*h/t);t+=clamp(h,.03,.25);if(s<.02||t>mx)break;}return clamp(s,0.,1.);}
vec3 skw(vec3 d){return sky(d,1.);}
vec3 waveCol(vec3 p,vec3 d){float yc=crest(p.x),h=clamp((p.y-Y0)/(yc-Y0),0.,1.);vec2 e=vec2(.06,0);float f0=fw(p);vec3 n=-normalize(vec3(fw(p+e.xyy)-f0,fw(p+e.yxy)-f0,fw(p+e.yyx)-f0));n=-n;
 vec2 q=vec2(p.x,p.y*.62-T*1.9);float wp=fb3(q*.33+3.);vec2 qq=q+vec2(wp*3.4,wp*1.6);
 float back=pow(max(dot(normalize(vec3(d.x,0,d.z)),normalize(vec3(mD.x,0,mD.z))),0.),18.);
 float thin=exp(-(1.-h)*3.6)*(.55+.9*fb3(vec2(p.x*.16,p.y*.10-T*.12)));
 vec3 c=vec3(.0016,.0100,.0150)+vec3(.008,.150,.165)*thin*(.30+1.55*back)+vec3(.002,.022,.030)*(.4+.6*h)*(.25+back);
 vec3 r=reflect(d,n);float fr=.02+.98*pow(1.-max(dot(n,-d),0.),5.);c+=vec3(.030,.055,.085)*(.4+.6*max(r.y,0.))*(fr+.10);
 float sm=fb3(qq*vec2(1.5,.95));c+=MOON*.30*smoothstep(.62,.86,sm)*smoothstep(.1,.9,h)*(.3+back);
 // 浪面上被拉扯的碎沫网
 float a=fbm(qq*vec2(.62,.40)),b=fbm(qq*vec2(1.35,.85)+7.);float net=smoothstep(.050,.0,abs(a-.50))*.75+smoothstep(.045,.0,abs(b-.49))*.55;net*=smoothstep(.30,.62,fb3(q*vec2(.22,.16)+1.))*(.25+.75*h);c+=vec3(.42,.60,.68)*net*(.16+.42*back+.20*h);
 // 浪唇垂下的水帘
 float sk=fb3(vec2(p.x*2.3+wp*2.,p.y*.22+T*1.2)),sk2=ns(vec2(p.x*7.,p.y*.5+T*2.4));float dr=smoothstep(.50,.78,sk*.75+sk2*.28)*smoothstep(.34,.98,h);c+=vec3(.55,.76,.84)*dr*(.12+.50*back+.12*h);
 float fo=fbm(vec2(p.x*1.15,p.y*1.3+T*1.3)),fo2=fb3(vec2(p.x*5.2,p.y*4.6+T*3.));float cr=smoothstep(.80,1.0,h+.34*(fo-.5));c=mix(c,vec3(.50,.64,.72)*(.22+1.0*fo2*fo2*2.)*(.45+1.25*back),cr*.92);
 float bs=smoothstep(.17,.0,h+.16*(fo-.5));c=mix(c,vec3(.24,.32,.38)*(.25+1.1*fo2),bs*.75);return c;}
void main(){vec3 d=ray(),o=ro;vec3 c=vec3(0);float t=0.,mat=0.;int hit=0;
 // 近景：码头和人
 vec2 b=bx(o,d,vec3(1.1,-.6,-3.),vec3(1.95,2.6,9.8));float tn=1e9;if(b.x<b.y&&b.y>0.){t=max(b.x,.05);for(int i=0;i<90;i++){vec2 r=map(o+d*t);if(r.x<.0007*t){tn=t;mat=r.y;break;}t+=r.x*.85;if(t>b.y)break;}}
 // 远景：海面和浪
 float tf=1.;bool wave=false,sh=false;if(tn>1e8||true){t=2.;for(int i=0;i<110;i++){vec3 p=o+d*t;float a=fw(p),s=p.y-sea(p.xz,4);float m=min(a,s*.75);if(m<.0012*t+.002){wave=a<s*.75;sh=!wave;hit=1;break;}t+=max(m,.006);if(t>tn||t>240.||(d.y>0.&&p.y>Y0+wh*1.2))break;}tf=hit==1?t:1e9;}
 vec3 far_=skw(d);
 if(hit==1&&tf<tn){vec3 p=o+d*tf;if(wave)c=waveCol(p,d);else{float e=.002*tf+.015;float h=sea(p.xz,22);vec3 n=normalize(vec3(h-sea(p.xz+vec2(e,0),22),e,h-sea(p.xz+vec2(0,e),22)));vec3 r=reflect(d,n);r.y=abs(r.y);float fr=.022+.978*pow(1.-max(dot(n,-d),0.),5.);
   vec3 rf=vec3(.006,.030,.038);float tz=(wz-p.z)/max(r.z,.05);float yy=p.y+r.y*tz;float yc=crest(p.x+r.x*tz);rf=yy>yc?sky(r,0.):vec3(.006,.050,.058)*(.35+1.6*smoothstep(0.,1.,yy/yc));c=mix(vec3(.0015,.0075,.0115),rf,fr);
   vec3 L=LP-p;float D2=dot(L,L);c+=WARM*pow(max(dot(normalize(r),normalize(L)),0.),60.)*2.2/(1.+D2*.05);
   float f=smoothstep(.47,.53,fbm(p.xz*vec2(.5,.32)+vec2(0,T*.45)))*smoothstep(.46,.60,fb3(p.xz*1.9+T*.2));c+=vec3(.13,.19,.23)*f*(.25+.9*smoothstep(30.,4.,wz-p.z));}
  float mist=1.-exp(-pow(tf/120.,1.5));c=mix(c,vec3(.020,.040,.058),mist*.75);}
 else if(tn>1e8)c=far_;
 // 浪尖飞沫、浪脚水雾（体积感）
 if(tn>1e8||tf<tn){float tz=(wz-2.-o.z)/max(d.z,.05);vec3 p=o+d*tz;float yc=crest(p.x);float bk=pow(max(dot(d,mD),0.),10.);
  for(int i=0;i<3;i++){float f=float(i);vec2 q=vec2(p.x*(.16+.10*f)-T*(.25+.2*f),(p.y-yc)*(.22+.12*f)-T*(.55+.25*f)+f*5.);float den=smoothstep(.42,.86,fbm(q+fb3(q*2.)*.6))*exp(-max(p.y-yc,0.)/(1.1+.9*f))*smoothstep(-1.4,.4,p.y-yc);c+=vec3(.50,.68,.80)*den*(.050+.40*bk);}
  float g=fbm(vec2(p.x*.14-T*.12,(p.y-Y0)*.20-T*.30));float base=exp(-max(p.y-Y0,0.)/(1.7+2.2*g))*smoothstep(-2.5,0.,p.y-Y0+1.)*g;if(!sh||tf>tz-6.)c=mix(c,vec3(.060,.095,.125),clamp(base*1.2,0.,.85));
  for(int i=0;i<5;i++){float f=float(i);float zz=wz-3.-f*3.2;vec3 s=o+d*((zz-o.z)/max(d.z,.05));float gs=.34+.05*f;vec2 g2=vec2(s.x+T*(.5+.3*f)+f*9.,s.y+T*(1.6-.5*f)*.8)/gs;vec2 id=floor(g2),fr=fract(g2)-.5;float r=length(fr-(vec2(hash(id),hash(id+3.))-.5)*.8)*gs;float lim=smoothstep(2.6,-1.,s.y-crest(s.x))*smoothstep(-7.,-.5,s.y-crest(s.x));c+=vec3(.6,.8,.9)*step(.86,hash(id+7.))*exp(-r*r/(.0002+.0011*hash(id+5.)))*(.05+.42*bk)*lim*lim;}}
 if(tn<1e8&&tn<=tf){vec3 p=o+d*tn;float fl=.93+.07*sin(T*9.)*sin(T*5.3);if(mat==5.){vec3 l=p-LP;c=vec3(1.,.55,.20)*7.*(.72+.28*smoothstep(-.6,.5,sin(l.y*100.)))*mix(.55,1.3,smoothstep(.17,-.1,l.y))*fl;}
  else{vec3 n=nm(p),a=vec3(.12);if(mat==1.){float s=stones(p.xz+vec2(0,step(p.y,-.05)*p.y));float g=fb3(p.xz*6.);a=mix(vec3(.030,.030,.032),mix(vec3(.085,.085,.088),vec3(.17,.165,.155),g)*(.7+.5*hash(floor(p.xz*vec2(1.25,.8)))),s);n=normalize(n+.22*(vec3(ns(p.xz*13.),0.,ns(p.zx*13.+5.))-vec3(.5,0.,.5)));}
   if(mat==2.){float s=ns(vec2(atan(p.z-MAN.z,p.x-MAN.x)*34.,p.y*5.));a=mix(vec3(.15,.11,.06),vec3(.46,.37,.21),s);n=normalize(n+.35*(vec3(s,ns(p.yz*30.),ns(p.zx*31.))-.5));}if(mat==3.)a=vec3(.50,.40,.25)*(.7+.5*ns(p.xz*40.));if(mat==4.)a=vec3(.4,.26,.17);if(mat==6.)a=vec3(.07,.05,.035);if(mat==7.)a=vec3(.05,.06,.09);
   vec3 L=LP-p;float D=length(L);L/=D;float s=shd(p+n*.012,L,D-.2,9.);c=a*WARM*max(dot(n,L)*.88+.12,0.)*s*6.5*fl/(D*D+.10);float sm=shd(p+n*.012,mD,2.2,8.);float mb=smoothstep(-.02,.05,mD.y-(wh-p.y)/max(wz-p.z,1.));c+=a*MOON*max(dot(n,mD),0.)*sm*1.5*mb;c+=a*mix(vec3(.02,.035,.05),vec3(.06,.10,.145),n.y*.5+.5)*1.2;c+=a*vec3(.02,.13,.14)*max(n.z,0.)*1.3;
   c+=MOON*pow(1.-max(dot(n,-d),0.),3.)*.22*sm*(.35+mb)*(mat==1.?.2:1.);
   if(mat==1.){vec3 r=reflect(d,normalize(mix(n,vec3(0,1,0),.6)));float wet=smoothstep(.40,.62,fb3(p.xz*1.1+4.));float fr=.03+.97*pow(1.-max(dot(n,-d),0.),5.);vec3 rf=vec3(.010,.070,.080);vec3 h=normalize(L-d);c+=wet*(rf*fr*2.+WARM*pow(max(dot(n,h),0.),180.)*3.*s/(D*D*.4+.3)+MOON*pow(max(dot(r,mD),0.),60.)*.8*mb);}}}
 c+=WARM*(.018*glow(o,d,LP,min(min(tn,tf),60.)));outc(c);}`;
  let P; const E = (t, a, b) => { const k = Math.min(1, Math.max(0, (t - a) / (b - a))); return k * k * (3 - 2 * k); }, mix = (a, b, k) => a + (b - a) * k, n = v => { const l = Math.hypot(...v); return v.map(k => k / l); };
  function shot(t) { P ??= GLX.prog(FS); const k = Math.min(1, t / 5.4), z = mix(62, 27, k ** 1.12), wh = mix(14.5, 18.5, k), p = E(t, .3, 5.4), cam = GLX.cam([mix(-1.0, -.55, k), mix(1.75, 1.5, k), mix(-9.6, -8.2, k)], [mix(-.25, 0, p), mix(5.2, 7.0, p), 28], 47); return { prog: P, cam, uni: { wz: z, wh, mD: n([-.115, .372, 1]), __T: t + 7 } }; }
  return { shot };
})();
