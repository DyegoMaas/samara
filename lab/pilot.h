#pragma once
#include "plant.h"
#include "s1-preset.h"

struct Mission{
 Vec velocity,wind,push;
 double pan=0,elev=0;
 bool depart=false,land=false;
 bool lock=true,assist=true,off=false,follow=false;
 double throttle=1;
 Vec command(const Params& p) const{
  if(!follow||mag(pan)<.01||p.chaseAccel<=0)return velocity;
  double limit=min2(p.chaseAccel,min2(p.accel,g*sin(p.tiltMax*rad)));
  return velocity.plane().limit(limit/mag(pan))+Z*velocity.z;
 }
};
struct Gains{
 Vec offset,ripple;
 double h=0,flap=0,advance=0;
};
inline Gains gains(const Geometry& d,const Trim& t){
 Gains k;
 auto &s=t.state;
 Vec H=momentum(d,s.r,t.flow.spin);
 k.h=H.dot(t.axis);
 k.offset=H-t.axis*k.h;
 k.ripple=s.B.local(s.vel);
 Engine e=s.e;e.flap+=.005;
 Vec air=s.B.local(s.vel);
 k.flap=(loads(d,s.r,e,air).ml-t.flow.ml)/.005;
 k.advance=(loads(d,s.r,s.e,air+Y*.05).ml-t.flow.ml)/.05;
 return k;
}
struct Sample{
 Vec normal,velocity,position,air;
 double spin=0,phase=0;
};
struct Pilot{
 Sample nav;
 Vec posBuffer[40],velBuffer[40];int navCursor=0;
 Vec iv,acc,anchor,lastCommand,linePoint;
 double filteredPan=0,capture=1,yawInt=0,vzInt=0,alt=1,holdTime=0,targetHeading=0,targetElevation=0;
 bool holding=true,vertical=true,brakingDescent=false,flowReady=false;
 double opticalHeight=0,filteredVz=0;
 unsigned rng=31;
 double updateAt=0,navAt=0,servoAt=0,commandAngle=0,pitchTarget=0,rollTarget=0;
 Input command;
 Vec gimbal,prevW,angAcc;
 double vi=0,base=1,mod=0,collective=0,flapInt=0,verticalCommand=0;
 Vec desiredAxis=Z,cyclic;
};
struct Pulse{
 double power=0,flap=0;
 Vec cam;
};
struct Simulation{
 Gear gear;
 Geometry d;
 Trim t,ref;
 Geometry model;
 Gains k;
 State s;
 Output o;
 Pilot c;
 Input in;
 // Hold the full command interval even with sub-millisecond integration.
 static constexpr int capacity=128;
 Pulse history[capacity];
 int cursor=0;
 double dt=.001;
};
inline Vec normal(const Geometry& d,const Trim& t,const Gains& k,const State& s){
 Vec h=momentum(d,s.r,spinVector(d,s.e));
 return s.B.global(h-k.offset*(s.r.w.z/t.state.r.w.z)).unit();
}
inline void init(Simulation& a,Params p,bool ground=false,bool flat=false,double dt=.001,unsigned seed=31,double skid=0){
 a={};
 a.d=geometry(p,skid);a.t=trim(a.d);
 a.model=a.d;a.ref=a.t;
 if(p.mismatch>.5){
  Params design=p.hardware>1.5?economy():p.hardware>.5?prototype():Params{};
  p.rho=design.rho;p.liftScale=p.dragScale=p.bodyScale=p.inertiaScale=p.propScale=p.propI=p.bearingScale=1;
  p.polar=design.polar;p.motorMs=design.motorMs;p.servoMs=design.servoMs;p.delay=design.delay;
  p.hingeOffset=design.hingeOffset;p.hingeMass=design.hingeMass;
  p.jointFriction=design.jointFriction;p.efficiency=design.efficiency;
  p.deltaYZ=design.deltaYZ;p.camMs=design.camMs;p.imbalance=design.imbalance;
  a.model=geometry(p,skid);a.ref=trim(a.model);
 }
 if(p.autoGains>.5&&p.mode!=0){
  double blend=bound((.109-p.load)/.059,0,1);
  auto& gains=a.model.cfg;
  gains.lead=.10+(-.529-.10)*blend;
  gains.kAtt=8.25+(8.774-8.25)*blend;
  gains.kpos+=(1.8-p.kpos)*blend;
  gains.ki+=(.18-p.ki)*blend;
  gains.anticipated+=(.1413-p.anticipated)*blend;
  gains.kp+=(4.968-p.kp)*blend;
  gains.cv+=(-.402-p.cv)*blend;
  gains.holdKp+=(5.451-p.holdKp)*blend;
  gains.holdKi+=(2.513-p.holdKi)*blend;
  gains.holdPosition+=(2.554-p.holdPosition)*blend;
  gains.holdDamp+=(.1872-p.holdDamp)*blend;
 }
 a.k=gains(a.model,a.ref);
 a.s=initial(a.d,a.t,ground,flat);
 if(skid>0)a.gear.phase=GroundPhase::Flying;
 if(p.hardware>.5)a.gear.azimuth=pi*.25;
 a.dt=dt;a.c.rng=seed;
 a.c.prevW=a.s.r.w;a.c.nav.normal=Z;a.c.nav.spin=a.ref.state.r.w.z;
 a.c.nav.position=a.s.pos;a.c.vi=a.ref.state.e.vi;
 for(auto& pos:a.c.posBuffer)pos=a.s.pos;
 a.c.anchor=a.s.pos;
 a.c.command.power=a.t.state.e.omega[0];
 a.c.command.flap=a.t.state.e.flap;
 for(auto& r:a.history)r={ground?0.:a.c.command.power,0,{}};
 a.in=a.c.command;a.o.air=a.t.flow;
 measure(a.d,a.s,a.in,a.o);
}
// Initialize rest only once. Later launches keep the current pose, time and motor state.
inline void park(Simulation& a){
 auto &gear=a.gear;
 gear.phase=GroundPhase::Parked;
 a.s.guide=false;
 a.s.pos=Z*(gear.height(a.d)-gear.rest(a.d));
 a.c.anchor=a.c.nav.position=a.s.pos;
 for(auto& pos:a.c.posBuffer)pos=a.s.pos;
 a.c.nav.spin=0;a.c.command.power=0;a.in=a.c.command;
 a.o.air={};a.o.total=.75+(a.d.cfg.mode!=0?a.d.cfg.flapPower:0)+(a.d.K>0?a.d.cfg.camPower:0);
 if(a.d.cfg.hardware>.5){
  a.o.upperW=1.35+a.d.cfg.flapPower;a.o.lowerW=a.d.cfg.camPower;
  a.o.total=a.o.upperW+a.o.lowerW;
 }
 gear.support=gear.contact(a.d,a.s.B,a.s.r,a.s.pos,a.s.vel);
 a.o.reaction=a.d.cfg.load*g;
}
inline void depart(Simulation& a){
 auto& h=a.gear;
 if(h.phase==GroundPhase::Parked){
  h.change(GroundPhase::Starting,a.s.t);
  h.liftOff=-1;h.touch=-1;h.impact=0;h.airborne=false;
  a.c.iv={};a.c.vzInt=0;a.c.flapInt=0;a.c.verticalCommand=0;a.c.capture=1;a.c.holding=true;a.c.brakingDescent=false;
  a.c.vi=a.ref.state.e.vi;
 }else if(h.phase==GroundPhase::Approach)h.change(GroundPhase::Flying,a.s.t);
 else return;
 a.c.anchor=a.d.cfg.hardware>.5?a.c.nav.position:a.s.pos;a.c.vertical=true;a.c.alt=max2(1,a.s.pos.z);
}
inline void land(Simulation& a){
 auto& h=a.gear;
 if(h.phase==GroundPhase::Flying)h.change(GroundPhase::Approach,a.s.t);
 else if(h.phase==GroundPhase::Starting)h.change(GroundPhase::Braking,a.s.t);
}
inline Vec noise(unsigned& n){return {randomSigned(n),randomSigned(n),randomSigned(n)};}
// MTF-01 on the deck, 40 mm forward. Project the field of view using the lower frame.
inline void updateSensors(Simulation& a,int at){
 auto& c=a.c;auto& nav=c.nav;const auto& p=a.d.cfg;
 const double sig=p.noise;
 Vec v=c.velBuffer[at],dv=noise(c.rng)*(.012*sig),dx=noise(c.rng);
 if(p.hardware<.5){
  nav.velocity+=(v+dv-nav.velocity)*.55;
  nav.position=c.posBuffer[at]+dx*(.003*sig)+X*p.sensorBias;
  return;
 }
 const auto& s=a.s;
 const auto front=s.B.global(Y.rotate(s.r.phase));
 c.opticalHeight=c.posBuffer[at].z+(a.d.upper-.06475)*s.B.z.z+.04*front.z;
 c.flowReady=c.opticalHeight>=.08&&c.opticalHeight<=5&&p.light>60
             &&v.plane().norm()<=7*c.opticalHeight;
 if(!c.flowReady){
  v=Z*v.z;dv=Z*dv.z;
 }
 nav.velocity+=(v+dv-nav.velocity)*.55;
 nav.position+=nav.velocity.plane()*.02;
 nav.position.z=c.posBuffer[at].z+p.rangeBias+p.rangeNoise*sig*dx.z;
}
inline void guidance(Simulation& a,const Mission& m){
 const auto& s=a.s;const auto& d=a.model;const auto& p=d.cfg;
 const auto& t=a.ref; const auto& k=a.k;auto& c=a.c;
 auto& nav=c.nav;const double dt=.002;
 const double w0=t.state.r.w.z;
 const double sig=p.noise;
 c.posBuffer[c.navCursor]=s.pos;
 c.velBuffer[c.navCursor]=s.vel-s.B.global(k.ripple)*(s.r.w.z/w0);
 int at=(c.navCursor+40-int(bound(p.navDelay*.5+.5,0,39)))%40;
 c.navCursor=(c.navCursor+1)%40;
 if(s.t>=c.navAt-1e-9){
  c.navAt+=.02;
  updateSensors(a,at);
 }
 Vec n=normal(d,t,k,s);
 nav.normal+=(n+noise(c.rng)*(.002*sig)-nav.normal)*.09;
 nav.spin+=(s.r.w.z+.08*sig*randomSigned(c.rng)-nav.spin)*.10;
 nav.air+=(nav.velocity-m.wind*p.windGain-nav.air)*.065;
 Vec y=s.B.y.plane().unit();
 double phase=atan2(-y.x,y.y)+p.phaseBias*rad+.0015*sig*randomSigned(c.rng);
 nav.phase=phase;
 auto& cmd=c.command;
 cmd.heading=c.targetHeading;cmd.elevation=c.targetElevation;
 cmd.pan=m.pan;
 bool atStop=(cmd.elevation>=(p.hardware>.5?40:55)*rad&&m.elev>0)||(cmd.elevation<=(p.hardware>.5?-60:-78)*rad&&m.elev<0);
 cmd.tilting=atStop?0:m.elev;
 cmd.lock=m.lock;cmd.off=m.off;
 c.angAcc=(s.r.w-c.prevW)/dt;c.prevW=s.r.w;
 State future=s;
 double horizon=(p.delay+1)*.001*p.lagComp;
 future.r.w+=c.angAcc*horizon;
 future.B=s.B.turn(s.B.global(s.r.w)*horizon);
 future.r.phase+=(s.r.q-s.r.w.z)*horizon;
 future.r.pitch+=s.r.pitchRate*horizon;
 future.r.roll+=s.r.rollRate*horizon;
 Vec perturbation=noise(c.rng)*(.0008*sig);
 Vec direct=servo(d,s,cmd,perturbation,c.angAcc);
 if(p.lagComp>0){
  Vec now=servo(d,s,cmd,{},c.angAcc);
  Vec later=servo(d,future,cmd,{},c.angAcc);
  direct.z=clip(direct.z+(later.z-now.z)*.3,p.yawTorque*.001);
 }
 if(!cmd.lock||!d.K)c.yawInt=0;
 else{
  Frame f=s.B.transform(optical(d,s.r).lens);
  double error=difference(f,angles(cmd.heading,cmd.elevation)).dot(s.B.z)+perturbation.z;
  double limit=p.yawTorque*.001;
  double acceleration=(cmd.pan-c.filteredPan)/.006;
  direct.z+=p.yawKick*d.K*acceleration/max2(.5,s.B.z.z);
  if(mag(error)<.045&&mag(direct.z)<limit*.8)
   c.yawInt=clip(c.yawInt+dt*p.yawIntegral*d.K*sq(2*pi*p.yawHz)*error,min2(.0012,.3*limit));
  direct.z=clip(direct.z+c.yawInt,limit);
 }
 c.filteredPan+=(cmd.pan-c.filteredPan)*(dt/.006);
 c.gimbal=direct;
 double omega0=t.state.e.omega[0];
 cmd.power=omega0*m.throttle;cmd.flap=t.state.e.flap;
 const auto &gear=a.gear;
 if(gear.stopped()){
  cmd.power=0;
  if(gear.phase==GroundPhase::Braking){
   const double blend=bound((s.r.w.z-2)/10,0,1);
   cmd.flap+=(-p.travel*rad-cmd.flap)*blend;
  }
  return;
 }
 if(gear.phase==GroundPhase::Starting){
  double u=bound((s.t-gear.changed)/gear.ramp,0,1);
  c.alt=1;nav.spin=s.r.w.z;
  cmd.power=omega0*1.22*u*u*(3-2*u);
  return;
 }
 const bool landing=gear.phase==GroundPhase::Approach;
 if((!m.assist&&!landing)||m.off)return;
 if(s.guide){
  c.alt=1;c.nav.spin=s.r.w.z;c.nav.velocity={};
  cmd.power=omega0*min2(1.5,1.12+p.launchRamp*max2(0,s.t-1.5));return;
 }
 Vec desired=m.command(p).plane();
 const double height=gear.gap(d,s.B,p.hardware>.5?nav.position:s.pos);
 if(p.hardware>.5&&!c.flowReady)desired={};
 c.brakingDescent=gear.enabled()&&m.velocity.z<-.01&&(c.brakingDescent||height<.35);
 const bool brakeForTouchdown=landing||c.brakingDescent;
 if(gear.enabled())desired*=brakeForTouchdown?0:bound((height-.06)/.18,0,1);
 if(desired.norm2()>.0001){
  if((desired-c.lastCommand).norm2()>1e-10||c.holding)c.linePoint=nav.position;
  c.lastCommand=desired;c.holding=false;c.holdTime=0;
  Vec side=Z.cross(desired).unit();
  desired+=side*clip(side.dot(c.linePoint-nav.position)*p.trackGain,1.5);
 }
 else if(!c.holding){
  c.lastCommand={};
  c.holdTime+=dt;
  if(nav.velocity.plane().norm()<.12||c.holdTime>1.6){c.anchor=nav.position;c.holding=true;}
 }
 c.capture=c.holding?min2(1,c.capture+dt/.65):0;
 double share=p.mode==0?0:c.capture;
 auto blend=[&](double move,double hold){return move+share*(hold-move);};
 if(c.holding&&(p.hardware<.5||c.flowReady))desired+=((c.anchor-nav.position).plane()*blend(p.kpos,p.holdPosition)).limit(1.5);
 Vec dv=desired-nav.velocity.plane();
 c.iv=(c.iv*(1-p.decay*dt)+dv.limit(1.)*(blend(p.ki,p.holdKi)*dt)).limit(2.5);
 if(p.hardware>.5&&!c.flowReady)c.iv={};
 c.acc=((dv-nav.normal.plane()*(blend(p.anticipated,p.holdDamp)*g))*blend(p.kp,p.holdKp)+c.iv).limit(p.accel);
 Vec lateral=(c.acc/g).limit(sin(p.tiltMax*rad));
 c.desiredAxis=lateral+Z*root(max2(.1,1-lateral.norm2()));
 Vec dn=(c.desiredAxis-nav.normal)*p.kAtt;
 double vz=landing?-p.approachRate:m.velocity.z;
 if(mag(vz)>.01)c.vertical=false;
 else if(!c.vertical){c.alt=max2(.08,nav.position.z+nav.velocity.z*.18);c.vertical=true;}
 if(c.vertical)vz=bound((c.alt-nav.position.z)*p.heightK,-.95,p.autoClimb);
 if(gear.enabled()){
  double climb=(p.hardware>.5?p.firstClimb:.23)+1.25*(s.t-gear.liftOff);
  if(gear.liftOff>=0)vz=min2(vz,climb);
  double descent=p.hardware>.5?p.touchSpeed+p.descentSlope*max2(0,height):.14+1.55*max2(0,height);
  if(brakeForTouchdown&&nav.velocity.plane().norm()>.35)descent=0;
  vz=max2(vz,-descent);
 }
 if(p.hardware>.5){
  const double change=(vz<0&&vz<c.verticalCommand?p.sinkAccel:p.riseAccel)*dt;
  c.verticalCommand+=clip(vz-c.verticalCommand,change);
  vz=c.verticalCommand;
 }
 const double ez=vz-nav.velocity.z;
 double trend=0;
 bool limited=false;
 if(p.hardware>.5&&p.spoolGuard>.5){
  c.filteredVz+=(nav.velocity.z-c.filteredVz)*dt/.08;
  trend=clip(nav.velocity.z-c.filteredVz,.35);
  limited=ez>0&&c.base>1.02&&c.base-s.e.omega[0]/omega0>.04;
 }
 if(!limited)c.vzInt=clip(c.vzInt+ez*p.ii*dt,p.hardware>.5?.53:.26);
 double lean=1-bound(nav.normal.z,.6,1.);
 double rpmError=1-nav.spin/w0;
 if(p.hardware>.5)c.flapInt=clip(c.flapInt+p.liftKi*(limited?.5*ez:ez)*dt,.035);
 c.base=bound(1+p.climb*(ez+.3*trend)+c.vzInt+p.spinGain*rpmError+lean*.6,.3,1.75);
 cmd.power=omega0*c.base;
 if(p.mode==0){
  Vec pulse=(dv+c.iv*.35)*p.mGain-nav.normal.plane().rotate(p.mTurn)*p.mTilt+nav.air.plane().rotate(p.mFeedAngle)*p.mFeed;
  double advance=phase+p.leadM*(atan2(w0*p.motorMs*.001,1)+w0*(p.delay+1)*.001);
  c.mod=pulse.dot(Y.rotate(advance))*root(1+sq(w0*p.motorMs*.001));
  cmd.power=omega0*bound(c.base+clip(c.mod,p.meanMod),0.,2.);
 }else{
  double authority=max2(.15,k.flap);
  Vec corr=dn.plane().rotate(p.turn)*(2*k.h)+nav.air.plane().rotate(p.cv)*(k.advance*p.feed);
  c.cyclic=-corr/authority;
  double advance=phase+p.lead*(atan2(nav.spin*p.servoMs*.001,1)+nav.spin*(p.delay+1)*.001);
  double response=root(1+sq(nav.spin*p.servoMs*.001));
  double va=nav.air.dot(nav.normal);
  double vi=t.state.e.vi;
  double vxy=max2(nav.air.norm2()-sq(va),0);
  double induced=sq(vi)/max2(.2,root(vxy+sq(max2(va+c.vi,.4*vi))));
  c.vi+=(min2(2*vi,induced)-c.vi)*dt/.09;
  double dynAngle=(p.perp*va+p.down*(c.vi-vi))/(.76*d.cfg.radius*w0);
  c.collective=clip(c.flapInt+p.cz*(ez-.4*trend)+dynAngle+p.leanFF*lean+p.spinFF*rpmError,p.collectLimit);
  c.mod=c.cyclic.dot(Y.rotate(advance))*response;
  cmd.flap=t.state.e.flap+c.collective+c.mod;
 }
}
// Predict the next camera pose for a sample-and-hold positional servo, including half a PWM frame.
inline void pointServos(Simulation& a){
 const auto& p=a.model.cfg;
 auto &s=a.s;
 const double lead=(p.servoFrame*.5+p.camMs+4)*.001*p.lookAhead;
 Frame b=s.B.turn(s.B.global(s.r.w)*lead);
 Vec side=b.global(X.rotate(s.r.phase+(s.r.q-s.r.w.z)*lead));
 Vec front=b.z.cross(side);
 double roll=atan2(side.z,b.z.z);
 double tilt=asin(clip(front.z,1.));
 if(p.camBoost!=1&&s.r.w.z>10){
  Vec axis=a.c.nav.normal.unit();
  Vec heading=front.plane().unit();
  Vec level=heading.cross(Z);
  double gain=(p.camBoost-1)*bound((s.r.w.z-10)/35,0,1);
  roll+=gain*(roll+atan2(axis.dot(level),axis.z));
  tilt+=gain*(tilt+atan2(axis.dot(heading),axis.z));
 }
 double pitch=a.in.elevation+a.in.tilting*lead-tilt;
 a.c.pitchTarget=clip(pitch,rad*(p.pitchDown-1));
 a.c.rollTarget=clip(roll,rad*17);
}
inline double servoDrive(const Params& p,double angle,double rate,double target,double inertia){
 double speed=p.camSlew*rad;
 double demand=clip((target-angle)/(.001*p.camMs),speed);
 return shaftLimit((demand-rate)*inertia/.004,rate/speed,p.camTorque*.001);
}
inline void step(Simulation& a,const Mission& m){
 if(a.s.end)return;
 auto& c=a.c;
 double dt=a.dt;
 const bool reserve=a.d.cfg.hardware>.5&&(a.o.upperWh>=.8*11.1*.65||a.o.lowerWh>=.8*7.4*.45);
 if(reserve&&a.gear.phase==GroundPhase::Parked){a.s.end=9;return;}
 if(reserve)land(a);
 else if(m.depart)depart(a);
 if(m.land)land(a);
 c.targetHeading=wrap(c.targetHeading+m.pan*dt);
 c.targetElevation=bound(c.targetElevation+m.elev*dt,(a.d.cfg.hardware>.5?-60:-78)*rad,(a.d.cfg.hardware>.5?40:55)*rad);
 if(a.s.t>=c.updateAt-1e-9){guidance(a,m);c.updateAt+=.002;}
 a.history[a.cursor]={c.command.power,c.command.flap,c.gimbal};
 int lag=int(bound(a.d.cfg.delay*.001/dt+.5,0,a.capacity-1));
 auto delayed=a.history[(a.cursor-lag+a.capacity)%a.capacity];
 a.cursor=(a.cursor+1)%a.capacity;
 a.in=c.command;a.in.power=delayed.power;a.in.flap=delayed.flap;a.in.wind=m.wind;a.in.push=m.push;
 if(a.d.cfg.hardware>.5){
  if(a.s.t>=c.servoAt-1e-9){
   c.commandAngle=delayed.flap;c.servoAt+=a.d.cfg.servoFrame*.001;
   pointServos(a);
  }
  a.in.flap=c.commandAngle;
  auto& r=a.s.r;
  delayed.cam.x=servoDrive(a.d.cfg,r.pitch,r.pitchRate,c.pitchTarget,a.d.camI);
  delayed.cam.y=servoDrive(a.d.cfg,r.roll,r.rollRate,c.rollTarget,a.d.rollI);
 }
 double incoming=a.s.vel.z;
 stepPlant(a.d,a.t,a.s,a.in,delayed.cam,dt,a.o,a.gear);
 a.gear.observe(a.d,a.s,incoming);
 measure(a.d,a.s,a.in,a.o);
}
