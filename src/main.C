//* This file is part of the MOOSE framework
//* https://mooseframework.inl.gov
//*
//* All rights reserved, see COPYRIGHT for full restrictions
//* https://github.com/idaholab/moose/blob/master/COPYRIGHT
//*
//* Licensed under LGPL 2.1, please see LICENSE for details
//* https://www.gnu.org/licenses/lgpl-2.1.html

#include "GTHTRTestApp.h"
#include "MooseMain.h"
#include "SharedData.h" // 包含全局数组

double zer[50000] = {0};
int zei[50000] = {0};
extern "C" void relap5( int(*a)[50000], double(*b)[50000]);

// Begin the main program.
int
main(int argc, char * argv[])
{
  zer[0] = 0;
  zer[1] = 0;
  zei[3] = 1;
  zei[4] = 0;
  relap5(&zei,&zer);
  return Moose::main<GTHTRTestApp>(argc, argv);
}
