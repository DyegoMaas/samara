#pragma once
#include "pilot.h"

enum Test {Free, Hover, Scan, Sprint, Wind, Launch, Climb, Orbit, Coast, Stress, LongRun, Brake, Release, TiltedLaunch, SteadyWind, FreeSprint, Reversal, Chase, FullView, Circuit=20, FieldRun};
struct Trial{
 double scenario=3,dt=.001,duration=0,goal=2.5,wind=2,angle=0,seed=31,pan=90,elevation=45,lock=1,assist=1;
 double start=1,span=3,burst=.12,heading0=0,lean0=0,rpmBias=0;
 double skid=.085,ramp=1.8,returnElevation=78;
};
inline double horizon(const Trial& t){
 if(t.duration>0)return t.duration;
 switch(int(t.scenario)){
 case Circuit:return 26;
 case FieldRun:return t.start+t.span+11;
 case LongRun:return 60;
 case Scan:case Stress:return 10;
 case SteadyWind:return 24;
 case FreeSprint:return 10;
 case FullView:return 12;
 case Reversal:return 11;
 case Chase:return 20;
 case Orbit:return 16;
 case Launch:case TiltedLaunch:return 8;
 default:return 8;
 }
}
enum class Start { Reference, Ground, Air };
inline void resetTest(Simulation& a,Params p,Trial t,Start mode=Start::Reference){
 const bool rest=t.scenario==Circuit||t.scenario==FieldRun||mode==Start::Ground;
 const double skid=rest||mode==Start::Air||p.hardware>.5?t.skid:0;
 bool ground=rest||t.scenario==Launch||t.scenario==TiltedLaunch;
 init(a,p,ground,rest||t.scenario==TiltedLaunch,t.dt,unsigned(t.seed),skid);
 a.gear.ramp=t.ramp;
 if(t.heading0!=0){
  a.s.B=a.s.B.turn(Z*(t.heading0*rad));a.s.vel=a.s.vel.rotate(t.heading0*rad);
  a.s.r.phase-=t.heading0*rad;
 }
 if(t.lean0!=0)a.s.B=a.s.B.turn(X*(t.lean0*rad));
 a.s.r.w*=1+t.rpmBias;
 if(rest)park(a);
}
inline void finishTest(Simulation& a,const Trial& t){
 if(a.s.end)return;
 if(a.s.guide)a.s.end=6;
 if(t.scenario==Circuit&&t.duration==0&&a.gear.landings<2)a.s.end=8;
 if(t.scenario==FieldRun&&t.duration==0&&(a.gear.landings!=1||a.gear.touch+1e-7<t.start+t.span+3))a.s.end=10;
}
inline Mission schedule(const Trial& t,double time){
 Mission m;
 Vec f=X.rotate(t.angle*rad),side=Z.cross(f);
 m.assist=t.assist>.5;m.lock=t.lock>.5;
 if(t.scenario==Circuit){
  const double lap=time<13?time:time-13;
  m.depart=lap<.05;
  m.land=lap>=6&&lap<6.05;
  if(lap>=3.8&&lap<4.8)m.pan=(time<13?1:-1)*t.pan*rad;
  return m;
 }
 double u=time-t.start+1e-8;
 if(t.scenario==FieldRun){
  m.depart=time<.02;
  m.land=u>=t.span+3&&u<t.span+3.04;
  if(u>=0&&u<t.span)m.velocity=f*t.goal;
  if(u>=1&&u<5)m.pan=t.pan*rad;
  if(u>=1&&u<2)m.elev=-t.elevation*rad;
  if(u>=4&&u<5)m.elev=t.elevation*rad;
  if(u>=2&&u<2.8)m.wind=side*t.wind;
  if(u>=3.8&&u<4.1)m.push=f*t.burst;
  return m;
 }
 if(u<0)return m;
 int test=int(t.scenario);
 if(test==SteadyWind)m.wind=side*(t.wind*bound(min2(u,17-u),0,1));
 if(test==FreeSprint&&u<3)m.lock=false;
 if(test==Sprint||test==Stress||test==Brake||test==FreeSprint||test==FullView){
  if(u<t.span)m.velocity=f*t.goal;
 }
 if(test==Wind||test==Scan||test==Stress||test==LongRun||test==FreeSprint||test==FullView){
  double tm=test==LongRun?u-10*__builtin_floor(u/10.):u;
  if(tm>=.7&&tm<1.5){
   double shape=bound(min2(tm-.7,1.5-tm)*10,0,1);
   m.wind=side*(shape*t.wind);
  }
  if(tm>=3.7&&tm<4.05)m.push=f*t.burst;
 }
 if(test==Scan||test==Stress||test==LongRun||test==FreeSprint){
  double tm=test==LongRun?u-10*__builtin_floor(u/10.):u;
  if(tm<4)m.pan=t.pan*rad;
  else if(tm>=5&&tm<7)m.pan=-t.pan*rad;
  if(tm<1)m.elev=-t.elevation*rad;
  else if(tm>=3&&tm<4)m.elev=t.elevation*rad;
  else if(tm>=5&&tm<6)m.elev=.5*t.elevation*rad;
  else if(tm>=6&&tm<7)m.elev=-.5*t.elevation*rad;
 }
 if(test==FullView){
  if(u<4)m.pan=t.pan*rad;
  else if(u<8)m.pan=-t.pan*rad;
  if(u<1.6)m.elev=45*rad;
  else if(u>=2&&u<5.6)m.elev=-45*rad;
  else if(u>=6&&u<6+t.returnElevation/45)m.elev=45*rad;
 }
 if(test==Reversal){
  if(u<t.span)m.velocity=f*t.goal;
  else if(u<2*t.span)m.velocity=-f*t.goal;
 }
 if(test==Chase&&u<15){
  m.follow=true;
  double a=t.pan*rad;
  m.pan=(u<4||u>=9)?a:-a;
  double heading=u<4?a*u:u<9?a*(8-u):a*(u-10);
  m.velocity=Y.rotate(heading)*t.goal;
  if(u<1)m.elev=-t.elevation*rad;
  else if(u>=7&&u<8)m.elev=t.elevation*rad;
  if(u>3&&u<10)m.wind=side*(t.wind*bound(min2(u-3,10-u),0,1));
 }
 if(test==Climb&&u<t.span)m.velocity=Z*t.goal;
 if(test==Orbit&&u<12){
  double phi=u*2*pi/12;
  m.velocity={t.goal*cos(phi),t.goal*sin(2*phi),0};m.pan=pi/6;
 }
 if(test==Coast)m.off=true;
 if(test==Release&&u<3)m.lock=false;
 return m;
}
struct Metrics{
 double end=0,time=0,trim=0,margin=0,rpm=0,hoverW=0,cone=0,weight=0,energy=0;
 double peakW=0,meanW=0,meanProp=0,rpmProp=0,extrap=0,windmill=0,stall=0,reverse=0;
 double dz=0,dr=0,finalZ=0,finalV=0,finalDr=0,worstTilt=0,worstLean=0;
 double camMax=0,camRms=0,rollMax=0,rollRms=0,camSat=0,yawPeak=0,forceMax=0;
 double sat=0,flapSat=0,vmax=0,vExit=0,vCruise=0,acc=0,brake=0,stop=-1,dist=-1;
 double cross=0,rmsV=0,rmsZ=0,rmsR=0,maxVZ=0,time90=-1,settle=0,overshoot=0;
 double liftOff=-1,revZero=-1,revDist=-1,rev90=-1,revExit=0,revBrake=0,revStop=-1;
 double landings=0,peakLoad=0,maxImpact=0,maxCompression=0;
 double touchAt=-1,peakFoot=0,upperWh=0,lowerWh=0,mainPeak=0,lowerPeak=0,busPeak=0,motorPeak=0;
 double sparMoment=0,wingRpmMax=0,maxThrust=0,peakLift=0,gyroMax=0,yawDriveMax=0;
 double moveDz=0,moveRms=0,moveCam=0,moveMax=0,moveCross=0,moveMain=0,moveLower=0,moveLimited=0;
 double holdMain=0,holdLower=0,holdSpin=0,holdProp=0,holdThrust=0,moveBlind=0,floorMin=999;
 double maxHinge=0,maxSlew=0,minClearance=999,steadyError=0,steadyPeak=0,spinMax=0,recovery=-1,camTail=0,rollTail=0,axialPeak=0,propMean=0,climbPeak=0,drop=0,tip=0,battery=0,armBack=0,Iz=0,Iy=0,flapMax=0,camSpin=0;
};
struct Recorder{
 Vec vBuf[512]={},sum,smoothed[1024]={},prev,brakePos;
 int index=0,vCount=0,count=0,cruise=0,tail=0;
 int moving=0,hovering=0;
 Vec startPos;
 double relock=0,low=0,brakeDist=0,brakeTime=0;
 Metrics m;
 void start(const Simulation& a){
  m.trim=a.t.ok;m.margin=1-a.t.powerShare;m.rpm=a.t.rpm;m.hoverW=a.t.watts;
  m.cone=a.t.tilt/rad;m.weight=a.d.m*1000;m.battery=a.d.battery*1000;m.armBack=a.d.bx;
  m.Iz=a.d.inertia.z;m.Iy=a.d.inertia.y;
 }
 void add(const Simulation& a,const Trial& t){
  const auto& s=a.s;const auto& o=a.o;double dt=a.dt;
  const int smooth=int(.1/dt+.5),window=int(.25/dt+.5);
  int at=index%smooth;
  sum+=s.vel-vBuf[at];vBuf[at]=s.vel;
  vCount+=vCount<smooth;
  Vec avg=sum/double(vCount);
  Vec axis=t.scenario==Climb?Z:X.rotate(rad*t.angle),side=Z.cross(axis);
  double v=axis.dot(avg);
  double acc=(avg-smoothed[index%window]).dot(axis)/.25;
  smoothed[index%window]=avg;index++;
  double u=s.t-t.start,after=u-t.span;
  if(u>=.2&&after<.001){
   m.acc=max2(m.acc,acc);m.vmax=max2(m.vmax,v);
   if(v>=.9*t.goal&&m.time90<0)m.time90=u-.05;
   if(after>=-.5){m.vCruise+=v;cruise++;}
  }
  if(t.scenario==Reversal&&after>=-1e-8){
   if(after<t.span){
    m.revBrake=max2(m.revBrake,-acc);
    if(m.revZero<0&&v<=0){m.revZero=after;m.revDist=(s.pos-brakePos).dot(axis);}
    if(m.rev90<0&&v<=-.9*t.goal)m.rev90=after;
   }else if(after<t.span+dt-.00000001)m.revExit=v;
  }
  if(after>=-1e-8&&(t.scenario!=FieldRun||after<3)){
   if(after<dt-.00000001){brakePos=s.pos;m.vExit=v;}
   m.brake=max2(m.brake,-acc);
   if(avg.norm()<.15&&(t.scenario!=Reversal||after>=t.span)){
    if(low==0){brakeTime=after;brakeDist=(s.pos-brakePos).norm();}
    low+=dt;
    if(low>=.5&&m.stop<0){m.stop=max2(0,brakeTime);m.dist=brakeDist;}
   }else low=0;
   m.overshoot=max2(m.overshoot,(s.pos-brakePos).dot(axis));
  }
  if((t.scenario==Launch||t.scenario==TiltedLaunch)&&!s.guide&&m.liftOff<0)m.liftOff=s.t;
  if(a.gear.enabled()){
   if(m.liftOff<0)m.liftOff=a.gear.liftOff;
   m.landings=a.gear.landings;
   m.peakLoad=max2(m.peakLoad,a.gear.support.load);
   m.peakFoot=max2(m.peakFoot,a.gear.support.peakFoot);
   m.touchAt=a.gear.touch;
   m.maxImpact=max2(m.maxImpact,a.gear.impact);
   m.maxCompression=max2(m.maxCompression,a.gear.support.travel);
  }
  if(a.d.cfg.hardware>.5){
   m.sparMoment=max2(m.sparMoment,mag(o.air.ml-.068*o.air.L));
   m.wingRpmMax=max2(m.wingRpmMax,mag(s.r.w.z)*30/pi);
   m.maxThrust=max2(m.maxThrust,mag(o.air.prop));m.peakLift=max2(m.peakLift,mag(o.air.L));
   m.gyroMax=max2(m.gyroMax,a.d.prop.inertia*s.e.omega[0]*root(sq(s.r.w.z)+sq(s.r.w.x)));
   m.yawDriveMax=max2(m.yawDriveMax,mag(o.bearingDrive)*1000);
   m.upperWh=o.upperWh;m.lowerWh=o.lowerWh;
   m.mainPeak=max2(m.mainPeak,o.upperW);m.lowerPeak=max2(m.lowerPeak,o.lowerW);
   m.busPeak=max2(m.busPeak,o.upperW/a.d.cfg.voltage);m.motorPeak=max2(m.motorPeak,o.amps);
   if(a.gear.enabled())m.floorMin=min2(m.floorMin,clearance(a.d,s));
   if(t.scenario==FieldRun&&u>=-2-1e-8&&after<3-1e-8){
    if(u<-1e-8){
     startPos=s.pos;
     m.holdMain+=o.upperW;m.holdLower+=o.lowerW;
     m.holdSpin+=s.r.w.norm()*30/pi;m.holdProp+=s.e.omega[0]*30/pi;
     m.holdThrust+=o.air.prop;
     hovering++;
    }else{
     m.moveCross=max2(m.moveCross,mag(side.dot(s.pos-startPos)));
     m.moveDz=max2(m.moveDz,mag(s.pos.z-1));
     m.moveRms+=sq(s.pos.z-1);
     m.moveCam+=sq(o.pointError/rad);m.moveMax=max2(m.moveMax,o.pointError/rad);
     m.moveMain+=o.upperW;m.moveLower+=o.lowerW;
     m.moveLimited+=o.peakShare>.995;m.moveBlind+=!a.c.flowReady;
     moving++;
    }
   }
  }
  if(t.scenario==Reversal&&m.stop>=0)m.revStop=m.stop-t.span;
  m.end=s.end;m.time=s.t;
  if(after>=-1e-8&&(t.scenario==Release||t.scenario==FreeSprint)){
   if(o.pointError<rad&&mag(o.rollError)<rad){
    relock+=dt;
    if(relock>=.5&&m.recovery<0)m.recovery=max2(0,after-relock+dt);
   }else relock=0;
  }
  if(s.t>=horizon(t)-1){
   m.camTail=max2(m.camTail,o.pointError/rad);m.rollTail=max2(m.rollTail,mag(o.rollError/rad));
   tail++;m.finalV=max2(m.finalV,avg.norm());m.finalDr=max2(m.finalDr,s.pos.plane().norm());m.finalZ=max2(m.finalZ,mag(s.pos.z-1));
  }
  if(s.t>=.2){
   count++;
   if(t.scenario==Launch||t.scenario==TiltedLaunch){
    m.dz=max2(m.dz,s.pos.z-1);
   }else m.dz=max2(m.dz,mag(s.pos.z-1));
   m.drop=max2(m.drop,1-s.pos.z);m.propMean+=s.e.omega[0]*30/pi;
   m.dr=max2(m.dr,s.pos.plane().norm());
   m.cross=max2(m.cross,mag(side.dot(s.pos)));
   if(s.t>8&&s.t<16)m.steadyError=max2(m.steadyError,s.pos.plane().norm());
   if(t.scenario==SteadyWind&&s.t>8&&s.t<16)m.steadyPeak=max2(m.steadyPeak,mag(s.pos.z-1));
   m.maxHinge=max2(m.maxHinge,mag(o.shaft)*1000);
   m.maxSlew=max2(m.maxSlew,mag(o.rate)/rad);
   m.minClearance=min2(m.minClearance,clearance(a.d,s));
   m.spinMax=max2(m.spinMax,mag(s.r.w.z-s.r.q)*30/pi);
   m.worstTilt=max2(m.worstTilt,o.aTilt/rad);
   m.worstLean=max2(m.worstLean,o.jointTilt/rad);
   m.peakW=max2(m.peakW,o.watts);m.meanProp+=o.watts;m.energy=o.wh;
   m.rpmProp=max2(m.rpmProp,s.e.omega[0]*30/pi);m.tip=max2(m.tip,s.r.w.z*a.d.cfg.radius);
   bool outside=false;
   for(int j=0;j<a.d.count;j++){
    double speed=s.e.omega[j]*30/pi;
    const double minRpm=a.d.cfg.hardware>.5?2000:a.d.prop.rpm*.95;
    const double maxRpm=a.d.cfg.hardware>.5?18000:a.d.prop.rpm*1.05;
    outside=outside||speed>maxRpm||speed<minRpm||o.air.J[j]>a.d.prop.limit||o.air.J[j]<0;
   }
   m.extrap+=outside;m.windmill+=o.air.prop<0;m.stall+=o.air.stall;m.reverse+=o.air.reverse;
   m.axialPeak=max2(m.axialPeak,mag(o.acc.z));m.climbPeak=max2(m.climbPeak,avg.z);
   m.maxVZ=max2(m.maxVZ,mag(avg.z));
   m.rmsV+=avg.norm2();m.rmsZ+=sq(s.pos.z-1);m.rmsR+=s.pos.plane().norm2();
   m.flapMax=max2(m.flapMax,mag(s.e.flap)/rad);m.camSpin=max2(m.camSpin,mag(s.r.q));
   if(a.d.K>0){
    m.camMax=max2(m.camMax,o.pointError/rad);m.camRms+=sq(o.pointError/rad);
    m.rollMax=max2(m.rollMax,mag(o.rollError/rad));m.rollRms+=sq(o.rollError/rad);
    m.yawPeak=max2(m.yawPeak,mag(o.bearingDrive)*1000);m.forceMax=max2(m.forceMax,o.reaction);
   }
   if(s.t>5.05&&(avg.norm()>.12||mag(s.pos.z-1)>.05||s.pos.plane().norm()>.1))m.settle=s.t-5.05;
  }
 }
 Metrics finish(const Simulation& a){
  double scale=1./max2(count,1);
  m.meanW=m.energy*3600/max2(m.time,.001);
  m.meanProp*=scale;m.propMean*=scale;m.extrap*=scale;m.windmill*=scale;m.stall*=scale;m.reverse*=scale;
  m.rmsV=root(m.rmsV*scale);m.rmsR=root(m.rmsR*scale);m.rmsZ=root(m.rmsZ*scale);
  m.camRms=root(m.camRms*scale);m.rollRms=root(m.rollRms*scale);
  m.sat=a.o.tSat/max2(m.time,.001);m.flapSat=a.o.tFlap/max2(m.time,.001);m.camSat=a.o.tCamera/max2(m.time,.001);
  m.vCruise/=max2(1,cruise);
  if(moving){
   m.moveCam=root(m.moveCam/moving);m.moveRms=root(m.moveRms/moving);
   m.moveMain/=moving;m.moveLower/=moving;
   m.moveLimited/=moving;m.moveBlind/=moving;
  }
  if(hovering){
   m.holdMain/=hovering;m.holdLower/=hovering;m.holdSpin/=hovering;m.holdProp/=hovering;m.holdThrust/=hovering;
  }
  return m;
 }
};
