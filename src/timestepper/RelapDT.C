#include "RelapDT.h"
#include "MooseError.h"


registerMooseObject("GTHTRApp", RelapDT);

InputParameters
RelapDT::validParams()
{
  InputParameters params = TimeStepper::validParams();

  params.addParam<Real>(
      "min_dt",
      0.0,
      "Minimum allowable timestep");

  params.addClassDescription(
      "TimeStepper that takes timestep size directly from RELAP via zer[]");

  return params;
}

RelapDT::RelapDT(const InputParameters & parameters)
  : TimeStepper(parameters),
    _global_array(zer), 
    _min_dt(getParam<Real>("min_dt"))
{
}

Real
RelapDT::computeInitialDT()
{
  return computeDT();
}

Real
RelapDT::computeDT()
{
  // 1. 从 RELAP 读取 dt
  Real local_dt = _global_array[1];

  // 3. 最小 dt 保护
  if (local_dt < _min_dt)
    local_dt = _min_dt;

  return local_dt;
}
