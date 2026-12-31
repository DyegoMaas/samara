#include <cstdio>
#include <string>
#include <vector>
#include <cstdlib>
#include <climits>
#include <cmath>
#include <iterator>
#include <iostream>
#include <sstream>
#include <iomanip>
#include <cstring>
#include "tests.h"
#include "fields.h"

struct Job{Params p;Trial t;Metrics result;};
bool validJob(const Job& job){
 const auto& t=job.t;
 const auto& p=job.p;
 for(double mass:{p.massM1,p.massH1,p.massWing,p.massBT1,p.massESC,p.massS1})
  if(mass<0||mass>=.5||(mass>0&&p.hardware<.5))return false;
 double prop=job.p.prop;
 return prop>=0&&prop<std::size(props)&&prop==std::floor(prop)
     &&((t.scenario>=Free&&t.scenario<=FullView)||t.scenario==Circuit||t.scenario==FieldRun)&&t.scenario==std::floor(t.scenario)
     &&t.seed>=0&&t.seed<=UINT_MAX
     &&t.skid>0&&t.ramp>0&&t.dt>=.00025&&t.dt<=.002
     &&p.delay>=0&&p.delay*.001/t.dt+.5<Simulation::capacity
     &&t.duration>=0&&horizon(t)/t.dt+.5<=INT_MAX;
}
template<size_t N,class T>
bool set(T& target,const char* const (&labels)[N],const std::string& name,double value){
 for(size_t j=0;j<N;j++)if(name==labels[j]){
  double buffer[N];encode(target,buffer);buffer[j]=value;decode(buffer,target);return true;
 }
 return false;
}
Metrics run(Params p,Trial t){
 Simulation a;
 resetTest(a,p,t);
 Recorder rec;rec.start(a);
 if(a.d.invalid||!a.t.ok){rec.m.end=a.d.invalid?10+a.d.invalid:14;return rec.m;}
 int n=int(horizon(t)/t.dt+.5);
 for(int i=0;i<n&&!a.s.end;i++){
  step(a,schedule(t,a.s.t));rec.add(a,t);
 }
 finishTest(a,t);rec.m.end=a.s.end;
 return rec.finish(a);
}
template<size_t N,class T>
void print(const T& data,const char* const (&names)[N],bool header){
 double buffer[N];encode(data,buffer);
 for(size_t i=0;i<N;i++){
  std::cout<<',';
  if(header)std::cout<<names[i];else std::cout<<buffer[i];
 }
}
int main(){
 std::vector<Job> jobs;std::string line;
 while(std::getline(std::cin,line)){
  std::istringstream tokens(line);std::string word;Job job;
  while(tokens>>word){
   auto k=word.find('=');
   if(k==std::string::npos||!k){std::cerr<<"Expected name=value\n";return 1;}
   std::string key=word.substr(0,k);
   const char* raw=word.c_str()+k+1;
   char* end;
   double value=std::strtod(raw,&end);
   if(end==raw||*end||!std::isfinite(value)){
    std::cerr<<"Invalid value for "<<key<<"\n";return 1;
   }
   if(!set(job.p,ParamsNames,key,value)&&!set(job.t,TrialNames,key,value)){
    std::cerr<<"Unknown parameter "<<key<<"\n";return 1;
   }
  }
  if(!validJob(job)){
   std::cerr<<"Invalid mass, prop, scenario, seed, skid, ramp, delay, dt or duration on line "<<jobs.size()+1<<"\n";
   return 2;
  }
  jobs.push_back(job);
 }
 #pragma omp parallel for schedule(dynamic,1)
 for(size_t i=0;i<jobs.size();i++)jobs[i].result=run(jobs[i].p,jobs[i].t);
 std::cout<<std::setprecision(9);
 for(int i=-1;i<(int)jobs.size();i++){
  Job job=i<0?Job{}:jobs[i];
  if(i<0)std::cout<<"id";else std::cout<<i;
  print(job.p,ParamsNames,i<0);print(job.t,TrialNames,i<0);print(job.result,MetricsNames,i<0);
  std::cout<<'\n';
 }
}
