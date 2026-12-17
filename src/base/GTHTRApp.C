#include "GTHTRApp.h"
#include "Moose.h"
#include "AppFactory.h"
#include "ModulesApp.h"
#include "MooseSyntax.h"

InputParameters
GTHTRApp::validParams()
{
  InputParameters params = MooseApp::validParams();
  params.set<bool>("use_legacy_material_output") = false;
  params.set<bool>("use_legacy_initial_residual_evaluation_behavior") = false;
  return params;
}

GTHTRApp::GTHTRApp(const InputParameters & parameters) : MooseApp(parameters)
{
  GTHTRApp::registerAll(_factory, _action_factory, _syntax);
}

GTHTRApp::~GTHTRApp() {}

void
GTHTRApp::registerAll(Factory & f, ActionFactory & af, Syntax & syntax)
{
  ModulesApp::registerAllObjects<GTHTRApp>(f, af, syntax);
  Registry::registerObjectsTo(f, {"GTHTRApp"});
  Registry::registerActionsTo(af, {"GTHTRApp"});

  /* register custom execute flags, action syntax, etc. here */
}

void
GTHTRApp::registerApps()
{
  registerApp(GTHTRApp);
}

/***************************************************************************************************
 *********************** Dynamic Library Entry Points - DO NOT MODIFY ******************************
 **************************************************************************************************/
extern "C" void
GTHTRApp__registerAll(Factory & f, ActionFactory & af, Syntax & s)
{
  GTHTRApp::registerAll(f, af, s);
}
extern "C" void
GTHTRApp__registerApps()
{
  GTHTRApp::registerApps();
}
