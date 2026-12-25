# テスト

## 3 つの段階

| 段階 | 試すもの | 速さ | 道具 |
|---|---|---|---|
| 単体 | ROS を使わない計算 | とても速い | pytest、gtest |
| ノード | 1 つのノードの通信 | 数秒 | rclpy + pytest、launch_testing |
| 全体 | 記録やシミュレーション | 遅い | rosbag2、Gazebo |

**単体を多く、全体を少なく**します。そのために[計算と通信を分けます](../basics/concepts.md#3-計算と通信を分ける)。

## 単体の試験

サンプル: [`hello_py/test/test_check_speed.py`](../../examples/ros2_ws/src/hello_py/test/test_check_speed.py)

```python
from hello_py.speed_server import check_speed


def test_accepts_inside_range():
    assert check_speed(0.5)[0]


def test_accepts_limits():
    assert check_speed(0.0)[0]
    assert check_speed(1.0)[0]


def test_rejects_outside_range():
    assert not check_speed(1.5)[0]
    assert not check_speed(-0.1)[0]
```

サンプル: [`hello_cpp/test/test_speed.cpp`](../../examples/ros2_ws/src/hello_cpp/test/test_speed.cpp)

```cpp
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
```

C++ では `CMakeLists.txt` に加えます。

```cmake
if(BUILD_TESTING)
  find_package(ament_cmake_gtest REQUIRED)
  ament_add_gtest(test_speed test/test_speed.cpp)
  target_include_directories(test_speed PRIVATE src)
endif()
```

```bash
colcon test --packages-select hello_py hello_cpp
colcon test-result --verbose
```

`colcon test` は、試験が失敗しても、それだけでは分かりにくい表示になります。**必ず `colcon test-result` を見ます。**

## ノードの試験

同じプロセスにノードを 2 つ作り、返事を確かめる例です。

```python
import rclpy
from hello_interfaces.srv import SetSpeed
from hello_py.speed_server import SpeedServer
from rclpy.executors import SingleThreadedExecutor


def test_rejects_too_fast():
    rclpy.init()
    server = SpeedServer()
    tester = rclpy.create_node('tester')
    executor = SingleThreadedExecutor()
    executor.add_node(server)
    executor.add_node(tester)
    try:
        client = tester.create_client(SetSpeed, 'set_speed')
        assert client.wait_for_service(timeout_sec=5.0)
        future = client.call_async(SetSpeed.Request(speed=9.0))
        executor.spin_until_future_complete(future, timeout_sec=5.0)
        assert future.done()
        assert not future.result().success
    finally:
        rclpy.shutdown()
```

- **`sleep` で待たず、条件と時間の制限で待ちます。** `sleep` は、遅い PC で失敗します。
- 試験のときは、普段と違う `ROS_DOMAIN_ID` を使います。動いているロボットに命令が届くのを防げます。

複数のプロセスを起動して試すには、`launch_testing` を使います。

## 記録を使う

実機で記録した [rosbag2](../tools/rosbag2.md) を再生し、同じ入力で前と後の結果を比べます。認識や自己位置推定の変更に向いています。

## 発展

- 通信の順番や時間に頼る試験は、たまに失敗します(flaky)。失敗を無視する癖が付く前に、単体の試験へ移せないか考えます。
