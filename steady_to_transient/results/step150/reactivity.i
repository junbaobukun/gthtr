# No temperature law is evaluated. Temperature receivers remain for diagnostics.
[Functions]
  [applied]
    type = ParsedFunction
    expression = 'if(t>onset+1e-12,pcm*1e-5,0)'
    symbol_names = 'pcm onset'
    symbol_values = '150.0 0.005'
  []
  [disabled]
    type = ConstantFunction
    value = 0
  []
[]
[Controls]
  [update_reactivity]
    type = RealFunctionControl
    function = applied
    parameter = 'ScalarKernels/power_rhs/rho_pod'
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
[]
[Postprocessors]
  # Report the full solid mean separately; use only the two distinct material means
  # for diagnostics only. No table lookup or feedback is active.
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
    function = disabled
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [rg_pcm]
    type = FunctionValuePostprocessor
    function = disabled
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
    function = applied
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
