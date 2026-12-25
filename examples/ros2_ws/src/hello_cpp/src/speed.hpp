#ifndef SPEED_HPP_
#define SPEED_HPP_

constexpr double kMaxSpeed = 1.0;

/// 速さが範囲内かを調べる。ROS を使わないので単体で試せる。
inline bool is_valid_speed(double speed)
{
  return speed >= 0.0 && speed <= kMaxSpeed;
}

#endif  // SPEED_HPP_
