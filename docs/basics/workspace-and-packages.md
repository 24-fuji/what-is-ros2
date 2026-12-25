# ワークスペースとパッケージ

自分のコードを置き、ビルドして動かすまでの流れです。

## イメージ

**パッケージ**は 1 冊の本、**ワークスペース**は本棚です。`colcon` は、本棚の本を順番を考えて製本する係です。

## 形

```text
ros2_ws/            ワークスペース
├── src/            自分で書くのはここだけ
│   ├── hello_py/   パッケージ
│   └── hello_cpp/
├── build/          途中のファイル(自動でできる)
├── install/        完成品(自動でできる)
└── log/            記録(自動でできる)
```

`build`、`install`、`log` は消しても作り直せます。Git には入れません。

## 作って動かす

```bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src

ros2 pkg create --build-type ament_python my_py_pkg --dependencies rclpy std_msgs
ros2 pkg create --build-type ament_cmake  my_cpp_pkg --dependencies rclcpp std_msgs

cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y    # 足りない依存を入れる
colcon build --symlink-install
source install/setup.bash
```

`rosdep` を初めて使うときは、先に `sudo rosdep init` と `rosdep update` が必要です。

> **ビルドは、`src` の 1 つ上で**行います。`src` の中で実行すると、そこに `build` などができてしまいます。

## 下敷きと上乗せ

| 呼び方 | 例 | 役割 |
|---|---|---|
| underlay(下敷き) | `/opt/ros/humble` | 元からある部品 |
| overlay(上乗せ) | `~/ros2_ws/install` | 自分の部品。同じ名前なら**こちらが優先** |

- `source install/setup.bash` は、下敷きと上乗せの両方を取り込みます。
- `source install/local_setup.bash` は、上乗せだけを取り込みます。

公式のパッケージを少し直して試したいときは、ソースを `src` に置いてビルドすれば、そちらが使われます。

## パッケージの中身

### Python (`ament_python`)

```text
hello_py/
├── package.xml           名前、版、依存
├── setup.py              どの関数をコマンドにするか
├── setup.cfg             置き場所(変更しない)
├── resource/hello_py     目印の空ファイル(消さない)
└── hello_py/             Python のコード
    ├── __init__.py
    └── talker.py
```

`setup.py` の `entry_points` に書いたものだけが、`ros2 run` で動きます。

```python
entry_points={
    'console_scripts': [
        'talker = hello_py.talker:main',   # コマンド名 = モジュール:関数
    ],
},
```

### C++ (`ament_cmake`)

```text
hello_cpp/
├── package.xml
├── CMakeLists.txt        何をどうビルドするか
├── src/
└── include/hello_cpp/    外に見せるヘッダー
```

最小の `CMakeLists.txt` は次の形です。

```cmake
cmake_minimum_required(VERSION 3.8)
project(hello_cpp)

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)

add_executable(talker src/talker.cpp)
ament_target_dependencies(talker rclcpp std_msgs)

install(TARGETS talker DESTINATION lib/${PROJECT_NAME})   # 忘れると ros2 run で見つからない

ament_package()   # 必ず最後
```

### package.xml の依存

| タグ | いつ必要か |
|---|---|
| `<depend>` | ビルドと実行の両方。迷ったらこれ |
| `<build_depend>` | ビルドのときだけ |
| `<exec_depend>` | 実行のときだけ。Python の依存や launch で使うもの |
| `<test_depend>` | 試験のときだけ |
| `<buildtool_depend>` | ビルドの道具 (`ament_cmake`) |

ここに書いた依存を見て、`colcon` は順番を決め、`rosdep` は足りないものを入れます。**書き忘れても自分の環境では動くことがあり、他の人の環境で失敗します。**

## よく使う colcon

| コマンド | 意味 |
|---|---|
| `colcon build --packages-select hello_py` | 1 つだけ |
| `colcon build --packages-up-to hello_bringup` | それと、必要な依存だけ |
| `colcon build --symlink-install` | Python や launch を、作り直さずに反映する |
| `colcon test && colcon test-result --verbose` | 試験と結果 |

`--symlink-install` でも、C++ の変更、新しいファイルの追加、`setup.py` の変更にはビルドが必要です。

## このドキュメントのサンプル

```bash
cd examples/ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch hello_bringup talk.launch.py
```

`examples/` には `COLCON_IGNORE` を置いてあります。このリポジトリを自分のワークスペースの `src` に置いても、サンプルは一緒にビルドされません。

## 注意点

- パッケージ名は、英小文字、数字、`_` にします。
- パッケージの中に、別のパッケージを入れられません。
- Python の環境(conda など)が有効だと、違う Python が使われて失敗することがあります。[困ったとき](../reference/troubleshooting.md#ビルド)
