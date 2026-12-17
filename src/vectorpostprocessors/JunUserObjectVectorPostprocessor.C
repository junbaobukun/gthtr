#include "DelimitedFileReader.h"
#include "UserObjectInterface.h"
#include <iostream>
#include "SharedData.h"
#include "JunUserObjectVectorPostprocessor.h"
#include <vector>


 
extern "C" void relap5( int(*a)[50000], double(*b)[50000]);
registerMooseObject("GTHTRApp", JunUserObjectVectorPostprocessor);

InputParameters
JunUserObjectVectorPostprocessor::validParams()
{
  InputParameters params = GeneralVectorPostprocessor::validParams();
  params.addRequiredParam<UserObjectName>("userobject1", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject2", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject3", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject4", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject5", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject6", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject7", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject8", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject9", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject10", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject11", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject12", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject13", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject14", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject15", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject16", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject17", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject18", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject19", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject20", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject21", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject22", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject23", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject24", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject25", "用户对象名称");
  params.addRequiredParam<UserObjectName>("userobject26", "用户对象名称");
  params.addParam<std::vector<Point>>("points", "手动指定的评估点");
  params.addParam<FileName>("points_file", "包含评估点的文件");
  params.addClassDescription("将用户对象数据直接存入zer数组的处理器");
  return params;
}

JunUserObjectVectorPostprocessor::JunUserObjectVectorPostprocessor(
    const InputParameters & parameters)
  : GeneralVectorPostprocessor(parameters),
    _global_array(zer), // 直接使用全局数组
    _user_object1(getUserObject<UserObject>("userobject1")),
    _user_object2(getUserObject<UserObject>("userobject2")),
    _user_object3(getUserObject<UserObject>("userobject3")),
    _user_object4(getUserObject<UserObject>("userobject4")),
    _user_object5(getUserObject<UserObject>("userobject5")),
    _user_object6(getUserObject<UserObject>("userobject6")),
    _user_object7(getUserObject<UserObject>("userobject7")),
    _user_object8(getUserObject<UserObject>("userobject8")),
    _user_object9(getUserObject<UserObject>("userobject9")),
    _user_object10(getUserObject<UserObject>("userobject10")),
    _user_object11(getUserObject<UserObject>("userobject11")),
    _user_object12(getUserObject<UserObject>("userobject12")),
    _user_object13(getUserObject<UserObject>("userobject13")),
    _user_object14(getUserObject<UserObject>("userobject14")),
    _user_object15(getUserObject<UserObject>("userobject15")),
    _user_object16(getUserObject<UserObject>("userobject16")),
    _user_object17(getUserObject<UserObject>("userobject17")),
    _user_object18(getUserObject<UserObject>("userobject18")),
    _user_object19(getUserObject<UserObject>("userobject19")),
    _user_object20(getUserObject<UserObject>("userobject20")),
    _user_object21(getUserObject<UserObject>("userobject21")),
    _user_object22(getUserObject<UserObject>("userobject22")),
    _user_object23(getUserObject<UserObject>("userobject23")),
    _user_object24(getUserObject<UserObject>("userobject24")),
    _user_object25(getUserObject<UserObject>("userobject25")),
    _user_object26(getUserObject<UserObject>("userobject26"))
{
  //fillPoints();
}

//void
//JunUserObjectVectorPostprocessor::fillPoints()
//{
//  if (!isParamValid("points") && !isParamValid("points_file"))
//  {
//    _points = _user_object1.spatialPoints();
//  }
//  else
//  {
//    if (isParamValid("points") && isParamValid("points_file"))
//      paramError("points", "不能同时指定points和points_file");
//
//    if (isParamValid("points"))
//      _points = getParam<std::vector<Point>>("points");
//    else if (isParamValid("points_file"))
//    {
//      const FileName & points_file = getParam<FileName>("points_file");
//      MooseUtils::DelimitedFileReader file(points_file, &_communicator);
//      file.setFormatFlag(MooseUtils::DelimitedFileReader::FormatFlag::ROWS);
//      file.read();
//      _points = file.getDataAsPoints();
//    }
//  }
//}

void
JunUserObjectVectorPostprocessor::execute()
{
//下次修改一下做个双重for循环
  _points1 = _user_object1.spatialPoints();
  for (size_t i = 0; i < _points1.size(); ++i)
  {
    _global_array[98+8*i] = _user_object1.spatialValue(_points1[i]);
  }
  _points2 = _user_object2.spatialPoints();
    for (size_t i = 0; i < _points2.size(); ++i)
  {
    _global_array[320+98+8*i] = _user_object2.spatialValue(_points2[i]);
  }
   _points3 = _user_object3.spatialPoints();
    for (size_t i = 0; i < _points3.size(); ++i)
  {
    _global_array[640+98+8*i] = _user_object3.spatialValue(_points3[i]);
  }
   _points4 = _user_object4.spatialPoints();
    for (size_t i = 0; i < _points4.size(); ++i)
  {
    _global_array[960+98+8*i] = _user_object4.spatialValue(_points4[i]);
  }
   _points5 = _user_object5.spatialPoints();
    for (size_t i = 0; i < _points5.size(); ++i)
  {
    _global_array[1280+98+8*i] = _user_object5.spatialValue(_points5[i]);
  }
   _points6 = _user_object6.spatialPoints();
    for (size_t i = 0; i < _points6.size(); ++i)
  {
    _global_array[1600+98+8*i] = _user_object6.spatialValue(_points6[i]);
  }
   _points7 = _user_object7.spatialPoints();
    for (size_t i = 0; i < _points7.size(); ++i)
  {
    _global_array[1920+98+8*i] = _user_object7.spatialValue(_points7[i]);
  }
   _points8 = _user_object8.spatialPoints();
    for (size_t i = 0; i < _points8.size(); ++i)
  {
    _global_array[2240+98+8*i] = _user_object8.spatialValue(_points8[i]);
  }
   _points9 = _user_object9.spatialPoints();
    for (size_t i = 0; i < _points9.size(); ++i)
  {
    _global_array[2560+98+8*i] = _user_object9.spatialValue(_points9[i]);
  }
   _points10 = _user_object10.spatialPoints();
    for (size_t i = 0; i < _points10.size(); ++i)
  {
    _global_array[2880+98+8*i] = _user_object10.spatialValue(_points10[i]);
  }
   _points11 = _user_object11.spatialPoints();
    for (size_t i = 0; i < _points11.size(); ++i)
  {
    _global_array[3200+98+8*i] = _user_object11.spatialValue(_points11[i]);
  }
   _points12 = _user_object12.spatialPoints();
    for (size_t i = 0; i < _points12.size(); ++i)
  {
    _global_array[3520+98+8*i] = _user_object12.spatialValue(_points12[i]);
  }
   _points13 = _user_object13.spatialPoints();
    for (size_t i = 0; i < _points13.size(); ++i)
  {
    _global_array[3840+98+8*i] = _user_object13.spatialValue(_points13[i]);
  }
   _points14 = _user_object14.spatialPoints();
    for (size_t i = 0; i < _points14.size(); ++i)
  {
    _global_array[4160+98+8*i] = _user_object14.spatialValue(_points14[i]);
  }
   _points15 = _user_object15.spatialPoints();
    for (size_t i = 0; i < _points15.size(); ++i)
  {
    _global_array[4480+98+8*i] = _user_object15.spatialValue(_points15[i]);
  }
   _points16 = _user_object16.spatialPoints();
    for (size_t i = 0; i < _points16.size(); ++i)
  {
    _global_array[4800+98+8*i] = _user_object16.spatialValue(_points16[i]);
  }
   _points17 = _user_object17.spatialPoints();
    for (size_t i = 0; i < _points17.size(); ++i)
  {
    _global_array[5120+98+8*i] = _user_object17.spatialValue(_points17[i]);
  }
   _points18 = _user_object18.spatialPoints();
    for (size_t i = 0; i < _points18.size(); ++i)
  {
    _global_array[5440+98+8*i] = _user_object18.spatialValue(_points18[i]);
  }
   _points19 = _user_object19.spatialPoints();
    for (size_t i = 0; i < _points19.size(); ++i)
  {
    _global_array[5760+98+8*i] = _user_object19.spatialValue(_points19[i]);
  }
   _points20 = _user_object20.spatialPoints();
    for (size_t i = 0; i < _points20.size(); ++i)
  {
    _global_array[6080+98+8*i] = _user_object20.spatialValue(_points20[i]);
  }
   _points21 = _user_object21.spatialPoints();
    for (size_t i = 0; i < _points21.size(); ++i)
  {
    _global_array[6400+98+8*i] = _user_object21.spatialValue(_points21[i]);
  }
   _points22 = _user_object22.spatialPoints();
    for (size_t i = 0; i < _points22.size(); ++i)
  {
    _global_array[6720+98+8*i] = _user_object22.spatialValue(_points22[i]);
  }
   _points23 = _user_object23.spatialPoints();
    for (size_t i = 0; i < _points23.size(); ++i)
  {
    _global_array[7040+98+8*i] = _user_object23.spatialValue(_points23[i]);
  }
   _points24 = _user_object24.spatialPoints();
    for (size_t i = 0; i < _points24.size(); ++i)
  {
    _global_array[7360+98+8*i] = _user_object24.spatialValue(_points24[i]);
  }
   _points25 = _user_object25.spatialPoints();
    for (size_t i = 0; i < _points25.size(); ++i)
  {
    _global_array[7680+98+8*i] = _user_object25.spatialValue(_points25[i]);
  }
   _points26 = _user_object26.spatialPoints();
    for (size_t i = 0; i < _points26.size(); ++i)
  {
    _global_array[8000+98+8*i] = _user_object26.spatialValue(_points26[i]);
  }
  zei[4] = 1;
// ====== 只让 rank 0 调 relap5 ======
  if (_communicator.rank() == 0)
  {
    relap5(&zei, &zer);
  }
  // ====== MPI 同步 zer / zei ======
  constexpr unsigned int N = 50000;
  std::vector<double> zer_buf;
  std::vector<int>    zei_buf;

  if (_communicator.rank() == 0)
  {
    zer_buf.assign(zer, zer + N);
    zei_buf.assign(zei, zei + N);
  }
  else
  {
    zer_buf.resize(N);
    zei_buf.resize(N);
  }

  _communicator.broadcast(zer_buf, 0);
  _communicator.broadcast(zei_buf, 0);

  std::copy(zer_buf.begin(), zer_buf.end(), zer);
  std::copy(zei_buf.begin(), zei_buf.end(), zei);
 //relap5_();
  //double val = 3.14;
  //myfunc(&val);
  //Moose::out << "val = " << val << std::endl;

  // 可选：清零剩余元素（如果需要）
  // for (size_t i = _points.size(); i < 500; ++i)
  //  _global_array[i] = 0.0;

 //   Moose::out << "=== First 20 values in zer array ===\n";
 // for (size_t i = 0; i < 350; ++i) {
 //   Moose::out << "zer[" << i << "] = " << _global_array[i] << "\n";
 // }
 // Moose::out << "===================================\n";
}