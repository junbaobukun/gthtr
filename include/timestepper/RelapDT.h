#pragma once

#include "TimeStepper.h"
#include "SharedData.h"

class RelapDT : public TimeStepper
{
public:
  static InputParameters validParams();
  RelapDT(const InputParameters & parameters);

protected:
  virtual Real computeInitialDT() override;
  virtual Real computeDT() override;
  double * const _global_array;  // 直接指向zer数组

private:
  const Real _min_dt;
};
