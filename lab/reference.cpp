#include <cstdio>
#include "trim.h"

// Use measured mass and installation angles, then solve only for the hover rate.
int main(){
 const double cone=5.1*rad,beta=14.4*rad,weight=.032*g,project=cos(cone);
 for(int polar=0;polar<=1;polar++){
  Params params;
  params.polar=polar;params.radius=.361;
  Geometry d=geometry(params);d.count=0;d.N=64;d.area=0;
  for(int i=0;i<d.N;i++){
   double dr=.361/d.N,r=dr*(i+.5),c=0;
   double x[]={0,.089,.18,.288,.361},y[]={.05,.101,.153,.104,0};
   // A piecewise cubic uses the five stations of Fig. 6(a).
   int k=r<x[1]?0:r<x[2]?1:r<x[3]?2:3;
   double t=(r-x[k])/(x[k+1]-x[k]);
   double grad[]={.20127322,.76058687,.18969094,-1.05888605,-1.77297074};
   c=(1+2*t)*sq(1-t)*y[k]+t*sq(1-t)*(x[k+1]-x[k])*grad[k]+(3-2*t)*sq(t)*y[k+1]+(t-1)*sq(t)*(x[k+1]-x[k])*grad[k+1];
   d.blade[i]={r*project,c*dr,beta};d.area+=c*dr;
  }
  Engine e;e.vi=meanInflow(d,weight);
  auto eval=[&](double rate){
   Rotor r;r.w.z=rate;
   Flow f=loads(d,r,e,{});
   const double thrust=f.wingQ*project/(.25*cos(beta));
   return project*f.L+sin(beta)*thrust;
  };
  double lo=5,hi=90;
  for(int i=0;i<52;i++){
   double mid=(lo+hi)*.5;
   if(eval(mid)<weight)lo=mid;else hi=mid;
  }
  printf("%d,%.6f,%.6f,%.6f,%.6f,%.6f\n",polar,lo,100*(lo/25-1),eval(25),weight,d.area);
 }
}
