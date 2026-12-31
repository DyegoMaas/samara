#include "tests.h"
#include <cstdio>
#include <initializer_list>

static void balance(){
 unsigned rng=12;
 double maxError=0,maxEnergy=0;
 for(int i=0;i<2048;i++){
  Params p;p.mode=i%3;p.rollFirst=(i/7)%2;p.load=.08+.05*randomSigned(rng);
  p.jointFriction=0;
  Geometry d=geometry(p); Rotor r;
  r.w=noise(rng)*15+Z*65;r.q=randomSigned(rng)*11;r.phase=pi*randomSigned(rng);
  r.roll=randomSigned(rng);r.pitch=randomSigned(rng);r.pitchRate=8*randomSigned(rng);r.rollRate=7*randomSigned(rng);

  Engine e;e.flapRate=randomSigned(rng)*10;e.omega[0]=1700;e.omega[1]=p.mode==2?1400:0;
  Flow f;f.moment=noise(rng)*.7;f.spin=spinVector(d,e);
  Drive act;act.flapAccel=randomSigned(rng)*3000;act.gimbal=noise(rng)*.003;act.rotor[0]=randomSigned(rng)*3e4;act.rotor[1]=randomSigned(rng)*3e4;
  auto dr=dynamics(d,r,f,act).deriv;
  double dt=1e-6;
  auto sample=[&](double delta){
   Rotor moved=r.shift(dr,delta);
   Engine em=e;em.flapRate+=delta*act.flapAccel;for(int j=0;j<d.count;j++)em.omega[j]+=delta*act.rotor[j];
   return Frame{}.turn(r.w*delta).global(momentum(d,moved,spinVector(d,em)));
  };
  maxError=max2(maxError,((sample(dt)-sample(-dt))/(2*dt)-f.moment).norm());
  // With the propeller and blade pitch held fixed, external work plus bearing work equals dT/dt.
  f.spin={};act.flapAccel=act.rotor[0]=act.rotor[1]=0;
  dr=dynamics(d,r,f,act).deriv;
  auto ke=[&](double h){
   auto v=r.shift(dr,h);auto opt=optical(d,v);Vec u=v.omega();
   return .5*(d.inertia.mul(v.w).dot(v.w)+d.K*v.q*v.q+d.camI*((u+opt.relative).norm2()-u.norm2()));
  };
  double power=r.w.dot(f.moment)+act.gimbal.x*r.pitchRate+act.gimbal.y*r.rollRate+(act.gimbal.z-.000002*r.q)*(r.q-r.w.z);
  maxEnergy=max2(maxEnergy,mag((ke(dt)-ke(-dt))/(2*dt)-power));
 }
 printf("max_dH_dt_Nm=%.7g max_dT_dt_W=%.7g\n",maxError,maxEnergy);
}

// Returns whether the pilot flies on nominal values. Sensor errors are excluded because they do reach it, as readings.
static bool blind(){
 double Params::*nominal[]={&Params::rho,&Params::liftScale,&Params::dragScale,&Params::bodyScale,&Params::propScale,
  &Params::propI,&Params::inertiaScale,&Params::bearingScale,&Params::servoMs,&Params::motorMs,&Params::delay,
  &Params::jointFriction,&Params::deltaYZ,&Params::camMs,&Params::imbalance};
 double Params::*plant[]={&Params::hingeTorque,&Params::slew,&Params::voltage,&Params::freeRpm,&Params::legDamping};
 int leaks=0,total=0;
 auto check=[&](double Params::*field,bool reset){
  Params p=prototype(),drawn;p.mismatch=1;drawn=p;drawn.*field=p.*field*1.1+.0003;
  Simulation flight,known,hidden;
  init(flight,p,false,false,.001,31,.11);init(known,p,false,false,.001,31,.11);init(hidden,drawn,false,false,.001,31,.11);
  hidden.c.command=known.c.command;
  Trial trial;trial.scenario=Stress;
  bool leak=reset&&hidden.model.cfg.*field!=known.model.cfg.*field;
  for(int i=0;i<3000;i++){
   const Mission m=schedule(trial,flight.s.t);
   step(flight,m);
   if(i%2)continue;
   for(Simulation* a:{&known,&hidden}){a->s=flight.s;a->in=flight.in;guidance(*a,m);pointServos(*a);}
   const auto &u=known.c,&v=hidden.c;
   leak|=mag(u.command.power-v.command.power)+mag(u.command.flap-v.command.flap)
        +mag(u.pitchTarget-v.pitchTarget)+mag(u.rollTarget-v.rollTarget)>1e-9;
  }
  leaks+=leak;total++;
 };
 for(auto field:nominal)check(field,true);
 for(auto field:plant)check(field,false);
 printf("pilot_leaks=%d of %d\n",leaks,total);
 return !leaks;
}

int main(){
 balance();
 const bool independent=blind();
 for(double load=.050;load<.111;load+=.059){
  for(double dt=.001;dt>.000249;dt*=.5){
   Params p;p.load=load;
   Simulation a;init(a,p,false,false,dt);
   auto h=momentum(a.d,a.s.r,spinVector(a.d,a.s.e));
   Vec H0=a.s.B.global(h),accum={};
   double err=0;
   Trial trial;trial.scenario=Stress;
   double orth=0;
   for(int i=0;i<int(10./dt);i++){
    auto s0=a.s;step(a,schedule(trial,a.s.t));
    Frame mid=s0.B.turn(s0.B.global(s0.r.w)*(.5*dt));
    accum+=mid.global(a.o.air.moment)*dt;
    auto s=a.s;
    Vec H=s.B.global(momentum(a.d,s.r,spinVector(a.d,s.e)));
    err=max2(err,(H-H0-accum).norm());
    orth=max2(orth,(s.B.x.cross(s.B.y)-s.B.z).norm());
   }
   printf("%.0fg %.2fms dH/H0=%.7g axis=%.7g\n",(load+p.rotor)*1000,dt*1000,err/H0.norm(),orth);
  }
 }
 return !independent;
}
