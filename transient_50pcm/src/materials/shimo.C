//* This file is part of the MOOSE framework
//* https://www.mooseframework.org
//*
//* All rights reserved, see COPYRIGHT for full restrictions
//* https://github.com/idaholab/moose/blob/master/COPYRIGHT
//*
//* Licensed under LGPL 2.1, please see LICENSE for details
//* https://www.gnu.org/licenses/lgpl-2.1.html

#include "shimo.h"
#include "Function.h"

registerMooseObject("GTHTRApp", shimo);

InputParameters
shimo::validParams()
{
  InputParameters params = Material::validParams();
  params.addParam<Real>(
      "density",
       3200,
      "The density ($\\mu$) of the fuel in kg/m^3, the default is for water at 30 degrees C.");
  // Parameter for radius of the spheres used to interpolate permeability.
     params.addRequiredCoupledVar("T", "温度");
  


  return params;
}

shimo::shimo(const InputParameters & parameters)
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
shimo::computeQpProperties()
{ Real T=  _T[_qp];
  Real T1 = _T[_qp]/1000;
_density[_qp] =  _input_density;
_thermal_conductivity[_qp] =115*(1-1.084*T1+0.743*T1*T1-0.213*T1*T1*T1) ;
_specific_heat[_qp]=760.0;
}
  // We'll calculate permeability using a simple linear interpolation of the two points above:
  //          y0 * (x1 - x) + y1 * (x - x0)
  //  y(x) = -------------------------------
  //                     x1 - x0
 
