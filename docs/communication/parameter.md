# パラメータ

ノードの**設定**です。コードを変えずに、起動のときや動いている間に変えられます。

## イメージ

機械に付いた**つまみ**です。機械ごとに付いていて、機械を片付けるとつまみもなくなります。

## 基本情報

| 型 | 例 |
|---|---|
| bool、integer、double、string | `true`、`3`、`0.5`、`'taro'` |
| 上の 4 つの配列、byte の配列 | `[1, 2, 3]` |

辞書(入れ子)はありません。`.` で区切った名前(`pid.kp`)で表します。

## Python で書く

サンプル: [`hello_py/hello_py/param_node.py`](../../examples/ros2_ws/src/hello_py/hello_py/param_node.py)

```python
import rclpy
from rcl_interfaces.msg import FloatingPointRange, ParameterDescriptor, SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class ParamNode(Node):
    def __init__(self):
        super().__init__('param_node')
        self.declare_parameter('robot_name', 'taro')
        self.declare_parameter(
            'speed', 0.5,
            ParameterDescriptor(
                description='速さ [m/s]',
                floating_point_range=[FloatingPointRange(from_value=0.0, to_value=1.0)]))
        self.add_on_set_parameters_callback(self.on_set)
        self.create_timer(1.0, self.on_timer)

    def on_set(self, params):
        for p in params:
            if p.name == 'robot_name' and p.value == '':
                return SetParametersResult(successful=False, reason='名前が空です')
        return SetParametersResult(successful=True)

    def on_timer(self):
        name = self.get_parameter('robot_name').value
        speed = self.get_parameter('speed').value
        self.get_logger().info(f'{name}: {speed} m/s')


def main():
    rclpy.init()
    node = ParamNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
```

1. **宣言する** (`declare_parameter`)。型と既定値がここで決まる。
2. **読む** (`get_parameter`)。使うたびに読めば、変更がすぐ反映される。
3. **変更を調べる** (`add_on_set_parameters_callback`)。だめなら断る。必要なときだけ。

C++ の例は [`param_node.cpp`](../../examples/ros2_ws/src/hello_cpp/src/param_node.cpp) にあります。C++ では、戻り値のハンドルをメンバ変数に入れておきます。

## 渡し方

```bash
# 起動のとき、1 つずつ
ros2 run hello_cpp param_node --ros-args -p speed:=0.7

# ファイルで
ros2 run hello_cpp param_node --ros-args --params-file params.yaml

# 動いている間に
ros2 param set /param_node speed 0.9
```

サンプル: [`hello_bringup/config/params.yaml`](../../examples/ros2_ws/src/hello_bringup/config/params.yaml)

```yaml
param_node:
  ros__parameters:
    robot_name: jiro
    speed: 0.8
```

## 実際の動き

| 操作 | 結果 |
|---|---|
| `ros2 param set /param_node speed 0.9` | `Set parameter successful` |
| `... speed 1.5` | `Parameter {speed} doesn't comply with floating point range.` |
| `... speed 1` | `Wrong parameter type, parameter {speed} is of type {double}, setting it to {integer} is not allowed.` |
| `... robot_name ''` | `名前が空です`(自分で書いた検査) |
| `... nothing 1` | `parameter 'nothing' cannot be set because it was not declared` |

### 型に厳しい

`speed:=1` は**整数**なので、小数のパラメータには入りません。**`1.0` と書きます。** 起動のときに間違えると、C++ のノードは例外で終わります。

```text
what():  parameter 'speed' has invalid type: Wrong parameter type, parameter {speed} is of type {double}, setting it to {integer} is not allowed.
```

### ファイルのノード名が合わないと、黙って無視される

同じ `params.yaml` を渡し、ノードの名前だけを変えた結果です。

| 起動のしかた | 使われた値 |
|---|---|
| そのまま | `jiro: 0.80`(ファイルの値) |
| `-r __ns:=/robot1` を付ける | `taro: 0.50`(**既定値**) |
| `-r __node:=foo` を付ける | `taro: 0.50`(**既定値**) |

エラーは出ません。名前空間が変わっても使えるようにするには、`/**` を使います。

```yaml
/**:
  ros__parameters:
    speed: 0.8
```

## コマンドで調べる

```bash
ros2 param list /param_node
ros2 param describe /param_node speed     # 説明と範囲
ros2 param dump /param_node > saved.yaml  # 今の値を書き出す
```

## 注意点

- **宣言していないパラメータは使えません。** ファイルの打ち間違いは、エラーにならずに無視されます。
- ノードを終えると、変更は消えます。残すなら `dump` してファイルにします。
- `add_on_set_parameters_callback` は**調べるだけ**にします。この時点ではまだ値が変わっておらず、他の検査が断ることもあります。
- `use_sim_time` は、全ノードが最初から持っています。
- 速く変わる値(目標速度など)はトピックで送ります。

## 発展

- パラメータの読み書きは、ノードごとの 6 つのサービス (`/param_node/set_parameters` など) で行われます。
- 複数の値を一度にまとめて変えるには、`set_parameters_atomically` を使います。1 つでも断られると、全部が元のままです。PID の 3 つのゲインのように、組で意味を持つ値に向きます。
