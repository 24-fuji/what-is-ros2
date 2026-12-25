#include <gtest/gtest.h>

#include "speed.hpp"

TEST(Speed, AcceptsInsideRange)
{
  EXPECT_TRUE(is_valid_speed(0.0));
  EXPECT_TRUE(is_valid_speed(0.5));
  EXPECT_TRUE(is_valid_speed(1.0));
}

TEST(Speed, RejectsOutsideRange)
{
  EXPECT_FALSE(is_valid_speed(-0.1));
  EXPECT_FALSE(is_valid_speed(1.5));
}
