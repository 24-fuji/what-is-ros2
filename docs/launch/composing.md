# 引数、条件、組み合わせ

## 値はあとで決まる

launch は 2 段階で動きます。

1. `generate_launch_description()` が呼ばれ、**予定表**ができる。
2. 予定表を実行する。ここで初めて、引数の値が決まる。

```python
ns = LaunchConfiguration('ns')
if ns == 'robot1':        # 間違い。いつも偽になる
    ...
```

`LaunchConfiguration` のような「あとで決まる値」を **Substitution** と呼びます。

| Substitution | 意味 |
|---|---|
| `LaunchConfiguration('x')` | launch の引数 |
| `FindPackageShare('pkg')` | パッケージの share フォルダー |
| `PathJoinSubstitution([a, 'b'])` | パスをつなぐ |
| `Command(['xacro ', file])` | コマンドの結果 |
| `EnvironmentVariable('HOME')` | 環境変数 |
| `PythonExpression(["'", x, "' == 'a'"])` | 式を計算する |

## 条件

```python
from launch.conditions import IfCondition, UnlessCondition

Node(..., condition=IfCondition(LaunchConfiguration('rviz')))
Node(..., condition=UnlessCondition(LaunchConfiguration('sim')))
Node(..., condition=IfCondition(PythonExpression(["'", LaunchConfiguration('robot'), "' == 'big'"])))
```

## 他の launch を読み込む

```python
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

IncludeLaunchDescription(
    PythonLaunchDescriptionSource(
        PathJoinSubstitution([FindPackageShare('hello_bringup'), 'launch', 'talk.launch.py'])),
    launch_arguments={'ns': 'robot2'}.items(),
)
```

## まとめて設定する

```python
from launch.actions import GroupAction
from launch_ros.actions import PushRosNamespace, SetParameter

GroupAction([
    PushRosNamespace('robot1'),
    SetParameter(name='use_sim_time', value=True),   # 中の全ノードに渡す
    Node(package='hello_py', executable='talker'),
    Node(package='hello_cpp', executable='listener'),
])
```

`use_sim_time` の付け忘れを防ぐのに便利です。

## 順番と終了

```python
from launch.actions import RegisterEventHandler, Shutdown, TimerAction
from launch.event_handlers import OnProcessExit

TimerAction(period=3.0, actions=[node_b])      # 3 秒後に起動

RegisterEventHandler(OnProcessExit(            # setup が終わったら起動
    target_action=setup, on_exit=[node_b]))

Node(..., on_exit=Shutdown())                  # これが終わったら全部終える
```

時間で待つ方法は、遅い PC で失敗します。準備ができたことを確かめる作りか、[ライフサイクルノード](../execution/lifecycle.md)を使います。

## 値を使って分岐したいとき

どうしても普通の Python で書きたいときは、`OpaqueFunction` を使います。

```python
from launch.actions import OpaqueFunction

def setup(context):
    count = int(LaunchConfiguration('count').perform(context))   # ここで文字列になる
    return [Node(package='hello_py', executable='talker', namespace=f'robot{i}')
            for i in range(count)]

return LaunchDescription([
    DeclareLaunchArgument('count', default_value='2'),
    OpaqueFunction(function=setup),
])
```

## 注意点

- launch の引数は、全部**文字列**です。パラメータに渡すときは、型を指定できます: `ParameterValue(LaunchConfiguration('speed'), value_type=float)`。
- `DeclareLaunchArgument` を書かないと、`--show-args` に出ません。
- 読み込んだ launch の引数は、外側にも影響することがあります。同じ名前(`name`、`config` など)を避けます。
