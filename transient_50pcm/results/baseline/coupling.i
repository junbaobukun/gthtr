# Included by solid.i. Use the global integral of T divided by the volume.
[Postprocessors]
  [fuel_mean]
    type = ElementAverageValue
    variable = T
    block = '1'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [graphite_mean]
    type = ElementAverageValue
    variable = T
    block = '2'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [solid_mean]
    type = ElementAverageValue
    variable = T
    block = '1 2'
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [fuel_initial]
    type = ElementAverageValue
    variable = T
    block = '1'
    execute_on = 'INITIAL'
  []
  [graphite_initial]
    type = ElementAverageValue
    variable = T
    block = '2'
    execute_on = 'INITIAL'
  []
  [relative_power]
    type = Receiver
    default = 1
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [point_steps]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [point_time]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [fuel_pcm]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [graphite_pcm]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [external_pcm]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [total_pcm]
    type = Receiver
    default = 0
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [power_used]
    type = ParsedPostprocessor
    pp_names = 'relative_power'
    expression = 'relative_power'
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
  [q_used]
    type = ParsedPostprocessor
    pp_names = 'power_used'
    expression = '2.62251524e7*power_used'
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
[]

[MultiApps]
  [kinetics]
    type = TransientMultiApp
    app_type = birdApp
    input_files = 'kinetics.i'
    execute_on = TIMESTEP_END
    sub_cycling = true
    max_procs_per_app = 1
    detect_steady_state = false
    output_sub_cycles = true
    max_failures = 0
  []
[]

[Transfers]
  [send_activation]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = trigger_time
    to_postprocessor = activation
  []
  [send_all_solid]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = solid_mean
    to_postprocessor = ts
  []
  [send_tf]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = fuel_mean
    to_postprocessor = tf
  []
  [send_tg]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = graphite_mean
    to_postprocessor = tg
  []
  [send_tf0]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = fuel_initial
    to_postprocessor = tf0
  []
  [send_tg0]
    type = MultiAppPostprocessorTransfer
    to_multi_app = kinetics
    from_postprocessor = graphite_initial
    to_postprocessor = tg0
  []
  [get_relative_power]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = p_point
    to_postprocessor = relative_power
    reduction_type = average
  []
  [get_point_steps]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = microsteps
    to_postprocessor = point_steps
    reduction_type = average
  []
  [get_point_time]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = point_clock
    to_postprocessor = point_time
    reduction_type = average
  []
  [get_fuel_pcm]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = rf_pcm
    to_postprocessor = fuel_pcm
    reduction_type = average
  []
  [get_graphite_pcm]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = rg_pcm
    to_postprocessor = graphite_pcm
    reduction_type = average
  []
  [get_external_pcm]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = re_pcm
    to_postprocessor = external_pcm
    reduction_type = average
  []
  [get_total_pcm]
    type = MultiAppPostprocessorTransfer
    from_multi_app = kinetics
    from_postprocessor = rt_pcm
    to_postprocessor = total_pcm
    reduction_type = average
  []
[]

[Postprocessors]
  [solid_change]
    type = RelativeSolutionDifferenceNorm
    use_aux = false
    execute_on = TIMESTEP_END
  []
  [trigger_time]
    type = JointSteadyTrigger
    fuel = fuel_mean
    graphite = graphite_mean
    power = relative_power
    difference = solid_change
    earliest = 0.003
    window = 0.003
    norm_rate_tol = 1e-6
    temperature_tol = 0.01
    hydraulic_tol = 0.001
    power_tol = 1e-5
    stop_if_unsteady = false
    execute_on = 'INITIAL TIMESTEP_BEGIN'
  []
  [transition_time]
    type = TimePostprocessor
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
[UserObjects]
  [validate_seed]
    type = Terminator
    expression = 'abs(fuel_mean-1098.6800105283348)>1e-6 | abs(graphite_mean-999.0118234712346)>1e-6'
    execute_on = INITIAL
    error_level = ERROR
    message = 'Solid restart field mismatch'
  []
[]
