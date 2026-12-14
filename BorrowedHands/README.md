# 借来的手　Borrowed Hands

一首 6/8 拍的钢琴独奏。全曲 58 小节，约 2 分 53 秒。

如果只借得到一双手，能用它多久？我把这个念头写成五个音。右手先弹 A、D、E、F、E，停在离 D 只差一步的地方。等这句话在左手低一个八度的地方重新出现时，F 变成了升 F。最后，左手把它带回了 D。

## 播放和重建

成品 MP4 可直接播放。要从源码生成，先完整解压到可写目录。Windows 双击 **run.cmd**，结束后会自动打开 `build/BorrowedHands.mp4`。重跑会替换本目录 build 下同名生成文件，修改过的作品请另存。

脚本优先用 uv 建立 Python 3.13 环境，也可使用已安装的 Python 和 pip。第一次安装 Python 依赖需要联网。乐谱、钢琴采样、演奏者原图和文字图层均在包内。生成视频需要支持 OpenGL 3.3 的桌面显卡和驱动。优先调用系统 FFmpeg，找不到时使用 imageio-ffmpeg。NVIDIA 编码器不可用时切到 libx264。

在已配置的 Python 环境也可以直接运行以下命令。

```powershell
python -m pip install -r requirements.txt
python render.py
python verify.py
```

| 操作 | 命令 |
|---|---|
| 只生成 WAV、MP3、MIDI 和音符时间表 | `python render.py --audio-only` |
| 独立混音，不依赖本机 AnyAudio | `python render.py --portable` |
| 低分辨率预览第 97 秒开始的 9 秒 | `python render.py --width 960 --preview 97 9` |
| 指定 CPU 编码 | `python render.py --encoder libx264` |
| 仅重渲染画面，沿用已有 WAV | `python render.py --reuse-wav` |

所有参数也可写在 `run.cmd` 后。预览文件为 `build/test.mp4`。若改动了乐谱，应重建声音和画面，避免旧录音与新键位错开。交付混音在本机使用 AnyAudio。异机没有这个工具时自动启用内置的双声道相加与峰值校准，末位量化可能略有不同。全程无需图像生成服务或密钥。

## 乐谱与演奏

| 文件 | 用途 |
|---|---|
| score.py | 每个 bar 是一小节，依次为本小节秒数、力度、左手、右手和可选换踏板点。冒号后写八分音符的倍数，加号表示和弦，点表示休止 |
| gesture.py | 按左右手和前后乐句分配手指，确定离键与下一次触键的时刻 |
| sound.py | 钢琴采样、力度、踏板与立体声混响。另输出直接声 keys.wav 和房间声 hall.wav |
| recital.py 与 shaders/ | 音画使用同一时间表。左手蓝色，右手金色，键位高度反映按压状态，余光随声音衰减 |
| render.py | 生成并封装 MIDI、WAV、带封面的 MP3 与 H.264/AAC 成片 |
| verify.py | 解码检查音轨和帧数，逐音核对成片里的键位颜色，比较 MIDI 与原乐谱的时刻 |
| assets/ | [演奏者配图](assets/portrait.png)、片名字层、片尾字层、钢琴采样和[配图提示词](assets/image-prompt.txt) |

在 MIDI 里，左右手分轨，CC64 表示延音踏板。外部播放器会使用其自身音色。实际演奏明细在 `build/performance.json`，时间单位为秒。hand 为 0 表示左手，1 表示右手。finger 从拇指到小指依次为 1 到 5。t、up、m 和 v 分别为触键时刻、离键时刻、MIDI 音高和力度。小节索引从 0 开始。

## 音乐中的几个时刻

| 时间 | 音乐 |
|---|---|
| 00:00 | 单声部的五音问句 |
| 00:15 | 左手琶音托起完整主题 |
| 01:00 | 高音区出现轻快的第二支旋律 |
| 01:21 | 两手逐渐靠近高潮，短音连成上行的乐句 |
| 01:40 | 停顿后，主题转到 D 大调 |
| 02:26 | 右手重提开头的问题，左手在低八度回应 |
| 02:45 | 最后的 D 大三和弦由低到高展开，踏板保留尾音 |

钢琴采样为 Alexander Holm 的 [Salamander Grand Piano V3](https://sfzinstruments.github.io/pianos/salamander/)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用。采样变更、原始来源和配图信息见 [CREDITS.md](CREDITS.md)。
