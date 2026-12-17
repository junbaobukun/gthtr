#pragma once
#include "ADIntegratedBC.h"
#include "MooseEnum.h"
#include "SharedData.h"
#include "IntegratedBC.h"
#include <vector>

class ArrayFluxBC : public IntegratedBC
{
public:
  static InputParameters validParams();
  ArrayFluxBC(const InputParameters & parameters);
  
protected:
  virtual Real computeQpResidual() override;
  virtual Real computeQpJacobian() override;
    // 辅助方法
  //Real getCurrentFluxValue() const;
  unsigned int getCurrentLayer() const ;
  /// 根据当前 _current_boundary_id 判断属于第几组（0..N-1）
  unsigned int getCurrentGroup() const;
  /// 如果你使用的是非 AD 版本（IntegratedBC）
  //virtual Real computeQpJacobian() override;
  Real getCurrentFluxValue() const ;
  
  Real getCurrentTempfValue() const ;

  double * const _global_array;  // 直接指向zer数组
  const MooseEnum _direction_enum;
  // 全局数组声明
  //static constexpr int MAX_LAYERS = 500;
  //extern double zer[MAX_LAYERS]; // 全局共享数组
  
  // 分层参数
  const unsigned int _num_layers;
  const unsigned int _direction;
  const std::vector<unsigned int> _group_start_ids;     ///< 每组起始边界 id（包含）
  const std::vector<unsigned int> _group_end_ids;       ///< 每组结束边界 id（包含）
};