# 群鸟起飞时 · When the Birds Rise

> 我想写一段等待回应的时间。开头，单簧管要等上几秒，长笛才会回答。到最后一次，它刚刚开口，就已经有人在和它一起唱了。

3 分 55 秒的器乐曲。98 小节，15 个乐器声部，3,247 次起音。作品从逐音乐谱开始，用木管、弦乐、竖琴、圆号、钟琴与打击乐采样数字演奏。视频用这份乐谱安排每一次发光、合奏和群鸟的起飞。

| 时间 | 恰好可以听见 |
|---|---|
| 00:00 | 单簧管独自吹出五个音，长笛在高八度回应 |
| 00:37 | 大提琴从和声里走出来，唱出主旋律 |
| 01:07 | 框鼓和弦乐以 3＋2＋2 的方式分担七拍 |
| 01:34 | 圆号拉开第二个主题，小提琴沿着它继续走 |
| 02:11 | 转入三拍子，鼓声消失，独奏小提琴和大提琴相遇 |
| 02:45 | 短暂的停顿后，两个主题一起回到四拍子里 |
| 03:31 | 第一个音程又响起，长笛这次更早加入 |

## 重新演奏

完整解压到可写文件夹，保留全套文件。Windows 双击 **run.cmd** 可生成音频、MV 和互动合奏厅，完成后自动打开电影。再次运行会覆盖本项目 build 下的同名输出。第一次安装 Python 依赖需要联网，之后的演奏、渲染和合奏厅均可离线使用。采样、乐谱、插画和文字图层已经附在项目里。

- 环境以 Python 3.13、64 位桌面系统测试。Windows 脚本优先使用 uv，也支持 py 或 python 与 pip。完整重建建议预留 6 GB 磁盘空间。
- 声音合成使用 CPU。默认混音器按顺序将立体声 32 位浮点信号相加。用环境变量 ANYAUDIO_VENDOR 指向可用的 AnyAudio 源码目录并安装 Node.js，便可调用其原版 sumTracks。传入 `--portable` 切换为 NumPy 求和。
- 影片生成需要桌面 OpenGL 3.3。若系统未安装 FFmpeg，程序会使用 imageio-ffmpeg 的版本。优先采用 NVIDIA H.264 编码，无可用硬件编码器会自动使用 libx264。
- 合奏厅无需服务器。直接双击 `build/delivery/listening/合奏厅.html`，使用近期版本的桌面 Chrome 或 Edge，保留同级 audio 文件夹。左侧跳到第十段「群鸟起飞」，分别点击小提琴和圆号的「独」，就能对照两条旋律。空格播放或暂停，左右箭头移动 5 秒，Esc 恢复合奏。

也可以手动运行，在项目目录执行以下命令。

```shell
python -m pip install -r requirements.txt
python render.py --portable --check
```

| 目标 | 命令 |
|---|---|
| 仅演奏，保留全部分轨，适合没有图形环境的机器 | `python render.py --audio-only --check` |
| 先排练第 25 至 40 小节，生成 tmp/test.wav | `python audition.py test 24 40` |
| 利用已有 WAV 与分轨生成合奏厅 | `python player.py` |
| 仅修改合奏厅界面后更新 HTML | `python player.py --page` |
| 用现有演奏渲染 02:43 开始的 12 秒低分辨率片段 | `python render.py --reuse-audio --width 960 --preview 163 12` |
| 只重新导出完整影片 | `python render.py --reuse-audio --no-desk` |
| 指定 CPU 视频编码器 | `python render.py --encoder libx264` |
| 独立核对 16 轨、WAV、FLAC、MP3 和 MIDI | `python verify.py` |
| 全片解码，核对画面连续性和音轨一致性 | `python audit_movie.py` |

## 文件在哪里

主输出在 `build/delivery/`。Birds.mp4 为 1080p、60 fps 成片，另有 48 kHz、24 位立体声 WAV 和 FLAC、320 kbps MP3、分声部 MIDI、分轨目录 stems、逐音表 events.csv、演奏明细 performance.json、乐段表 cues.csv、镜头表 shots.csv、可选导赏字幕 listening.srt 及本地合奏厅 listening。声部相加的方式见[演奏笔记](score/notes.md)。

- [music.py](music.py) 写每件乐器的音符、和声与奏法。[conductor.py](conductor.py) 控制拍号、细分拍、乐句速度、呼吸和力度。代码中的小节从 0 起，时值单位是八分音符。单独的减号表示休止，叹号为重音，星号为短奏。
- [players.py](players.py) 从 catalog.json 选取采样并处理连奏、起音和声像。[room.py](room.py) 计算早期反射和厅堂尾音。[master.py](master.py) 负责混音、母带处理和可精确还原主混音的分轨。
- [story.py](story.py) 定义分镜和镜头。[flight.py](flight.py) 计算燕群的三维飞行路径。[light.py](light.py) 从分轨和起音推导光点，OpenGL 着色器负责翅膀、光线和画面合成。演奏者使用静态版画插图，手部姿态用于表现音乐场景。
- [player.py](player.py) 将各声部打成可独立解码的 FLAC 数据块。[desk.js](desk.js) 用同一条 Web Audio 时间轴调度全部声部，按曲谱绘制播放位置。
- [CREDITS.md](CREDITS.md) 与 [SAMPLES.md](SAMPLES.md) 说明录音与插画来源。标准重建不需要调用图像生成工具或任何付费 API。
