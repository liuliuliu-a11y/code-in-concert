# 创作与素材

乐曲《群鸟起飞时》由 Codex 根据创作委托逐音编写。乐谱、配器、数字演奏、混音、合奏厅和影像渲染程序为本项目创作。演奏者为虚构形象。

## 乐器录音

采用 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 与 [Versilian Community Sample Library](https://versilian-studios.com/vcsl/) 乐器单音，按 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) 使用。原始获取路径和版本见 [SAMPLES.md](SAMPLES.md) 及 bank.json。assets 中包含 707 个录音，catalog.json 保留调音与起音分析结果。本曲录音用到其中 297 个文件。原始素材的许可仅适用于该素材。

## 画面与文字

封面与电影中的 14 幅场景底图使用 OpenAI 图像生成工具创作。原始描述保存在 art 目录同名 TXT 中。dawn 使用 lake 作参考，conduct 使用 band，strings 和双人演奏参考 cello 与封面。bass2 及 duo3 对相应场景做过局部重绘。最终画面以本项目随附的 PNG 为准。

开头和片尾的文字由 lettering.py 在透明画布上排版，使用 Noto Serif SC 与 Georgia。随项目提供排好的透明图层，不分发字体文件。三维飞鸟、光点、涟漪和声部可视化由本项目代码生成。

## 重建与验证

标准工程附带可直接播放的乐器单音。acquire.py 可按 bank.json 从原始项目恢复缺失的样本。inspect_bank.py 与 players.py 作为脚本顺序执行，可在已有录音基础上重新分析选音表。仅重新演奏时无需执行这两步。换版本、换机器和不同的编码器可能使输出字节有差异。音乐起音、图像节奏和轨道对齐由同一份乐谱控制。
