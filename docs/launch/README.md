# launch

**複数のノードを、設定ごとまとめて起動する**仕組みです。

## イメージ

**開店の手順書**です。「照明をつけ、レジを開け、BGM を流す」を毎朝 1 つずつ思い出す代わりに、1 枚の紙にしておきます。

## 動かす

```bash
ros2 launch hello_bringup talk.launch.py
ros2 launch hello_bringup talk.launch.py ns:=robot2 listen:=false   # 引数を渡す
ros2 launch hello_bringup talk.launch.py --show-args                # 引数の一覧
```

```text
[INFO] [talker-1]: process started with pid [9889]
[INFO] [listener-2]: process started with pid [9891]
[INFO] [param_node-3]: process started with pid [9893]
[listener-2] [INFO] [1798239508.290470533] [robot1.listener]: 受信: こんにちは 1
[param_node-3] [INFO] [1798239508.241695909] [param_node]: jiro: 0.8 m/s
```

`Ctrl+C` で全部が終わります。

## 3 つの書き方

| 形式 | 向いている場合 |
|---|---|
| Python | 条件や繰り返しなど、何でも書ける。**例が最も多い** |
| XML | 短い。ROS 1 に似ている |
| YAML | 短い。例は少ない |

### Python

サンプル: [`hello_bringup/launch/talk.launch.py`](../../examples/ros2_ws/src/hello_bringup/launch/talk.launch.py)

```python
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    params = PathJoinSubstitution([FindPackageShare('hello_bringup'), 'config', 'params.yaml'])
    return LaunchDescription([
        DeclareLaunchArgument('ns', default_value='robot1', description='名前空間'),
        DeclareLaunchArgument('listen', default_value='true', description='listener も動かすか'),
        Node(package='hello_py', executable='talker', namespace=LaunchConfiguration('ns')),
        Node(
            package='hello_cpp', executable='listener', namespace=LaunchConfiguration('ns'),
            condition=IfCondition(LaunchConfiguration('listen'))),
        Node(package='hello_py', executable='param_node', parameters=[params], output='screen'),
    ])
```

### XML

サンプル: [`hello_bringup/launch/talk.launch.xml`](../../examples/ros2_ws/src/hello_bringup/launch/talk.launch.xml)

```xml
<launch>
  <arg name="ns" default="robot1" description="名前空間"/>
  <arg name="listen" default="true" description="listener も動かすか"/>
  <node pkg="hello_py" exec="talker" namespace="$(var ns)"/>
  <node pkg="hello_cpp" exec="listener" namespace="$(var ns)" if="$(var listen)"/>
  <node pkg="hello_py" exec="param_node" output="screen">
    <param from="$(find-pkg-share hello_bringup)/config/params.yaml"/>
  </node>
</launch>
```

2 つは同じ動きをします。

## Node の主な引数

| 引数 | 意味 | 例 |
|---|---|---|
| `package`、`executable` | 何を動かすか | `'hello_py'`、`'talker'` |
| `name` | ノード名を変える | `'talker_left'` |
| `namespace` | 名前空間 | `'robot1'` |
| `parameters` | ファイルか辞書の**リスト** | `[params, {'speed': 0.5}]`(後が優先) |
| `remappings` | 名前を変える | `[('chatter', 'talk')]` |
| `arguments` | コマンドの引数 | `['-d', rviz_file]` |
| `output` | 標準出力の行き先 | `'screen'` |
| `condition` | 動かす条件 | `IfCondition(...)` |
| `respawn` | 落ちたら起動し直す | `True` |

## この章のページ

| ページ | 内容 |
|---|---|
| [引数、条件、組み合わせ](composing.md) | 引数、分岐、他の launch の読み込み、起動の順番 |
| [名前空間とリマップ](namespace-and-remap.md) | 同じノードを 2 つ動かす、ロボットを増やす |

## 置き場所

launch は、専用のパッケージ(`○○_bringup` という名前が多い)に集めると、整理しやすくなります。**インストールの設定を忘れずに**書きます。[CMake と setup.py](../programming/cmake-and-setup.md)

ファイル名は `.launch.py`、`.launch.xml` で終わらせます。

## 注意点

- `generate_launch_description()` の中では、引数の値は**まだ決まっていません**。`LaunchConfiguration('ns')` は文字列ではなく「後で決まる値」です。`if` で比べられません。[引数、条件、組み合わせ](composing.md#値はあとで決まる)
- 起動の**順番は保証されません**。相手がいなければ待つ、という作りにします。
- パラメータのファイルは、ノード名と名前空間が合わないと、[黙って無視されます](../communication/parameter.md#ファイルのノード名が合わないと黙って無視される)。
