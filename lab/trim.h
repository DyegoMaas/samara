#pragma once
#include "model.h"

struct Trim{
 State state;
 Flow flow;
 Vec axis;
 double rpm=0,watts=0,powerShare=0,residual=0,tilt=0;
 double cost[4]={};
 bool ok=false;
};
inline double meanInflow(const Geometry& d,double f){
 return root(max2(0,f)/(2*d.cfg.rho*d.disc));
}
inline Trim equilibrium(const Geometry& d,const double *x){
 Trim t;
 const Params& p=d.cfg;
 double c=x[2]*70,omega=x[3]*1800;
 t.state.r.w={x[0]*c,x[1]*c,c};
 Vec w=t.state.r.w,n=w.unit();
 t.axis=n;t.rpm=w.norm()*30/pi;t.tilt=safeAngle(n.z);
 Vec right=Y.cross(n).unit(),front=n.cross(right);
 t.state.B=Frame{right,front,n}.transpose();
 t.state.r.q=d.K>0?c-w.norm():0;
 t.state.e.omega[0]=omega;t.state.e.omega[1]=d.count==2?omega:0;
 t.state.e.vi=meanInflow(d,d.m*g);t.state.e.flap=p.servoTrim*rad;
 Vec air;
 for(int i=0;i<3;i++){
  t.flow=loads(d,t.state.r,t.state.e,air);
  air=-n.cross(t.flow.force)/(d.m*w.norm());
 }
 t.state.vel=t.state.B.global(air);
 t.state.pos={0,0,1};
 Vec H=carrier(d,w)+Z*(d.K*t.state.r.q)+t.flow.spin-t.state.r.omega()*d.camI;
 Vec torque=t.flow.moment-w.cross(H);
 t.cost[0]=torque.x/.04;t.cost[1]=torque.y/.25;t.cost[2]=torque.z/.06;
 t.cost[3]=(t.flow.force.dot(n)-d.m*g)/(d.m*g);
 for(double v:t.cost)t.residual+=v*v;
 t.watts=t.flow.shaft/p.efficiency;
 for(int i=0;i<d.count;i++)t.powerShare=max2(t.powerShare,d.count*t.flow.Q[i]*omega/(p.watts*p.efficiency));
 if(p.hardware>.5){
  auto m=S1::motorPoint(p,omega,t.flow.Q[0]);
  t.watts=m.watts;
  t.powerShare=max2(m.share,omega*30/pi/d.rpmLimit);
 }
 t.ok=t.residual<1e-8&&t.tilt<.55&&t.flow.L>0;
 return t;
}

inline Trim trim(const Geometry& d){
 double x[4]={.055,0,1,1};
 double lo=.15,hi=3;
 for(int k=0;k<10;k++){
  x[2]=(lo+hi)/2;
  if(equilibrium(d,x).cost[3]<0)lo=x[2];else hi=x[2];
 }
 lo=.1;hi=2.5;
 for(int k=0;k<10;k++){
  x[3]=(lo+hi)/2;
  if(equilibrium(d,x).cost[2]<0)lo=x[3];else hi=x[3];
 }
 Trim t=equilibrium(d,x);
 for(int it=0;it<20&&t.residual>1e-16;it++){
  double jac[4][5];
  for(int j=0;j<4;j++){
   x[j]+=.000002;
   Trim u=equilibrium(d,x);x[j]-=.000002;
   for(int i=0;i<4;i++)jac[i][j]=(u.cost[i]-t.cost[i])/.000002;
   jac[j][4]=-t.cost[j];
  }
  for(int col=0;col<4;col++){
   for(int r=col+1;r<4;r++)if(mag(jac[r][col])>mag(jac[col][col]))
    for(int j=col;j<5;j++){double v=jac[r][j];jac[r][j]=jac[col][j];jac[col][j]=v;}
   double diag=jac[col][col];if(mag(diag)<1e-12)return t;
   for(int j=col;j<5;j++)jac[col][j]/=diag;
   for(int r=0;r<4;r++)if(r!=col){
    double k=jac[r][col];for(int j=col;j<5;j++)jac[r][j]-=k*jac[col][j];
   }
  }
  bool better=false;
  for(double step=1;step>.001;step*=.5){
   double trial[4];for(int j=0;j<4;j++)trial[j]=x[j]+step*jac[j][4];
   if(trial[2]<.12||trial[2]>4||trial[3]<.1||trial[3]>4||mag(trial[0])>.8||mag(trial[1])>.8)continue;
   Trim u=equilibrium(d,trial);
   if(u.residual<t.residual){
    t=u;for(int j=0;j<4;j++)x[j]=trial[j];better=true;break;
   }
  }
  if(!better)break;
 }
 return t;
}
