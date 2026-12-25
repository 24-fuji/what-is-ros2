# colcon と rosdep

## colcon: ビルドする

| コマンド | 意味 |
|---|---|
| `colcon build` | 全部 |
| `--packages-select a b` | 選んだものだけ |
| `--packages-up-to a` | a と、必要な依存 |
| `--symlink-install` | Python と設定を、作り直さずに反映 |
| `--cmake-args -DCMAKE_BUILD_TYPE=Release` | 最適化する |
| `--event-handlers console_direct+` | 出力を全部見る |
| `--parallel-workers 2` | 同時に作る数を減らす |
| `--continue-on-error` | 失敗しても続ける |
| `colcon list` | パッケージの一覧 |

### メモリが足りないとき

Raspberry Pi などで、ビルドの途中に固まったり落ちたりするのは、たいていメモリ不足です。

```bash
MAKEFLAGS=-j1 colcon build --executor sequential
```

### 作り直すとき

ファイルを消したり名前を変えたりした後は、古いものが残ることがあります。そのパッケージの分だけを消します。

```bash
rm -rf build/my_pkg install/my_pkg
```

### 無視させる

フォルダーに `COLCON_IGNORE` という空のファイルを置くと、その中は飛ばされます。

## rosdep: 依存を入れる

`package.xml` を読み、足りないものを apt や pip で入れます。

```bash
sudo rosdep init      # 最初の 1 回だけ
rosdep update
rosdep install --from-paths src --ignore-src -y
```

| 部分 | 意味 |
|---|---|
| `--from-paths src` | `src` の中のパッケージを調べる |
| `--ignore-src` | `src` にソースがあるものは入れない |
| `-r` | 失敗しても続ける |

## 複数のリポジトリを集める

```bash
vcs import src < my.repos     # 一覧のファイルから、まとめて取得
vcs pull src
```

## 注意点

- `rosdep update` に `sudo` を付けないでください。後で権限の問題が起きます。
- 別のワークスペースを `source` した端末でビルドすると、それが下敷きとして記録されます。**ビルドは、`/opt/ros/humble` だけを `source` した新しい端末**で行うと安全です。
- conda や venv が有効だと、別の Python が使われることがあります。[困ったとき](../reference/troubleshooting.md#ビルド)
