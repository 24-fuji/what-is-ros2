# 名前空間とリマップ

コードを変えずに、名前だけを変えて使い回す方法です。

## イメージ

同じマンションの間取りです。**部屋番号**(名前空間)を付ければ、どの部屋にも「台所」があって構いません。**リマップ**は、「台所」の表札を「作業場」に付け替えることです。

## 名前空間

```bash
ros2 run hello_py talker --ros-args -r __ns:=/robot1
```

| コードに書いた名前 | 名前空間 `/robot1` での名前 |
|---|---|
| `chatter` | `/robot1/chatter` |
| `/chatter` | `/chatter`(**変わらない**) |
| `~/debug` | `/robot1/talker/debug` |

だから、コードには `/` で始まる名前を書かないようにします。

## リマップ

```bash
ros2 run hello_py talker --ros-args -r chatter:=talk
```

```python
Node(package='hello_py', executable='talker', remappings=[('chatter', 'talk')])
```

センサのドライバが `/scan_raw` に送り、使う側が `scan` を待っている、というときに、つなぎ替えられます。

## 同じノードを 2 つ動かす

```bash
ros2 run hello_py talker --ros-args -r __node:=talker_a
ros2 run hello_py talker --ros-args -r __node:=talker_b
```

**同じ名前のノードを 2 つ動かしても、エラーになりません。** `ros2 node list` に警告が出るだけです。どちらのパラメータが変わるか分からないので、必ず名前を変えます。

## ロボットを 2 台にする

```python
for ns in ('robot1', 'robot2'):
    actions.append(GroupAction([
        PushRosNamespace(ns),
        IncludeLaunchDescription(...),
    ]))
```

そのままでは分かれないものがあります。

| もの | 理由 | 対策 |
|---|---|---|
| `/tf`、`/tf_static` | `/` から始まる | `remappings=[('/tf', 'tf'), ('/tf_static', 'tf_static')]` |
| 座標系の名前 | `base_link` が 2 つできる | `robot1/base_link` のように前に付ける |
| コードの中の `/...` | 絶対の名前 | コードを直すか、リマップする |

別々の PC で動き、話す必要がないなら、[`ROS_DOMAIN_ID`](../communication/discovery.md#ros_domain_id) を分けるのが最も簡単です。

## 注意点

- サービスとアクションも、同じ方法で名前を変えられます。ただし、アクションは中の 5 つの通信に分かれているため、Humble では名前 1 つのリマップでは変わりません。アクションには**名前空間**を使います。
- パラメータのファイルは、名前空間が変わると合わなくなります。`/**` を使います。[パラメータ](../communication/parameter.md#ファイルのノード名が合わないと黙って無視される)
