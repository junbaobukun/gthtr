//* This file is part of the MOOSE framework
//* https://www.mooseframework.org
//*
//* All rights reserved, see COPYRIGHT for full restrictions
//* https://github.com/idaholab/moose/blob/master/COPYRIGHT
//*
//* Licensed under LGPL 2.1, please see LICENSE for details
//* https://www.gnu.org/licenses/lgpl-2.1.html

#include "fuel.h"
#include "Function.h"

registerMooseObject("GTHTRApp", fuel);

InputParameters
fuel::validParams()
{
  InputParameters params = Material::validParams();

  // Parameter for radius of the spheres used to interpolate permeability.
  params.addParam<Real>(
      "density",
       3200,
      "The density ($\\mu$) of the fuel in kg/m^3, the default is for water at 30 degrees C.");
   params.addRequiredCoupledVar("T", "温度");


  return params;
}

fuel::fuel(const InputParameters & parameters)
  : Material(parameters),

   _input_density(getParam<Real>("density")),
    // Get the parameters from the input file
    _T(coupledValue("T")),
    // Declare two material properties by getting a reference from the MOOSE Material system
    _density(declareADProperty<Real>("density")),
    _thermal_conductivity(declareADProperty<Real>("thermal_conductivity")),
    _specific_heat(declareADProperty<Real>("specific_heat"))

{
}

void
fuel::computeQpProperties()
{
  // From the paper: Table 1
 Real T=  _T[_qp];
 // Real T1 = _T[qp]/1000;
  _density[_qp] = _input_density;
  _thermal_conductivity[_qp] =1/(1.804457*1e-5*T+0.01171);
  _specific_heat[_qp] = (925.65+0.3772*T-7.9259*1e-5*T*T-3.1946*1e-7*T*T*T)*1.0;
  if (!(_specific_heat[_qp].value()>0.0))
    mooseError("Nonpositive unscaled fuel heat capacity at T = ",T);

}
  // We'll calculate permeability using a simple linear interpolation of the two points above:
  //          y0 * (x1 - x) + y1 * (x - x0)
  //  y(x) = -------------------------------
  //                     x1 - x0
 
