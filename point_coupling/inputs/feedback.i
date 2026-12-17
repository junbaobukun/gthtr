# r = integral(alpha(T) dT). Coefficients entered in pcm/K.
[Functions]
  [fuel_feedback]
    type = IntegratedTemperatureFeedback
    temperature = tf
    reference = tf0
    knots = '400 750 1100'
    alpha_pcm = '-3.88 -2.82 -2.06'
  []
  [graphite_feedback]
    type = IntegratedTemperatureFeedback
    temperature = tg
    reference = tg0
    knots = '400 750 1100'
    alpha_pcm = '-1.30 -1.00 -0.48'
  []
  [applied]
    type = ParsedFunction
    expression = 'if(t>onset+1e-12,pcm*1e-5,0)'
    symbol_names = 'pcm onset'
    symbol_values = '${insert_pcm} ${onset_s}'
  []
  [combined]
    type = LinearCombinationFunction
    functions = 'applied fuel_feedback graphite_feedback'
    w = '1 ${feedback} ${feedback}'
  []
[]
[Controls]
  [update_reactivity]
    type = RealFunctionControl
    function = combined
    parameter = 'ScalarKernels/power_rhs/rho_pod'
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
[]
[Postprocessors]
  # Report the full solid mean separately; use only the two distinct material means
  # in the feedback to avoid counting any temperature effect twice.
  [ts]
    type = Receiver
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tf]
    type = Receiver
    default = 1050
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tg]
    type = Receiver
    default = 800
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tf0]
    type = Receiver
    default = 1050
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [tg0]
    type = Receiver
    default = 800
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
    function = combined
    scale_factor = 1e5
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
