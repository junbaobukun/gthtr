#include "GTHTRTestApp.h"
#include "MooseMain.h"
#include "SharedData.h"
#include "JointSteadyTrigger.h"
#include "CSV.h"
#include "FormattedTable.h"
#include "Function.h"
#include <mpi.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <cstring>

// These outputs have fixed scalar/postprocessor columns and a fresh directory.
// CSV normally retains the whole history in four in-memory tables. Preserve its
// output schedule and header, then release each row after the write completes.
class CoupledStreamCSV : public CSV
{
public:
  static InputParameters validParams() { return CSV::validParams(); }
  CoupledStreamCSV(const InputParameters & p) : CSV(p) {}
protected:
  using CSV::output;
  void output() override
  {
    CSV::output();
    _all_data_table.append(true);
    _all_data_table.clear();
    _postprocessor_table.clear();
    _reporter_table.clear();
    _scalar_table.clear();
  }
};
class PointStreamCSV : public CoupledStreamCSV
{
public:
  PointStreamCSV(const InputParameters & p) : CoupledStreamCSV(p) {}
};
registerMooseObject("GTHTRApp", CoupledStreamCSV);
registerMooseObject("birdApp", PointStreamCSV);

double zer[50000] = {};
int zei[50000] = {};
extern "C" void birdApp__registerApps();
extern "C" void point_relap(int (*)[50000], double (*)[50000]);

// Only the root process owns the non-reentrant Fortran state.
extern "C" void relap5(int (*i)[50000], double (*r)[50000])
{
  static unsigned long step=0;
  static std::ofstream log("relap_exchange.csv");
  if (!log) mooseError("Cannot open RELAP audit file");
  if (!step)
    log<<"step,accepted_s,scheduled_s,next_dt_s,accepted_steps,min_dt_s,max_dt_s,wall_min_K,wall_max_K,gas_min_K,gas_max_K,h_min,h_max,Tin_K,Tout_K,Pin_Pa,Pout_Pa,flow_in_kg_s,flow_out_kg_s\n";
  point_relap(i,r);
  if ((*i)[1]!=26 || std::abs((*r)[2]-0.001)>1.e-13 ||
      !std::isfinite((*r)[13]) || std::abs((*r)[13]-step*0.001)>5.e-8 ||
      (step && ((*r)[14]<1 || (*r)[15]<=0 || (*r)[16]>0.0010000001)))
    mooseError("RELAP interface or accepted time mismatch at exchange ",step,
               ", accepted=",(*r)[13],", scheduled=",(*r)[0]);
  log<<std::setprecision(17)<<step<<','<<(*r)[13]<<','<<(*r)[0]<<','<<(*r)[1]
     <<','<<(*r)[14]<<','<<(*r)[15]<<','<<(*r)[16];
  for (unsigned c=0; c<3; ++c)
  {
    double low=1.e100,high=-1.e100;
    for(unsigned j=0;j<26*40;++j)
    {
      const double x=(*r)[98+8*j+c];
      if (!std::isfinite(x) || (c==0 && step && x<=0) || (c==1 && x<=0) || (c==2 && x<0))
        mooseError("Invalid exchange value at ",step," / ",j," / ",c,": ",x);
      low=std::min(low,x); high=std::max(high,x);
    }
    log<<','<<low<<','<<high;
  }
// The historical snapshot must match the restart before any transient.
  static unsigned long guard_steps=0;
  static double reference[6]={};
  if (!step)
  {
    std::ifstream config("restart_guard.dat");
    if (!(config>>guard_steps) || guard_steps==0)
      mooseError("Missing or invalid restart_guard.dat");
    for (double & x : reference)
      if (!(config>>x) || !(x>0) || !std::isfinite(x))
        mooseError("Missing or invalid reference state");
  }
  for (unsigned k=0; k<6; ++k)
  {
    const double v=(*r)[20000+k];
    if (!std::isfinite(v) || v==-1. || (k<4 && v<=0))
      mooseError("Invalid restored RELAP monitor ",k);
    if (!step)
    {
      const double resolution=k<2 ? .00051 : (k<4 ? 5.01 : .00501);
      if (std::abs(v-reference[k])>resolution)
        mooseError("RELAP restore mismatch at monitor ",k,": ",v," versus ",reference[k]);
    }
    // The joint trigger checks moving ranges and decides whether to wait or stop.
    log<<','<<v;
  }

  log<<std::endl;
  ++step;
}

int main(int argc, char ** argv)
{
  MooseInit init(argc,argv);
  GTHTRTestApp::registerApps();
  birdApp__registerApps();
  bool solve=false, check=false;
  for(int j=1;j<argc;++j)
  {
    solve |= std::strcmp(argv[j],"-i")==0;
    check |= std::strcmp(argv[j],"--check-input")==0;
  }
  if (solve && !check)
  {
    int rank=0;
    MPI_Comm_rank(MPI_COMM_WORLD,&rank);
    if(rank==0)
    {
      zei[3]=1;
      relap5(&zei,&zer);
    }
    MPI_Bcast(zei,50000,MPI_INT,0,MPI_COMM_WORLD);
    MPI_Bcast(zer,50000,MPI_DOUBLE,0,MPI_COMM_WORLD);
  }
  auto app=Moose::createMooseApp("GTHTRTestApp",argc,argv);
  app->run();
  return app->exitCode();
}
