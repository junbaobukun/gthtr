#pragma once

#include "GeneralVectorPostprocessor.h"
#include "SharedData.h"

class JunUserObjectVectorPostprocessor : public GeneralVectorPostprocessor
{
public:
  static InputParameters validParams();
  JunUserObjectVectorPostprocessor(const InputParameters & parameters);
  virtual void initialize() override {}
  virtual void execute() override;
  virtual void finalize() override {}

protected:
  double * const _global_array;  // 直接指向zer数组
  const UserObject & _user_object1;
  const UserObject & _user_object2;
  const UserObject & _user_object3;
  const UserObject & _user_object4;
  const UserObject & _user_object5;
  const UserObject & _user_object6;
  const UserObject & _user_object7;
  const UserObject & _user_object8;
  const UserObject & _user_object9;
  const UserObject & _user_object10;
  const UserObject & _user_object11;
  const UserObject & _user_object12;
  const UserObject & _user_object13;
  const UserObject & _user_object14;
  const UserObject & _user_object15;
  const UserObject & _user_object16;
  const UserObject & _user_object17;
  const UserObject & _user_object18;
  const UserObject & _user_object19;
  const UserObject & _user_object20;
  const UserObject & _user_object21;
  const UserObject & _user_object22;
  const UserObject & _user_object23;
  const UserObject & _user_object24;
  const UserObject & _user_object25;
  const UserObject & _user_object26;
  std::vector<Point> _points1;
  std::vector<Point> _points2;
  std::vector<Point> _points3;
  std::vector<Point> _points4;
  std::vector<Point> _points5;
  std::vector<Point> _points6;
  std::vector<Point> _points7;
  std::vector<Point> _points8;
  std::vector<Point> _points9;
  std::vector<Point> _points10;
  std::vector<Point> _points11;
  std::vector<Point> _points12;
  std::vector<Point> _points13;
  std::vector<Point> _points14;
  std::vector<Point> _points15;
  std::vector<Point> _points16;
  std::vector<Point> _points17;
  std::vector<Point> _points18;
  std::vector<Point> _points19;
  std::vector<Point> _points20;
  std::vector<Point> _points21;
  std::vector<Point> _points22;
  std::vector<Point> _points23;
  std::vector<Point> _points24;
  std::vector<Point> _points25;
  std::vector<Point> _points26;
  void fillPoints();
};