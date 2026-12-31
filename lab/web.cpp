#include "tests.h"
#include "fields.h"

static Simulation sim;
static Trial trial;
static Recorder rec;
static Mission mission;
static Params input;
static double params[sizeof(Params)/sizeof(double)];
static double config[sizeof(Trial)/sizeof(double)];
static double metrics[sizeof(Metrics)/sizeof(double)];
static double state[144];
static double angle[2],clockAt;

extern "C" {
double *paramsPtr(){return params;}
double *trialPtr(){return config;}
double *metricsPtr(){return metrics;}
double *statePtr(){return state;}

// Return the six nominal masses and the fitted tray positions for an independent bench reading.
double *weigh(double hardware,double motor,double prop,double wing,double battery,double esc,double servo){
 static double data[12];
 Params p;
 p.hardware=hardware;
 p.massM1=motor;p.massH1=prop;p.massWing=wing;p.massBT1=battery;p.massESC=esc;p.massS1=servo;
 const auto b=S1::weigh(p);
 auto groups=S1::scale(hardware);
 for(int i=0;i<6;i++)data[i]=groups[i].mass;
 data[6]=S1::data(hardware).mass+b.mass;
 data[7]=b.dx;data[8]=b.dy;data[9]=b.dz;data[10]=b.station;data[11]=b.fits;
 return data;
}

void restart(int mode){
 decode(params,input);
 decode(config,trial);
 resetTest(sim,input,trial,Start(mode));
 if(sim.d.invalid||!sim.t.ok)sim.s.end=sim.d.invalid?10+sim.d.invalid:14;
 rec={};rec.start(sim);rec.m.end=sim.s.end;
 angle[0]=.65;angle[1]=2.1;clockAt=horizon(trial);
 if(!sim.s.guide&&!sim.gear.stopped()&&!sim.s.end){
  sim.o.watts=sim.t.watts;
  sim.o.total=sim.t.watts+.75+(input.mode!=0?input.flapPower:0)+(input.load>0?input.camPower:0);
  if(input.hardware>.5){
   sim.o.upperW=sim.t.watts+1.35+input.flapPower;sim.o.lowerW=input.camPower;
   sim.o.total=sim.o.upperW+sim.o.lowerW;
  }
 }else sim.o.air={};
 mission={};
 mission.lock=trial.lock>.5;
}
void manual(double x,double y,double z,double pan,double elevation,int lock,int assist,
            double throttle,double windX,double windY,int cut,int follow){
 mission.follow=follow;
 mission.velocity={x,y,z};
 mission.pan=pan*rad;mission.elev=elevation*rad;
 mission.lock=lock;mission.assist=assist;
 mission.throttle=throttle;mission.wind={windX,windY,0};mission.off=cut;
}
void flyFree(){
 trial.scenario=Free;
 mission={};
}
void gearCommand(int takeoff){
 if(sim.s.end||trial.scenario!=Free)return;
 if(takeoff)depart(sim);else land(sim);
}
void advance(int count){
 for(int i=0;i<count&&!sim.s.end;i++){
  if(trial.scenario!=Free){
   if(sim.s.t>=clockAt-1e-8)break;
   mission=schedule(trial,sim.s.t);
  }
  step(sim,mission);
  for(int j=0;j<sim.d.count;j++)angle[j]=wrap(angle[j]-spinSign(sim.d,j)*sim.s.e.omega[j]*sim.dt);
  if(trial.scenario!=Free&&sim.s.t>=clockAt-1e-8)finishTest(sim,trial);
  rec.add(sim,trial);
 }
}
void snapshot(){
 const auto& d=sim.d;const auto& s=sim.s;const auto& o=sim.o;const auto& c=sim.c;
 Metrics saved=rec.m;
 encode(rec.finish(sim),metrics);
 rec.m=saved;
 int index=0;
 auto scalar=[&](double x){state[index++]=x;};
 auto vec=[&](Vec v){scalar(v.x);scalar(v.y);scalar(v.z);};
 auto basis=[&](Frame b){vec(b.x);vec(b.y);vec(b.z);};
 scalar(s.t);scalar(s.end);scalar(s.guide);scalar(clockAt);
 vec(s.pos);vec(s.vel);vec(rec.sum/max2(1,rec.vCount));basis(s.B);basis(o.lens);
 vec(s.r.w);scalar(s.r.q);scalar(s.r.phase);scalar(s.r.pitch);scalar(s.r.roll);
 scalar(c.targetHeading);scalar(c.targetElevation);scalar(o.pointError/rad);scalar(o.rollError/rad);
 scalar(o.reaction);scalar(o.joint*1000);scalar(o.relative*30/pi);
 scalar(s.e.omega[0]*30/pi);scalar(s.e.omega[1]*30/pi);
 scalar(angle[0]);scalar(angle[1]);scalar(s.e.flap/rad);scalar(s.e.vi);
 scalar(o.air.L);scalar(o.air.ml);scalar(o.air.prop);scalar(o.watts);scalar(o.total);scalar(o.wh);
 scalar(o.aTilt/rad);scalar(o.jointTilt/rad);
 scalar(o.acc.z);scalar(s.B.z.z*o.air.L+s.B.y.z*((d.cfg.hardware>.5?-1:1)*o.air.prop-o.air.D));
 scalar(d.upper);scalar(d.lower);scalar(d.arm);scalar(d.bx);scalar(d.battery);
 scalar(d.wingMass);scalar(d.hubMass);scalar(d.motorMass);scalar(d.area);scalar(d.prop.d);
 scalar(d.count);scalar(d.axle[0]);scalar(d.axle[1]);scalar(d.m);
 scalar(sim.t.watts);scalar(sim.t.rpm);scalar(sim.t.tilt/rad);scalar(sim.t.state.e.omega[0]*30/pi);
 scalar(sim.t.powerShare);scalar(o.air.stall);scalar(o.air.reverse);
 vec(mission.command(d.cfg));vec(mission.wind);vec(mission.push);
 scalar(mission.lock);scalar(mission.pan);scalar(mission.elev);
 scalar(o.peakShare);scalar(o.bearingDrive*1000);scalar(s.e.omega[0]*30/pi/d.prop.rpm);
 scalar(sim.in.flap/rad);vec(c.nav.normal);vec(c.desiredAxis);vec(o.cameraOmega);
 scalar(o.air.J[0]);scalar(d.prop.limit);scalar(o.air.force.dot(s.B.local(Z)));scalar(clearance(d,s));scalar(o.shaft*1000);scalar(o.rate/rad);scalar(sim.model.cfg.lead);
 const Gear& h=sim.gear;
 scalar(int(h.phase));scalar(d.skid);scalar(h.height(d));scalar(h.azimuth);
 scalar(max2(0,h.gap(d,s.B,s.pos)));scalar(h.support.load);scalar(h.support.travel);
 scalar(h.liftOff);scalar(h.touch);scalar(h.impact);scalar(o.spinTorque*1000);
 scalar(o.amps);scalar(o.upperW);scalar(o.lowerW);scalar(o.upperWh);scalar(o.lowerWh);
 scalar(c.flowReady);scalar(c.opticalHeight);scalar(h.support.peakFoot);scalar(h.landings);
}
}
