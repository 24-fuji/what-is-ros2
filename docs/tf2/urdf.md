# URDF とロボットのモデル

**URDF** は、ロボットの形とつながりを XML で書いたものです。

## イメージ

**プラモデルの説明書**です。どんな部品があり、どこにどう付くかが書いてあります。

## 部品とつながり

| 要素 | 意味 |
|---|---|
| `<link>` | 部品。見た目 `<visual>`、当たり判定 `<collision>`、重さ `<inertial>` |
| `<joint>` | 部品のつながり。親、子、位置、動き方 |

| `joint` の型 | 動き |
|---|---|
| `fixed` | 動かない |
| `continuous` | 回り続ける(車輪) |
| `revolute` | 範囲の中で回る(腕の関節) |
| `prismatic` | まっすぐ動く |

## サンプル

`xacro` は、URDF に変数、計算、部品の使い回しを加えたものです。左右の車輪を 1 回書くだけで済みます。

サンプル: [`hello_bringup/urdf/robot.urdf.xacro`](../../examples/ros2_ws/src/hello_bringup/urdf/robot.urdf.xacro)

```text
<?xml version="1.0"?>
<robot name="hello_robot" xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:property name="wheel_radius" value="0.08"/>

  <material name="blue"><color rgba="0.15 0.49 0.88 1"/></material>
  <material name="orange"><color rgba="0.96 0.45 0.19 1"/></material>
  <material name="black"><color rgba="0.1 0.1 0.1 1"/></material>

  <link name="base_link">
    <visual>
      <origin xyz="0 0 0.12"/>
      <geometry><box size="0.4 0.26 0.12"/></geometry>
      <material name="blue"/>
    </visual>
  </link>

  <link name="laser">
    <visual>
      <geometry><cylinder radius="0.05" length="0.06"/></geometry>
      <material name="orange"/>
    </visual>
  </link>
  <joint name="laser_joint" type="fixed">
    <parent link="base_link"/>
    <child link="laser"/>
    <origin xyz="0.12 0 0.21"/>
  </joint>

  <xacro:macro name="wheel" params="side y">
    <link name="${side}_wheel">
      <visual>
        <origin rpy="${pi/2} 0 0"/>
        <geometry><cylinder radius="${wheel_radius}" length="0.04"/></geometry>
        <material name="black"/>
      </visual>
    </link>
    <joint name="${side}_wheel_joint" type="fixed">
      <parent link="base_link"/>
      <child link="${side}_wheel"/>
      <origin xyz="-0.08 ${y} ${wheel_radius}"/>
    </joint>
  </xacro:macro>
  <xacro:wheel side="left" y="0.16"/>
  <xacro:wheel side="right" y="-0.16"/>
</robot>
```

```bash
ros2 launch hello_bringup robot.launch.py
```

![RViz2 でのロボット](../images/tools/rviz2.png)

## 変換が出るまで

サンプル: [`hello_bringup/launch/robot.launch.py`](../../examples/ros2_ws/src/hello_bringup/launch/robot.launch.py)

```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    share = FindPackageShare('hello_bringup')
    urdf = PathJoinSubstitution([share, 'urdf', 'robot.urdf.xacro'])
    description = ParameterValue(Command(['xacro ', urdf]), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', description='RViz2 を開くか'),
        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[{'robot_description': description}]),
        Node(package='hello_py', executable='tf_broadcaster'),
        Node(
            package='rviz2', executable='rviz2',
            arguments=['-d', PathJoinSubstitution([share, 'rviz', 'robot.rviz'])],
            condition=IfCondition(LaunchConfiguration('rviz'))),
    ])
```

`robot_state_publisher` が URDF を読み、変換を出します。

| つながり | 誰が出すか |
|---|---|
| `fixed` | `robot_state_publisher` が `/tf_static` に |
| 動く関節 | `/joint_states` を受け取り、`robot_state_publisher` が `/tf` に |
| `odom` → `base_link` | 車輪の計算をするノード(サンプルでは `tf_broadcaster`) |

動く関節があるのに `/joint_states` を出すノードがないと、その先の部品が RViz2 に正しく出ません。試すだけなら `joint_state_publisher_gui` で動かせます。

## 確かめる

```bash
xacro robot.urdf.xacro > robot.urdf
check_urdf robot.urdf       # sudo apt install liburdfdom-tools
```

## 注意点

- launch で `robot_description` を渡すときは、`ParameterValue(..., value_type=str)` を付けます。付けないと、YAML として読もうとして失敗することがあります。
- 位置は m、角度は rad です。xacro では `${pi/2}` と書けます。
- 円柱は **z 軸に沿って**立っています。車輪にするには 90 度倒します。
- 3D の形のファイルは `package://パッケージ名/meshes/...` で指定し、インストールの設定も書きます。
- シミュレーションには `<collision>` と `<inertial>` も必要です。重さが 0 や、でたらめな慣性だと、ロボットが飛んでいきます。
