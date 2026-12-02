"""《巴菲特走了》分镜表：一份表同时驱动底层视频轨（compose.py）和网页图层（index.html）。

画面 = 新闻片段 + 巴菲特本人原声 + 网页组件（财富曲线、报价、菜单、赌约等）。
每条：(起点, 终点, 底层, 图层)
  起点 / 终点：(份, 句) 旁白句、('bite', n) 第 n 段原声、'end' 片尾；终点那句也包含在内。
  底层：('clip', 素材键, 入点) 16:9 新闻片段 / ('vframe', 素材键, 入点) 竖版素材装竖卡 / ('ground',) 纯底纹
  图层：(组件名, {参数})；参数里 at_key=(份, 句) 会换算成“这句开始时”的相对秒数。
用法：python3 storyboard.py → storyboard.json
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'film'))
import full as F

SPAN, nb = {}, 0
for n, pc in enumerate(F.PIECES):
    stop = F.PIECES[n + 1][4] if n + 1 < len(F.PIECES) else F.END_START
    if pc[0] == 'bite':
        nb += 1; SPAN[('bite', nb)] = (pc[4], stop); continue
    _, p, a, b, st = pc
    idx = [i for i in F.IDX[p] if a - 1e-6 <= F.line(p, i)['start'] < b]
    anchors = [st] + [F.g(p, F.line(p, i)['start']) for i in idx[1:]] + [stop]
    for j, i in enumerate(idx):
        SPAN[(p, i)] = (anchors[j], anchors[j + 1])
SPAN['end'] = (F.END_START, F.TOTAL)
BITE = [pc for pc in F.PIECES if pc[0] == 'bite']


def span(k0, k1=None):
    return SPAN[k0][0], SPAN[k1 or k0][1]


def tag(html, pos='tl', small=False): return ('tag', dict(html=html, pos=pos, small=small))
def bite(n, vertical=False):
    pc = BITE[n - 1]
    return (('bite', n), None, ('vframe' if vertical else 'clip', pc[1], pc[2]), tag(f'<span class="k">原声</span>{pc[7]}', small=True))
def chap(no, text): return ('chapter', dict(no=no, text=text))


def L(i): return (1, i)
def hl(html): return ('headline', dict(html=html, center=True))
def qc(text, sub): return ('quotecard', dict(text=text, sub=sub))


B = [
    (L(1), None, ('ground',), hl('三四十岁，<span style="color:#F3B35A">还没暴富</span>？')),
    (L(2), L(3), ('ground',), ('wealth', dict(hl_at_key=L(3), hl_at_plus=1.0, d=2.6))),
    (L(4), None, ('clip', 'D_EU', 23.0), tag('<span class="k">2026.12.01</span>巴菲特在奥马哈去世，96 岁')),
    (L(5), L(6), ('ground',), qc('“等我死了，<br>伯克希尔的股价大概会涨。”', '巴菲特 · 2017 年')),
    (L(7), None, ('ground',), hl('第二天盘前：<span style="color:#E8341F">不涨反跌</span>')),
    (L(8), L(9), ('multi', [['D_EU', 70.0], ['D_ACM', 10.5]]), None),
    (L(10), None, ('clip', 'D_ACM', 62.0), None),
    bite(1),
    (L(11), L(12), ('ground',), ('worries', dict(words=['怕套牢', '更怕踏空'], at_keys=[L(11), L(12)], title='人到中年，最怕两件事'))),
    (L(13), None, ('multi', [['D_BZ', 29.5], ['HBO', 3522.0]]), None),
    (L(14), None, ('multi', [['HBO', 562.0], ['HBO', 642.0]]), tag('少年巴菲特（资料画面）', pos='bl', small=True)),
    (L(15), L(20), ('ground',), ('stock11', dict(at_keys=[L(15), L(16), L(17), L(18)]))),
    (L(21), L(23), ('ground',), ('taxform', dict(at_key=L(22), at_plus=1.0))),
    (L(24), None, ('multi', [['D_EU', 22.0], ['HBO', 2322.0]]), None),
    (L(25), None, ('ground',), ('missed', dict(at=[.2, .9, 2.4]))),
    (L(26), L(27), ('ground',), qc('只做自己看得懂的事，<br>看不懂的，再热也不碰。', '巴菲特的能力圈')),
    (L(28), L(30), ('ground',), ('worries', dict(words=['赌气'], at=[.3], title='三四十岁最贵的坑'))),
    (L(31), None, ('ground',), hl('一笔最贵的<span style="color:#F3B35A">“情绪税”</span>')),
    (L(32), L(33), ('clip', 'TRIB', 37.0), tag('<span class="k">1962</span>一家快关门的纺织厂 · 伯克希尔·哈撒韦', small=True)),
    (L(34), L(36), ('ground',), ('twoprice', dict(at_key=L(35), stamp_at_key=L(36)))),
    (L(37), L(38), ('ground',), ('counter', dict(value=2000, unit=' 亿美元', sub='这口气的代价（巴菲特自己估算）'))),
    (L(39), L(41), ('ground',), ('cigar', dict(at=99))),
    (L(42), None, ('clip', 'HBO', 1562.0), tag('查理·芒格', pos='bl', small=True)),
    (L(43), L(44), ('ground',), ('cigar', dict(at=.1))),
    (L(45), L(46), ('ground',), ('counter', dict(value=2500, unit=' 万美元', sub='1972 · 买下喜诗糖果，后来赚回几十亿美元'))),
    (L(47), None, ('multi', [['HBO', 3442.0], ['D_EU', 57.0]]), tag('可口可乐 · 苹果', pos='bl', small=True)),
    (L(48), None, ('ground',), hl('选对路，比<span style="color:#F3B35A">硬扛</span>重要')),
    (L(49), L(50), ('ground',), ('worries', dict(words=['怕犯错', '被面子绑架'], at_keys=[L(49), L(50)], title='中年的两个陷阱'))),
    (L(51), L(53), ('multi', [['D_ACM', 30.0], ['HBO', 4442.0]]), tag('<span class="k">1993</span>用伯克希尔股票买下德克斯特鞋业', small=True)),
    (L(54), L(55), ('ground',), qc('“这是我做过<br>最糟糕的一笔交易。”', '巴菲特谈德克斯特鞋业')),
    (L(56), None, ('ground',), hl('钱亏了可以认，<span style="color:#F3B35A">底线不能丢</span>')),
    (L(57), L(60), ('multi', [['SAL_HBO', 196.0], ['SAL_HBO', 312.0], ['SAL_HBO', 330.0]]), tag('<span class="k">1991.09.04</span>美国国会听证 · 所罗门兄弟丑闻', small=True)),
    bite(2),
    (L(61), None, ('ground',), hl('名声，永远比钱<span style="color:#F3B35A">难赚</span>')),
    (L(62), L(63), ('ground',), hl('面子？')),
    (L(64), L(65), ('clip', 'OMAHA', 16.0), tag('<span class="k">1958</span>奥马哈的老房子 · 31500 美元', small=True)),
    bite(3),
    (L(66), None, ('multi', [['HBO', 197.0], ['HBO', 207.0]]), tag('每天开车上班，顺路麦当劳', pos='bl', small=True)),
    (L(67), None, ('ground',), ('mcd', dict(at=.6))),
    bite(4),
    (L(68), L(69), ('ground',), ('coke', dict(at_key=L(69)))),
    (L(70), L(72), ('ground',), ('cert', dict(at_key=L(72)))),
    bite(5),
    (L(73), None, ('clip', 'D_ACM', 50.0), None),
    bite(6),
    (L(74), L(75), ('ground',), hl('普通人，<span style="color:#F3B35A">还有机会吗</span>？')),
    (L(76), L(80), ('ground',), ('bet', dict(d=2.0))),
    (L(81), L(82), ('multi', [['D_EU', 76.0], ['HBO', 3962.0]]), tag('伯克希尔股东大会', pos='bl', small=True)),
    (L(83), L(84), ('ground',), ('counter', dict(value=99, unit='%', sub='承诺捐出的财富'))),
    (L(85), L(86), ('ground',), ('handover', dict(a=.3, b_key=L(86)))),
    (L(87), L(88), ('ground',), qc('别人贪婪的时候恐惧，<br>别人恐惧的时候贪婪。', '巴菲特')),
    (L(89), None, ('ground',), qc('只有退潮的时候，<br>才知道谁在裸泳。', '巴菲特')),
    (L(90), L(91), ('multi', [['D_EU', 0.5], ['HBO', 3522.0], ['TRIB', 1.0]]), None),
    (L(92), L(94), ('ground',), ('life', dict(text='慢慢变富', sub='时间是最好的朋友', at_key=L(94)))),
    ('end', None, ('ground',), ('endbf', {})),
]


def build():
    out, prev = [], 0.0
    for k0, k1, bg, ov in B:
        a, b = span(k0, k1)
        assert abs(a - prev) < 0.02, (k0, a, prev)
        o = None
        if ov:
            name, kw = ov
            kw = dict(kw)
            for k in list(kw):
                if k.endswith('_keys'):     # 一组句子开始时的相对秒数
                    kw[k[:-5]] = [round(max(0.2, SPAN[x][0] - a + .8), 3) for x in kw.pop(k)]
                elif k.endswith('_key'):      # 某句开始时的相对秒数
                    base = k[:-4]
                    kw[base] = round(SPAN[kw.pop(k)][0] - a + kw.pop(base + '_plus', 0), 3)
            o = [name, kw]
        out.append(dict(a=round(a, 3), b=round(b, 3), bg=list(bg), ov=o, label=False))
        prev = b
    assert abs(prev - F.TOTAL) < 0.02, (prev, F.TOTAL)
    cuts = [round(x['a'], 3) for x in out[1:]]
    for x in out:      # 一句里多画面：内部切点也要漏光
        if x['bg'][0] == 'multi':
            n = len(x['bg'][1]); cuts += [round(x['a'] + (x['b'] - x['a']) * k / n, 3) for k in range(1, n)]
    cuts.sort()
    json.dump(dict(dur=round(F.TOTAL, 3), shots=out, cuts=cuts), open(os.path.join(HERE, 'storyboard.json'), 'w'), ensure_ascii=False, indent=0)
    d = [x['b'] - x['a'] for x in out]
    print('shots', len(out), 'cuts', len(cuts), 'dur', round(F.TOTAL, 2), 'cuts/min', round(len(cuts) / F.TOTAL * 60, 1), 'longest', round(max(d), 2))


if __name__ == '__main__':
    build()
