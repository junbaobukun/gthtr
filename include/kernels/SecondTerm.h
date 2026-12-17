#include "ADKernelValue.h"
#include "MooseObject.h"  // 添加函数接口

class SecondTerm : public ADKernelValue
{
public:
  static InputParameters validParams();
  SecondTerm(const InputParameters & parameters);

protected:
  virtual ADReal precomputeQpResidual() override;
  Real _value;
  const Function & _function;  // 添加对函数的引用
};
