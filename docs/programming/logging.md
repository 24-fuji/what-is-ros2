# ログ

動きを知るための記録です。`print` の代わりに使います。

## 重要度

| 重要度 | 使いどころ | 標準で表示 |
|---|---|---|
| DEBUG | 調べるときの細かい値 | されない |
| INFO | 普通の動き | される |
| WARN | おかしいが、続けられる | される |
| ERROR | その処理は失敗した | される |
| FATAL | 続けられない | される |

## 書き方

```python
log = self.get_logger()
log.info(f'速さ: {speed}')
log.warn('電池が少ない', throttle_duration_sec=5.0)    # 5 秒に 1 回まで
log.info('最初の画像が届いた', once=True)               # 1 回だけ
```

```cpp
RCLCPP_INFO(get_logger(), "速さ: %.2f", speed);
RCLCPP_WARN_THROTTLE(get_logger(), *get_clock(), 5000, "電池が少ない");  // 単位は ms
RCLCPP_INFO_ONCE(get_logger(), "最初の画像が届いた");
RCLCPP_INFO_STREAM(get_logger(), "速さ: " << speed);
```

速い周期の中では、必ず回数を絞ります。大量の表示は、それだけで処理を遅くします。

## 表示を変える

```bash
ros2 run hello_py talker --ros-args --log-level debug            # 全部
ros2 run hello_py talker --ros-args --log-level talker:=debug    # talker だけ
```

| 環境変数 | 意味 |
|---|---|
| `RCUTILS_COLORIZED_OUTPUT=1` | 色を付ける |
| `RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"` | 表示の形 |
| `ROS_LOG_DIR` | ファイルの置き場所(標準は `~/.ros/log`) |

## 見る場所

- 端末
- ファイル `~/.ros/log`
- トピック `/rosout`。`rqt_console` で、全ノードの分をまとめて絞り込めます。

## 注意点

- Humble では、動いているノードの重要度を外から変える標準のサービスはありません。起動のときに決めます。
- `~/.ros/log` は自動では消えません。長く使うロボットでは、容量を確かめます。
- C++ の文字列は `.c_str()` で渡します。`%s` に `std::string` をそのまま渡すと、正しく動きません。
- ログは**標準エラー出力**に出ます。launch で `output='screen'` を付けなくてもログは端末に出ますが、`print` や `std::cout` は出ません。
