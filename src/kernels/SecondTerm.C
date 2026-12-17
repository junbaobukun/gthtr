#include"SecondTerm.h"
#include "Function.h"
#include "InputParameters.h"

registerMooseObject("GTHTRApp", SecondTerm);
//注册类名，括号里前面为项目名称+App，后面为类名，通过这个将类注入程序使用
InputParameters
SecondTerm::validParams()
{
  InputParameters params = ADKernelValue::validParams(); //初始化静态成员函数
  params.addClassDescription("The diffusion term of the equation"); //加入对象描述
  params.addParam<Real>("value",1.0,"The source term of the equation");
  params.addRequiredParam<FunctionName>("function", "A function that defines the source term");  // 添加对函数的引用//定义输入卡中的参数value，默认数值为1.0，类型为实数类型
  return params;
}

SecondTerm::SecondTerm(const InputParameters & parameters)
  : ADKernelValue(parameters),
    _function(getFunction("function")), //构造函数
    _value(getParam<Real>("value")) //将输入卡中的value值用来初始化_value
  //此处与扩散项的构造函数不同
    // Set the coefficients for the diffusion kernel
{
}

ADReal
SecondTerm::precomputeQpResidual()
{
  return -_value*_function.value(_t, _q_point[_qp]); //实际上就是_value * _test[_i][_qp]
}

