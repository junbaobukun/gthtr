#include "ArrayFluxBC.h"
#include "MooseMesh.h"
#include "MooseEnum.h"
#include "MooseUtils.h"

registerMooseObject("GTHTRApp", ArrayFluxBC);

InputParameters 
ArrayFluxBC::validParams()
{
  InputParameters params = IntegratedBC::validParams();
  MooseEnum directions("x y z");
  params.addRequiredParam<unsigned int>("num_layers", "分层数量（≤500）");
  params.addRequiredParam<MooseEnum>("direction", directions, "The direction of the layers.");
   // 分组范围：每组一个 start/end
  params.addRequiredParam<std::vector<unsigned int>>(
      "group_start_ids", "每个分组的起始 boundary id（包含）");
  params.addRequiredParam<std::vector<unsigned int>>(
      "group_end_ids", "每个分组的结束 boundary id（包含）");
  params.addClassDescription("ArrayFluxBC：按边界范围分组，从外部数组 zer[] 中读取每组每层的换热参数并作为边界通量");
  return params;
}

ArrayFluxBC::ArrayFluxBC(const InputParameters & parameters)
  : IntegratedBC(parameters),
    _num_layers(getParam<unsigned int>("num_layers")),
    _global_array(zer), // 直接使用全局数组
    _direction_enum(parameters.get<MooseEnum>("direction")),
    _direction(_direction_enum),
    _group_start_ids(getParam<std::vector<unsigned int>>("group_start_ids")),
    _group_end_ids(getParam<std::vector<unsigned int>>("group_end_ids"))

{
  // 基本一致性检查
  if (_group_start_ids.size() != _group_end_ids.size())
    mooseError("ArrayFluxBC: 'group_start_ids' 和 'group_end_ids' 数量必须一致.");

  if (_num_layers == 0)
    mooseError("ArrayFluxBC: 'num_layers' 必须 > 0.");
  // 进一步检查：每组的 start <= end
  for (unsigned int g = 0; g < _group_start_ids.size(); ++g)
  {
    if (_group_start_ids[g] > _group_end_ids[g])
      mooseError("ArrayFluxBC: group_start_ids[", g, "] > group_end_ids[", g, "].");
  }
}

unsigned int
ArrayFluxBC::getCurrentGroup() const
{
  unsigned int bid = _current_boundary_id;

  for (unsigned int g = 0; g < _group_start_ids.size(); ++g)
  {
    if (bid >= _group_start_ids[g] && bid <= _group_end_ids[g])
      return g;
  }

  // 若未匹配任何组，返回 0（也可以考虑抛错或返回一个 sentinel）
  return 0;
}

unsigned int 
ArrayFluxBC::getCurrentLayer() const
{
  // 获取方向坐标最小值和最大值（来自网格）
  const Real min_coord = _mesh.getMinInDimension(_direction);
  const Real max_coord = _mesh.getMaxInDimension(_direction);
  const Real range = max_coord - min_coord;

  // 当前积分点在该方向的坐标
  const Real coord = _q_point[_qp](_direction);

  // 将坐标归一化到 [0, 1]
  const Real normalized = (coord - min_coord) / range;

  // 映射到分层索引（注意要截断）
  unsigned int layer = static_cast<unsigned int>(normalized * _num_layers);

  // 防止越界（如果 normalized 恰为 1，会导致 layer == _num_layers）
  if (layer >= _num_layers)
    layer = _num_layers - 1;

  return layer;
}

Real
ArrayFluxBC::getCurrentFluxValue() const
{
  unsigned int layer = getCurrentLayer();
  unsigned int group = getCurrentGroup();
  unsigned int p = _group_start_ids.size();  //固体接口数
  unsigned int offset = group*8*_num_layers;
  return _global_array[offset+8*layer+20+3*p+2];
}

Real ArrayFluxBC::getCurrentTempfValue() const
{
  unsigned int layer = getCurrentLayer();
  unsigned int group = getCurrentGroup();
  unsigned int p = _group_start_ids.size();  //固体接口数
  unsigned int offset = group*8*_num_layers;
  return _global_array[offset+8*layer+20+3*p+1];
}

Real 
ArrayFluxBC::computeQpResidual()
{
  // 1. 获取当前层
Real h, T_inf;
    h = getCurrentFluxValue();
    T_inf = getCurrentTempfValue();
//  }
  // 2. 获取热流密度
  
  // 3. 调试输出
//  if (_t_step % 20 == 0 && _qp == 0) {
//    Moose::out << "Layer: " << layer 
//              << " Position: " << _q_point[_qp](_direction)
//             << " Flux: " << flux_value 
//              << " W/m²" << std::endl;
// 只在第一次调用时输出一次 zer 数组
 // 只在第一次调用时输出一次 zer 数组
//static Real _t_last_printed = -1.0;
//  if (_t != _t_last_printed)
//  {
//    std::cout << "[调试] 当前物理时间 = " << _t << " s" << std::endl;
//    Moose::out << "==== zer 数组内容（每个时间步输出一次） ====" << std::endl;
//    for (int size = 0; size < 20; ++size)
//      Moose::out << "zer[" << size << "] = " << _global_array[size] << std::endl;
//    Moose::out << "===========================================" << std::endl;
//
//    _t_last_printed = _t;
//  }
  // 4. 计算残差贡献 (MOOSE约定: 流入为负)
  return -_test[_i][_qp] * h * (T_inf - _u[_qp]);
}

Real
ArrayFluxBC::computeQpJacobian()
{
  // 1. 重新获取当前层
 Real flux = getCurrentFluxValue();
return -_test[_i][_qp] * _phi[_j][_qp] * (-flux); // 明确告诉求解器这里对 u 无导数
}