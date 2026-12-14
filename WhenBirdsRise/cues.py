"""A listening guide derived from the same clock as the recording."""
from conductor import BUILD, PLAN, SR, Time
import csv, json
from pathlib import Path

GUIDE=[
 ('单簧管 · 长笛','单簧管从 B 跳到上方的 G。等它把五个音吹完，长笛才在高八度回答。'),
 ('木管 · 竖琴','竖琴沿着和弦往上走，小提琴拨出短音，两支木管互相接句。'),
 ('大提琴 · 低音提琴','旋律沉到大提琴，低音提琴撑起它。听木管如何在换弓的空当里说话。'),
 ('框鼓 · 沙锤 · 钟琴','鼓先落脚，沙锤随后进来。钟琴点出第一道亮光。'),
 ('木管 · 弦乐 · 框鼓','默念“一二三、一二、一二”。每件乐器只走一小段，接在一起就飞快了。'),
 ('圆号 · 小提琴','圆号把呼吸拉长，四小节后，小提琴接走这段新旋律。'),
 ('弦乐 · 圆号 · 竖琴','小提琴向上展开，竖琴还在下面流动，圆号在另一头把长句托住。'),
 ('大提琴 · 独奏小提琴','鼓退出，B 降低了半音。独奏小提琴从低音的余韵里走出来。'),
 ('中提琴 · 单簧管 · 长笛','三个声部轮流把节拍拼齐。临近下一个强拍，大家一起停了一口气。'),
 ('小提琴 · 圆号 · 木管','小提琴和圆号带着两条旋律同时冲出来，第一声呼唤穿过合奏。'),
 ('弦乐 · 铜管 · 打击乐','和声绕过降 E 和 F 再回到 G，钟琴把最高的那道弧线点亮。'),
 ('弦乐 · 竖琴 · 木管','鼓和镲留下最后一下，节拍逐渐放宽，各声部依次收住。'),
 ('单簧管 · 长笛 · 竖琴 · 钟琴','开头的五个音又回来了。这回才过了三个八分音符，长笛就加入了。竖琴和钟琴以两个相隔八度的 G 收尾。'),
]
METER={6:'3/4',7:'7/8',8:'4/4'}

def stamp(t,precision=False):
    n=round(t*1000) if precision else round(t)*1000
    code=f'{n//60000:02}:{n//1000%60:02}'
    return code+(f'.{n%1000:03}' if precision else '')
def sections():
    c=Time()
    assert len(PLAN)==len(GUIDE)
    for i,((b,name,m,*_), (lead,idea)) in enumerate(zip(PLAN,GUIDE)):
        last=PLAN[i+1][0] if i+1<len(PLAN) else len(c.sign)
        t=c.time(b);end=c.time(last) if last<len(c.sign) else c.total
        yield dict(name=name,bar=b+1,last=last,t=t,end=end,signature=METER[m],lead=lead,idea=idea)
def save(folder=BUILD/'delivery'):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    lines=['# 群鸟起飞时','','*When the Birds Rise*　·　Codex 原创器乐曲　·　3 分 55 秒','',
        '我想写下这样一刻。你在山谷里唱出第一句，等了一会儿，听见有人在很远的地方接着唱。走到最后，你们已经可以在同一次呼吸里起唱。','',
        '如果只挑两个地方对照着听，试试开头和 **03:31**。留意那支长笛这次等了多久。','',
        '## 跟着声部听','','| 进入 | 段落 | 这一刻 |','|---|---|---|']
    with (folder/'cues.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f);out.writerow(['序号','段落','开始时间','结束时间','首拍采样点(0起)','最近帧(60 fps，0起)','首小节','末小节','拍号','乐器','合奏提示'])
        for i,s in enumerate(sections(),1):
            t=s['t']
            out.writerow([i,s['name'],stamp(t,True),stamp(s['end'],True),round(t*SR),round(t*60),s['bar'],s['last'],s['signature'],s['lead'],s['idea']])
            lines.append(f"| {stamp(t if i>1 else 0)} | {s['name']} | {s['idea']} |")
    lines+=['','## 录音与分轨','',
        '本曲从逐音乐谱开始编写，用木管、弦乐、圆号、竖琴及打击乐单音采样进行数字演奏。演奏中的速度、力度、换气和弓法由乐谱与演奏程序控制。','',
        '剪辑使用 48 kHz、24 位立体声 WAV。15 条乐器分轨已包含声像和母带增益，第 16 条是共用的音乐厅混响。从零点对齐，所有轨道维持 0 dB、立体声原位，关闭额外归一化和效果即可还原母带。单听乐器时，可关掉这条共用混响，以免听见其他声部的回声。','',
        'MIDI 提供速度、拍号和实际音高，通用音源的音色和奏法会有差别。逐音表中第一小节为 1，JSON 的 b 从 0 算起。打击乐的 MIDI 编号用于触发奏法。换段表中的时间是小节首拍，实际演奏的起音有细微提前和延后。','',
        '乐器采样由 Versilian Studios 的 [VSCO 2 Community Edition](https://versilian-studios.com/vsco-community/) 和 [VCSL](https://versilian-studios.com/vcsl/) 提供，依 CC0 使用。']
    (folder/'notes.md').write_text('\n'.join(lines)+'\n','utf8')
if __name__=='__main__':save()
