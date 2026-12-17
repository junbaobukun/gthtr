power0 = 1
stop_s = 0.0080000000000000002
age = 0.00064899999999999995
beta = 0.0077600000000000004
beta1 = 0.00029488000000000002
lambda1 = 0.012699999999999999
beta2 = 0.00165288
lambda2 = 0.031699999999999999
beta3 = 0.0014588799999999999
lambda3 = 0.115
beta4 = 0.0031583200000000001
lambda4 = 0.311
beta5 = 0.00099328000000000003
lambda5 = 1.3999999999999999
beta6 = 0.00020176000000000048
lambda6 = 3.8700000000000001
# Scalar equations from the local bird application. Parameters supplied by run.py.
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
  end_time = ${stop_s}
  dtmax = 0.0001
  timestep_tolerance = 5e-9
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
    type = PointStreamCSV
    file_base = micro
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []
[]
!include reactivity.i
