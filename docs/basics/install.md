# 導入と最初の体験

Humble を **Ubuntu 22.04** に入れ、画面の亀を動かします。

> 導入の手順は、公式の文書(2026-12-22 時点)をもとに書きました。このドキュメントを作った環境には Humble が既に入っていたので、手順そのものは**実行していません**。亀を動かす部分は実行しました。

## 導入

### 1. リポジトリを加える

```bash
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y

export ROS_APT_SOURCE_VERSION=$(curl -fsSL -o /dev/null -w '%{url_effective}' https://github.com/ros-infrastructure/ros-apt-source/releases/latest | awk -F/ '{print $NF}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo ${UBUNTU_CODENAME:-${VERSION_CODENAME}})_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
```

### 2. 入れる

```bash
sudo apt update
sudo apt upgrade
sudo apt install ros-humble-desktop ros-dev-tools
```

- **`apt upgrade` を飛ばさないでください。** 入れたばかりの Ubuntu 22.04 では、更新しないまま ROS 2 を入れると、OS の大事なパッケージが**削除される**ことがあると、公式の文書が警告しています。
- `ros-humble-desktop` には RViz2 とサンプルが入ります。画面のないロボットには `ros-humble-ros-base` を使います。

### 3. 端末の設定

```bash
source /opt/ros/humble/setup.bash
```

毎回打つのが面倒なら、`~/.bashrc` の最後に書きます。

```bash
echo 'source /opt/ros/humble/setup.bash' >> ~/.bashrc
```

確かめます。

```bash
echo $ROS_DISTRO     # humble と出る
```

## 最初の通信

端末を 2 つ開きます。

```bash
ros2 run demo_nodes_cpp talker      # 端末 1
ros2 run demo_nodes_py listener     # 端末 2
```

`listener` に `I heard` と出れば成功です。片方は C++、片方は Python で書かれています。**言葉が違っても、型が同じなら話せます。**

## 亀を動かす

```bash
ros2 run turtlesim turtlesim_node       # 端末 1
ros2 run turtlesim turtle_teleop_key    # 端末 2。矢印キーで動く
```

![turtlesim](../images/tools/turtlesim.png)

キーの代わりに、コマンドでも動かせます。上の円は、次のコマンドで描いたものです。

```bash
ros2 topic pub -r 10 /turtle1/cmd_vel geometry_msgs/msg/Twist \
  "{linear: {x: 2.0}, angular: {z: 1.2}}"
```

teleop も `ros2 topic pub` も、同じ `/turtle1/cmd_vel` に速度を送っているだけです。**亀は、誰から来た命令かを知りません。** これが[ノードとグラフ](README.md#ノードとグラフ)で説明した「名前と型だけの約束」です。

### 他の通信も試す

```bash
# サービス: 2 匹目を出す
ros2 service call /spawn turtlesim/srv/Spawn "{x: 2.0, y: 8.0, theta: 0.0, name: 'turtle2'}"

# アクション: 上を向く
ros2 action send_goal /turtle1/rotate_absolute turtlesim/action/RotateAbsolute "{theta: 1.57}"

# パラメータ: 背景の色を変える
ros2 param set /turtlesim background_r 200
```

## うまくいかないとき

| 症状 | 確かめること |
|---|---|
| `ros2: command not found` | その端末で `source` したか |
| `Package 'demo_nodes_cpp' not found` | `ros-base` だけを入れていないか |
| listener に何も出ない | 2 つの端末の `ROS_DOMAIN_ID` が同じか |

他は[困ったとき](../reference/troubleshooting.md)にあります。次は[考え方と設計の基本](concepts.md)へ進んでください。
