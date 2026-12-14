# 《借来的手》作品信息

作曲、钢琴编配、数字演奏与影像程序由 Codex 为本次请求创作。作品使用钢琴单音采样演奏，旋律、和声和演奏时间均由乐谱生成。片中人物是虚构的星光演奏者。

## 钢琴原始采样

[Salamander Grand Piano V3](https://sfzinstruments.github.io/pianos/salamander/) by Alexander Holm. Licensed under [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/).

The source recordings are available from [SFZ Instruments](https://github.com/sfzinstruments/SalamanderGrandPiano/tree/master/Samples) and [the original archive](https://archive.org/details/SalamanderGrandPianoV3). Source bank version V3. The project includes a reduced bank in `assets/piano`. Samples were selected, shortened to at most eight seconds, faded at the end and encoded as 16-bit stereo FLAC. Playback includes leading-edge alignment, transposition, velocity shaping, filtering, damper timing and room convolution. The above credit and license link apply to the samples. No endorsement is implied.

原琴为 Yamaha C5。片尾和媒体元数据保留钢琴采样署名。单独传递 WAV 时请一并保留采样署名与许可链接。仓库中的采样文件由 `fetch.py` 取材并整理，合成作品不需要下载其他曲目。

## 图与字

演奏者配图由 OpenAI 内置图像生成工具创作，完整提示词见 [image-prompt.txt](assets/image-prompt.txt)。片名、英文副题和片尾句子由程序单独排版，成片程序只需两幅已附的透明文字图层。可选的 `typeplates.py` 在原机器上使用现有华文行楷、华文楷体和 Georgia 字体，源码包没有分发字体文件。
