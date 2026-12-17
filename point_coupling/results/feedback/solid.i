[Mesh]
   file = 'gthtr300.e' 
[]

[ICs]
  [fuel_initial_condition]
    type = FunctionIC
    variable = T
    function = '1050' # Initial temperature throughout the domain
    block = '1 '  # Apply to all blocks
  []
  [shimo_initial_condition]
    type = FunctionIC
    variable = T
    function = '800' # Initial temperature throughout the domain
    block = '2 '  # Apply to all blocks
  []
[]

[Variables]
  [T]
   order = FIRST
   family = LAGRANGE  # 若变量特定支持自定义家族
  []
[]

[Functions]
  [./axial_heat_source]
      type = PiecewiseConstant
      axis = z
      direction = left
      xy_data = '0         16997195
                 0.109091  19121844
                 0.218182  21246494
                 0.327273  23052445
                 0.436364  23796073
                 0.545455  25283327
                 0.654546  23796073
                 0.763637  23052445
                 0.872728  21246494
                 0.981819  19121844
                 1.09091   16997195'
    [../]
[]

[AuxVariables]
  [./layered_side_average]
    order = CONSTANT
    family = MONOMIAL
  [../]
[]
 
[Kernels]
  [heat_conduction_1]
    type = ADHeatConduction
    variable = T
  []
  [heat_source]
    type = HeatSource
    variable = T
    value = 2.62251524e7
    postprocessor = relative_power
    #function = axial_heat_source
    block = '1'
  []
  [time_derivative]
   type = ADHeatConductionTimeDerivative
   variable = T
  []
[]

[BCs]
  [./coolant_boundary]
    type = ArrayFluxBC
    variable = T # 温度变量
    boundary = '1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36
                37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69
                70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94 95 96 97 98 99 100 101 
                102 103 104 105 106 107 108 109 110 111 112 113 114' # 冷却剂通道外壁的边界名
    direction = z
    num_layers = 40
    group_start_ids = '1 4 10 16 22 25 28 34 40 43 46 52 55 58 64 70 76 79 82 88 94 97 100 106 109 112'    
    group_end_ids   = '3 9 15 21 24 27 33 39 42 45 51 54 57 63 69 75 78 81 87 93 96 99 105 108 111 114' 
  [../]
[]


[Materials]
  [fuel_material]
    type = fuel 
    block ='1'          # 应用于块 ID 为 1 的区域，即燃料区域
    T= T
  []
  [shimo_material]
    type = shimo
    block ='2'          # 应用于块 ID 为2 的区域，即石墨区域
    T= T
  []
[] 

[UserObjects]
  [./uo1]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '1'
  [../]
  [./uo2]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '4'
  [../]
  [./uo3]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '10'
  [../]
  [./uo4]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '16'
  [../]
  [./uo5]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '22'
  [../]
  [./uo6]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '25'
  [../]
  [./uo7]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '28'
  [../]
  [./uo8]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '34'
  [../]
  [./uo9]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '40'
  [../]
  [./uo10]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '43'
  [../]
    [./uo11]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '46'
  [../]
    [./uo12]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '52'
  [../]
    [./uo13]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '55'
  [../]
    [./uo14]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '58'
  [../]
    [./uo15]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '64'
  [../]
    [./uo16]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '70'
  [../]
    [./uo17]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '76'
  [../]
    [./uo18]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '79'
  [../]
    [./uo19]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '82'
  [../]
    [./uo20]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '88'
  [../]
    [./uo21]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '94'
  [../]
    [./uo22]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '97'
  [../]
    [./uo23]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '100'
  [../]
    [./uo24]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '106'
  [../]
    [./uo25]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '109'
  [../]
    [./uo26]
    type = LayeredSideAverage
    direction = z
    num_layers = 40
    variable = T
    execute_on = 'TIMESTEP_END'
    boundary = '112'
  [../]
[]

[VectorPostprocessors]
  [avg]
    type = JunUserObjectVectorPostprocessor
    userobject1 = 'uo1'
    userobject2 = 'uo2'
    userobject3 = 'uo3'
    userobject4 = 'uo4'
    userobject5 = 'uo5'
    userobject6 = 'uo6'
    userobject7 = 'uo7'
    userobject8 = 'uo8'
    userobject9 = 'uo9'
    userobject10 = 'uo10'
    userobject11 = 'uo11'
    userobject12 = 'uo12'
    userobject13 = 'uo13'
    userobject14 = 'uo14'
    userobject15 = 'uo15'
    userobject16 = 'uo16'
    userobject17 = 'uo17'
    userobject18 = 'uo18'
    userobject19 = 'uo19'
    userobject20 = 'uo20'
    userobject21 = 'uo21'
    userobject22 = 'uo22'
    userobject23 = 'uo23'
    userobject24 = 'uo24'
    userobject25 = 'uo25'
    userobject26 = 'uo26'
    execute_on = 'TIMESTEP_END'
  []
[]



[Problem]
  type = FEProblem
[]


[Executioner]
  type = Transient
  solve_type = NEWTON              # 更稳定的求解方式
  line_search = 'bt'               # 使用回溯线搜索 backtracking（推荐）
  automatic_scaling = true

  nl_rel_tol = 1e-3                # 非线性相对容差（适当放宽）
  nl_abs_tol = 1e-5               # 非线性绝对容差
  l_tol = 1e-5                     # 线性容差
 
  petsc_options_iname = '-pc_type'
  petsc_options_value = 'hypre'

  start_time = 0                   # -1 是不常见的设置，建议从 0 开始
  end_time = 0.006
  dt = 0.001
  dtmax = 0.001
  abort_on_solve_fail = true
#  [TimeStepper]
#   type = RelapDT
#   min_dt = 2e-7   # 可选：防止 RELAP 给出极小 dt
#  []

  #steady_state_tolerance = 1e-6
  #steady_state_detection = true
[]

[Outputs]
  [macro]
    type = CSV
    file_base = solid
    precision = 17
    execute_on = 'INITIAL TIMESTEP_END'
  []
  [exodus]
    type = Exodus
    file_base = 'transient_output'
    # 控制输出频率
    time_step_interval = 3       # 每 100 个时间步输出一次
    #simulation_time_interval = 2.0 # 每隔 1.0 模拟时间单位输出一次
    start_time = 0.0               # 从 t = 0 开始输出（或可设置为非零，若忽略初期变化）
    end_time = 600               # 到 t = 200 停止输出
    execute_on = 'TIMESTEP_END'
    # 控制输出变量（只输出关键变量以精简）
  []
[]


!include coupling.i
