#include "GTHTRTestApp.h"
#include "MooseMain.h"
#include "SharedData.h"
#include "Function.h"
#include <mpi.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <cstring>

double zer[50000] = {};
int zei[50000] = {};
extern "C" void birdApp__registerApps();
extern "C" void point_relap(int (*)[50000], double (*)[50000]);

// The tabulated entries are differential coefficients in pcm/K.
// The integral of a linear segment equals the trapezoid area exactly.
class IntegratedTemperatureFeedback : public Function
{
public:
  static InputParameters validParams()
  {
    auto p = Function::validParams();
    p.addRequiredParam<PostprocessorName>("temperature", "Current volume mean in K");
    p.addRequiredParam<PostprocessorName>("reference", "Initial volume mean in K");
    p.addRequiredParam<std::vector<Real>>("knots", "Increasing temperatures in K");
    p.addRequiredParam<std::vector<Real>>("alpha_pcm", "Differential reactivity in pcm/K");
    return p;
  }
  IntegratedTemperatureFeedback(const InputParameters & p)
    : Function(p), _current(getPostprocessorValue("temperature")),
      _reference(getPostprocessorValue("reference")),
      _x(getParam<std::vector<Real>>("knots")), _y(getParam<std::vector<Real>>("alpha_pcm"))
  {
    if (_x.size() < 2 || _x.size() != _y.size())
      paramError("knots","Need matching tables of length >= 2");
    for (std::size_t k = 0; k < _x.size(); ++k)
      if (!std::isfinite(_x[k]) || !std::isfinite(_y[k]) || (k && _x[k]<=_x[k-1]))
        paramError("knots","Invalid coefficient table");
  }
  using Function::value;
  Real value(Real, const Point &) const override
  {
    const Real a=std::min(_current,_reference), b=std::max(_current,_reference);
    if (!std::isfinite(_current) || !std::isfinite(_reference) || a<_x.front() || b>_x.back())
      mooseError(name(),": mean temperature outside tabulated range: ",_current," / ",_reference);
    Real s=0;
    for (std::size_t j=1; j<_x.size(); ++j)
    {
      const Real u=std::max(a,_x[j-1]), v=std::min(b,_x[j]);
      if (v<=u) continue;
      const Real slope=(_y[j]-_y[j-1])/(_x[j]-_x[j-1]);
      s+=(v-u)*(_y[j-1]+slope*((u+v)*0.5-_x[j-1]));
    }
    return (_current>=_reference ? 1 : -1)*1.e-5*s;
  }
private:
  const PostprocessorValue & _current;
  const PostprocessorValue & _reference;
  const std::vector<Real> _x, _y;
};
registerMooseObject("birdApp", IntegratedTemperatureFeedback);

// Only the root process owns the non-reentrant Fortran state.
extern "C" void relap5(int (*i)[50000], double (*r)[50000])
{
  static unsigned long step=0;
  static std::ofstream log("relap_exchange.csv");
  if (!log) mooseError("Cannot open RELAP audit file");
  if (!step)
    log<<"step,accepted_s,scheduled_s,next_dt_s,accepted_steps,min_dt_s,max_dt_s,wall_min_K,wall_max_K,gas_min_K,gas_max_K,h_min,h_max\n";
  point_relap(i,r);
  if ((*i)[1]!=26 || std::abs((*r)[2]-0.001)>1.e-13 ||
      !std::isfinite((*r)[13]) || std::abs((*r)[13]-step*0.001)>1.e-10 ||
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
