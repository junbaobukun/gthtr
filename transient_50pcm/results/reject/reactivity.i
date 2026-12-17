# Receiver values are updated by the parent before each set of ten substeps.
[Functions]
  [applied]
    type = ParsedFunction
    expression = 'if(gate>=0,pcm*1e-5,0)'
    symbol_names = 'gate pcm'
    symbol_values = 'activation 50.0'
  []
  [fuel_feedback]
    type = ParsedFunction
    expression = 'cf*1e-5*(a-b)'
    symbol_names = 'cf a b'
    symbol_values = '-4.21 tf tf0'
  []
  [graphite_feedback]
    type = ParsedFunction
    expression = 'cg*1e-5*(a-b)'
    symbol_names = 'cg a b'
    symbol_values = '-7.6 tg tg0'
  []
  [total]
    type = LinearCombinationFunction
    functions = 'applied fuel_feedback graphite_feedback'
    w = '1 1 1'
  []
[]
[Controls]
  [update_reactivity]
    type = RealFunctionControl
    function = total
    parameter = 'ScalarKernels/power_rhs/rho_pod'
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
[]
[Postprocessors]
  [activation]
    type = Receiver
    default = -1
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [ts]
    type = Receiver
    default = 1026.4173548305237
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tf]
    type = Receiver
    default = 1098.6800105283348
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tg]
    type = Receiver
    default = 999.0118234712346
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tf0]
    type = Receiver
    default = 1098.6800105283348
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tg0]
    type = Receiver
    default = 999.0118234712346
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [p_point]
    type = ScalarVariable
    variable = power
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [point_clock]
    type = TimePostprocessor
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [microsteps]
    type = NumTimeSteps
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [rf_pcm]
    type = FunctionValuePostprocessor
    function = fuel_feedback
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [rg_pcm]
    type = FunctionValuePostprocessor
    function = graphite_feedback
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [re_pcm]
    type = FunctionValuePostprocessor
    function = applied
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [rt_pcm]
    type = FunctionValuePostprocessor
    function = total
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
