#pragma once
#include "GeneralPostprocessor.h"
#include "SharedData.h"
#include <array>
#include <cmath>
#include <deque>
#include <algorithm>

// Sample only the preceding, accepted coupled state. On a hit, hold the
// physical trigger time forever; the event reaches the child on its next window.
class JointSteadyTrigger : public GeneralPostprocessor
{
  using Sample = std::pair<double,double>;
  struct Range {
    std::deque<Sample> lo,hi;
    void push(double t, double x, double left) {
      while (!lo.empty() && lo.front().first < left) lo.pop_front();
      while (!hi.empty() && hi.front().first < left) hi.pop_front();
      while (!lo.empty() && lo.back().second >= x) lo.pop_back();
      while (!hi.empty() && hi.back().second <= x) hi.pop_back();
      lo.emplace_back(t,x); hi.emplace_back(t,x);
    }
    double span() const {return hi.front().second-lo.front().second;}
    double peak() const {return hi.front().second;}
  };
public:
  static InputParameters validParams() {
    auto p=GeneralPostprocessor::validParams();
    for (const auto & name : {"fuel","graphite","power","difference"})
      p.addRequiredParam<PostprocessorName>(name,"Accepted-step monitor");
    p.addRequiredRangeCheckedParam<Real>("earliest","earliest>0","Earliest insertion time in local seconds");
    p.addRequiredRangeCheckedParam<Real>("window","window>0","Physical duration of the rolling check");
    p.addParam<Real>("norm_rate_tol",1e-6,"Relative solid solution change per second");
    p.addParam<Real>("temperature_tol",0.01,"Maximum 10 s range of temperatures in K");
    p.addParam<Real>("hydraulic_tol",0.001,"Maximum relative range of pressure and flow rate");
    p.addParam<Real>("power_tol",1e-5,"Maximum absolute departure of normalized power from unity");
    p.addParam<bool>("stop_if_unsteady",false,"Fail at earliest instead of waiting for the first stable window");
    return p;
  }
  JointSteadyTrigger(const InputParameters & p)
    : GeneralPostprocessor(p), _tf(getPostprocessorValue("fuel")), _tg(getPostprocessorValue("graphite")),
      _pow(getPostprocessorValue("power")), _diff(getPostprocessorValue("difference")),
      _start(getParam<Real>("earliest")), _window(getParam<Real>("window")),
      _normtol(getParam<Real>("norm_rate_tol")), _ttol(getParam<Real>("temperature_tol")),
      _htol(getParam<Real>("hydraulic_tol")), _ptol(getParam<Real>("power_tol")),
      _stop(getParam<bool>("stop_if_unsteady")) {}
  void initialize() override {}
  void execute() override {
    if (_t_step==0 || _event>=0) return;
    const double now=_t_old;
    if (std::abs(now-zer[13])>5e-8 || now<=_last)
      mooseError("Gate requires increasing synchronized prior states. MOOSE=",now,", RELAP=",zer[13]);
    const double dt=now-_last;
    const double rate=_last<0 ? 0.0 : std::abs(_diff)/dt;
    _last=now;
    const std::array<double,10> x{{_tf,_tg,zer[20000],zer[20001],zer[20002],zer[20003],
                                   zer[20004],zer[20005],std::abs(_pow-1.),rate}};
    // No extrapolation across gaps: retain one complete physical window.
    for (unsigned j=0;j<x.size();++j) {
      if (!std::isfinite(x[j])) mooseError("Non-finite steady-state monitor ",j);
      _ranges[j].push(now,x[j],now-_window-5e-8);
    }
    bool ok=now+5e-8>=_window && _ranges[8].peak()<=_ptol && _ranges[9].peak()<_normtol;
    for (unsigned j=0;j<8;++j)
      ok=ok && _ranges[j].span()<=(j<4 ? _ttol : _htol*std::abs(x[j]));
    if (now+5e-8>=_start) {
      if (ok) {
        _event=now;
        _console<<"JOINT_STEADY_GATE fired on accepted local time "<<now<<" s"<<std::endl;
      } else if (_stop)
        mooseError("Unstable coupled window at scheduled insertion; perturbation withheld");
    }
  }
  Real getValue() const override {return _event;}
private:
  const PostprocessorValue &_tf,&_tg,&_pow,&_diff;
  const double _start,_window,_normtol,_ttol,_htol,_ptol;
  const bool _stop;
  std::array<Range,10> _ranges;
  double _last=-1.,_event=-1.;
};
registerMooseObject("GTHTRApp",JointSteadyTrigger);
