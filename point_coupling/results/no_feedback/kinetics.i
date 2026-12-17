insert_pcm = 150
onset_s = 0.001
feedback = 0
# =========================
# Parameters
# =========================

power0 = 1
age = 2e-5
lambda1 = 0.0127
lambda2 = 0.0317
lambda3 = 0.115
lambda4 = 0.311
lambda5 = 1.4
lambda6 = 3.87
beta=7e-3
beta1 = 2.66e-4
beta2 = 1.491e-3
beta3 = 1.316e-3
beta4 = 2.849e-3
beta5 = 8.96e-4
beta6 = 1.82e-4
#ref_temperature_fuel = 942.392
#ref_temperature_shimo = 931.2028

# =========================
# Mesh
# =========================
[Mesh]
  type = GeneratedMesh
  dim = 1
  nx = 1
[]
[GlobalParams]
  age = ${age}
[]

# =========================
# Variables
# =========================
[Variables]
  [power]
    family = SCALAR
    order = FIRST
    initial_condition = ${power0}
  []
  [C1]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta1/(lambda1*age)*power0}
  []

  [C2]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta2/(lambda2*age)*power0}
  []

  [C3]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta3/(lambda3*age)*power0}
  []

  [C4]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta4/(lambda4*age)*power0}
  []

  [C5]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta5/(lambda5*age)*power0}
  []

  [C6]
    family = SCALAR
    order = FIRST
    initial_condition = ${fparse beta6/(lambda6*age)*power0}
  []
[]
# =========================
# Scalar Kernels
# =========================
[ScalarKernels]
  # -------- power --------
  [power_dt]
    type = ADScalarTimeDerivative
    variable = power
  []
  [power_rhs]
    type = Power
    variable = power
    beta = ${beta}
    kef_fuel = 0
    kef_shimo = 0
    ref_temperature_fuel = 0
    ref_temperature_shimo = 0
    temperature_shimo = 0
    temperature_fuel  = 0
    rho_pod = 0
    lambda = '${lambda1} ${lambda2} ${lambda3} ${lambda4} ${lambda5} ${lambda6}'
    C1 = C1
    C2 = C2
    C3 = C3
    C4 = C4
    C5 = C5
    C6 = C6
  []
  # -------- C1 --------
  [C1_dt]
    type = ADScalarTimeDerivative
    variable = C1
  []
  [C1_rhs]
    type = Comp_C
    variable = C1
    power = power
    beta = ${beta1}
    lambda = ${lambda1}
  []
  # -------- C2 --------
  [C2_dt]
    type = ADScalarTimeDerivative
    variable = C2
  []
  [C2_rhs]
    type = Comp_C
    variable = C2
    power = power
    beta = ${beta2}
    lambda = ${lambda2}
  []
  # -------- C3 --------
  [C3_dt]
    type = ADScalarTimeDerivative
    variable = C3
  []
  [C3_rhs]
    type = Comp_C
    variable = C3
    power = power
    beta = ${beta3}
    lambda = ${lambda3}
  []
  # -------- C4 --------
  [C4_dt]
    type = ADScalarTimeDerivative
    variable = C4
  []
  [C4_rhs]
    type = Comp_C
    variable = C4
    power = power
    beta = ${beta4}
    lambda = ${lambda4}
  []
  # -------- C5 --------
  [C5_dt]
    type = ADScalarTimeDerivative
    variable = C5
  []
  [C5_rhs]
    type = Comp_C
    variable = C5
    power = power
    beta = ${beta5}
    lambda = ${lambda5}
  []
  # -------- C6 --------
  [C6_dt]
    type = ADScalarTimeDerivative
    variable = C6
  []

  [C6_rhs]
    type = Comp_C
    variable = C6
    power = power
    beta = ${beta6}
    lambda = ${lambda6}
  []
[]
# =========================
# Postprocessors
# =========================

# =========================
# Preconditioning
# =========================
[Preconditioning]
  [pc]
    type = SMP
    full = true
    solve_type = PJFNK
  []
[]

# =========================
# Executioner
# =========================
[Executioner]
  type = Transient
  solve_type =PJFNK
  dt = 0.0001
  end_time = 0.006
  dtmax = 0.0001
  abort_on_solve_fail = true
  scheme =BDF2
  automatic_scaling = true
  # Accept roundoff in the scaled residual at zero-reactivity equilibrium.
  nl_abs_tol = 1e-12
  petsc_options_iname = '-pc_type'
  petsc_options_value = 'lu'
[]

# =========================
# Outputs
# =========================
[Outputs]
  console = false
  [micro]
    type = CSV
    file_base = micro
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
!include feedback.i
