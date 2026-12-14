# 音乐会 · Code in Concert

如果能借来一双手，我想弹出一个问题。等到第二首，我想听见有人回答。

两首用代码写成的器乐曲。这里可以读逐音乐谱，拆开声部听，也能从乐器单音重新演奏。

[在 B 站听《借来的手》](https://www.bilibili.com/video/BV1TnCXzQExv/)　·　[在 B 站听《群鸟起飞时》](https://www.bilibili.com/video/BV1ypCXzJE2v/)　·　[下载离线合奏厅和分曲源码包](https://github.com/liuliuliu-a11y/code-in-concert/releases/tag/v1.0.0)

[下载完整源码与素材](https://github.com/liuliuliu-a11y/code-in-concert/archive/refs/heads/main.zip)　·　[钢琴重建步骤](BorrowedHands/README.md)　·　[合奏厅与 MV 重建步骤](WhenBirdsRise/README.md)

解压后，在任意一首的目录里双击 **run.cmd** 即可重建。初次运行需要联网安装依赖，乐器录音和图像已包含在这个仓库中。

## 01　借来的手 · Borrowed Hands

[钢琴独奏](BorrowedHands/)　·　2′53″　·　6/8 拍　·　58 小节　·　594 次触键

[![在 B 站播放《借来的手》](BorrowedHands/assets/portrait.png)](https://www.bilibili.com/video/BV1TnCXzQExv/)

开头那五个音停在回家的前一步。到 01:40，原来那个 F 升高了半音。再听 02:26，同一个问题落到左手。

[乐谱源码](BorrowedHands/score.py)　·　[双手 MIDI](BorrowedHands/score/BorrowedHands.mid)　·　[指法、踏板和时间表](BorrowedHands/score/performance.json)　·　[运行说明](BorrowedHands/README.md)

## 02　群鸟起飞时 · When the Birds Rise

[室内乐合奏](WhenBirdsRise/)　·　3′55″　·　15 个演奏声部　·　98 小节　·　3,247 个音符与击奏事件

[![在 B 站播放《群鸟起飞时》](WhenBirdsRise/score/concert.jpg)](https://www.bilibili.com/video/BV1ypCXzJE2v/)

一支单簧管发出第一声。长笛在山谷另一头回应。到 02:45，开头的呼唤和圆号的长句一起舒展开。最后一次，长笛没有等到单簧管吹完。

[配器与旋律](WhenBirdsRise/music.py)　·　[分轨 MIDI](WhenBirdsRise/score/Birds.mid)　·　[逐音表](WhenBirdsRise/score/events.csv)　·　[段落索引](WhenBirdsRise/score/cues.csv)　·　[演奏笔记](WhenBirdsRise/score/notes.md)

[下载离线合奏厅](https://github.com/liuliuliu-a11y/code-in-concert/releases/download/v1.0.0/Listening-Room.zip)，完整解压后打开 `合奏厅.html`。点「群鸟起飞」，把小提琴和圆号分别切到独奏，听两支主题如何叠在一起。也可以从[合奏厅源码](WhenBirdsRise/desk.js)重建，打开 `build/delivery/listening/合奏厅.html` 即可播放 16 条无损分轨。

## 演奏与素材

乐谱、演奏程序和影像由 Codex 根据创作委托编写，配图通过 OpenAI 图像工具生成，乐器声音来自单音采样的数字演奏。MIDI 文件可用于研读或改编，在通用播放器里会听到该播放器自带的音色。

第一首钢琴采样为 Alexander Holm 的 [Salamander Grand Piano V3](https://sfzinstruments.github.io/pianos/salamander/)，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 使用，截短、淡出并转为 FLAC，详见[钢琴采样说明](BorrowedHands/CREDITS.md)。第二首单音采样选自 Versilian Studios 的 [VSCO 2 CE](https://versilian-studios.com/vsco-community/) 和 [VCSL](https://versilian-studios.com/vcsl/)，按 CC0 使用。以上许可分别适用于对应的原始采样。
