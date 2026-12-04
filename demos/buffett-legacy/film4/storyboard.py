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
SPAN['cold'] = (0.0, F.COLD)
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
def M(*xs): return ('multi', [list(x) for x in xs])
def H(*ts): return M(*[('HBO', t) for t in ts])
def doc(img, hl, tr, tr_y, src, hl2=None, tr2=None, tr2_y=None, focus=None, focus2=None, tr_x=None):
    d = dict(img=f'assets/{img}', w=1500, hl=hl, tr=tr, tr_y=tr_y, src=src, tr_x=tr_x)
    if hl2: d.update(hl2=hl2, tr2=tr2, tr2_y=tr2_y)
    if focus: d['focus'] = focus
    if focus2: d['focus2'] = focus2
    return ('doc', d)
SRC14 = '来源：伯克希尔 2014 年致股东信'


B = [
    ('cold', None, M(('D_EU', 0.0)), tag('<span class="k">股东大会</span>巴菲特登场')),
    (L(1), None, H(3990.0, 3984.0), hl('三四十岁，<span style="color:#F3B35A">还没暴富</span>？')),
    (L(2), L(3), ('ground',), ('wealth', dict(hl_at_key=L(3), hl_at_plus=1.0, d=2.6))),
    (L(4), None, M(('D_EU', 23.0), ('D_ACM', 61.0)), tag('<span class="k">2026.12.01</span>巴菲特在奥马哈去世，96 岁')),
    (L(5), L(6), M(('D_ACM', 10.5), ('D_BZ', 7.5)), qc('“等我死了，<br>伯克希尔的股价大概会涨。”', '巴菲特 · 2017 年')),
    (L(7), None, ('ground',), hl('第二天盘前：<span style="color:#E8341F">不涨反跌</span>')),
    (L(8), L(9), M(('D_EU', 70.0), ('HBO', 4000.0), ('D_ACM', 50.0)), None),
    (L(10), None, ('clip', 'D_ACM', 62.0), None),
    bite(1),
    (L(11), L(12), M(('D_BZ', 29.5), ('D_BZ', 44.0)), ('worries', dict(words=['怕套牢', '更怕踏空'], at_keys=[L(11), L(12)], title='人到中年，最怕两件事'))),
    (L(13), None, M(('D_BZ', 44.0), ('D_BZ', 29.5)), None),
    (L(14), None, H(576.7, 583.0), tag('<span class="k">1930</span>生于奥马哈 · 家庭老照片', pos='bl', small=True)),
    (L(15), None, H(370.0, 377.0), tag('11 岁 · 和姐姐买了 3 股', pos='bl', small=True)),
    (L(16), L(18), ('ground',), ('stock11', dict(at_keys=[L(17), L(18)]))),
    (L(19), L(20), H(590.0, 1505.0), qc('别老盯着买入价，<br>也别急着落袋为安。', '巴菲特的第一课')),
    (L(21), None, H(392.0, 396.0), tag('<span class="k">13 岁</span>送报纸', pos='bl', small=True)),
    (L(22), L(23), ('ground',), ('taxform', dict(at=.9))),
    (L(24), None, M(('D_ACM', 4.6), ('HBO', 1512.0)), None),
    (L(25), None, ('ground',), ('missed', dict(at=[.2, .9, 2.4]))),
    (L(26), L(27), H(1503.0, 1512.0, 1520.0), qc('只做自己看得懂的事，<br>看不懂的，再热也不碰。', '巴菲特的能力圈')),
    (L(28), L(30), H(2094.0, 2100.0, 1516.0), ('worries', dict(words=['赌气'], at=[.3], title='三四十岁最贵的坑'))),
    (L(31), None, H(2056.0), hl('一笔最贵的<span style="color:#F3B35A">“情绪税”</span>')),
    (L(32), L(33), H(2045.0, 2056.0), tag('<span class="k">1962</span>一家快关门的纺织厂 · 伯克希尔·哈撒韦', small=True)),
    (L(34), L(35), ('ground',), doc('ltr2014_p23.png', [[758, 329, 235, 26]], '以 <b>11.375 美元</b>一股回购', 380, SRC14, hl2=[[767, 495, 339, 26]], tr2='比口头答应的<b>少了八分之一个点</b>', tr2_y=545, focus=[875, 340], focus2=[935, 508], tr_x=560)),
    (L(36), None, ('ground',), ('twoprice', dict(at=.3, stamp_at=1.1))),
    bite(2),
    (L(37), L(38), H(2067.0, 2047.0, 2058.0), ('counter', dict(value=2000, unit=' 亿美元', sub='这口气的代价（巴菲特自己估算）'))),
    (L(39), L(40), H(1618.0, 1624.0), tag('“捡烟蒂”：再吸最后一口', pos='bl')),
    (L(41), None, M(('D_BZ', 29.5), ('HBO', 1628.0)), None),
    (L(42), None, H(2347.0), tag('查理·芒格', pos='bl', small=True)),
    (L(43), L(44), ('ground',), ('cigar', dict(at=.1))),
    bite(3),
    (L(45), L(46), H(2385.0, 2362.0), ('counter', dict(value=2500, unit=' 万美元', sub='1972 · 买下喜诗糖果，后来赚回几十亿美元'))),
    (L(47), None, M(('HBO', 3446.3), ('HBO', 3447.8), ('D_EU', 57.0)), tag('可口可乐 · 苹果', pos='bl', small=True)),
    (L(48), None, ('ground',), ('empire', {})),
    (L(49), L(50), H(1500.0, 1508.0), ('worries', dict(words=['怕犯错', '被面子绑架'], at_keys=[L(49), L(50)], title='中年的两个陷阱'))),
    (L(51), L(53), M(('D_ACM', 30.0), ('HBO', 4442.0)), tag('<span class="k">1993</span>用伯克希尔股票买下德克斯特鞋业', small=True)),
    (L(54), L(55), ('ground',), doc('ltr2014_p26.png', [[1074, 985, 253, 26], [172, 1013, 138, 26]], '“最糟糕的一笔，是<b>德克斯特鞋业</b>。”', 1060, SRC14, focus=[760, 1000], tr_x=360)),
    (L(56), None, ('ground',), hl('钱亏了可以认，<span style="color:#F3B35A">底线不能丢</span>')),
    (L(57), L(60), M(('SAL_HBO', 197.0), ('SAL_HBO', 312.0), ('SAL_HBO', 205.0)), tag('<span class="k">1991.09.04</span>美国国会听证 · 所罗门兄弟丑闻', small=True)),
    bite(4),
    (L(61), None, H(3682.0), hl('名声，永远比钱<span style="color:#F3B35A">难赚</span>')),
    (L(62), L(63), ('ground',), hl('面子？')),
    (L(64), L(65), M(('OMAHA', 16.0), ('OMAHA', 20.0)), tag('<span class="k">1958</span>奥马哈的老房子 · 31500 美元', small=True)),
    bite(5),
    (L(66), None, H(197.0, 207.0), tag('每天开车上班，顺路麦当劳', pos='bl', small=True)),
    (L(67), None, ('ground',), ('mcd', dict(at=.6))),
    bite(6),
    (L(68), None, H(3448.0), tag('每天 5 罐可乐', pos='bl', small=True)),
    (L(69), None, ('ground',), ('coke', dict(at=.5))),
    (L(70), None, H(1320.0, 1332.0), tag('戴尔·卡耐基演讲课 · 当年的报纸广告', pos='bl', small=True)),
    (L(71), None, H(1337.0, 1343.0), None),
    (L(72), None, ('ground',), ('cert', dict(at=.4))),
    bite(7),
    (L(73), None, H(4035.0, 4029.0), None),
    bite(8),
    (L(74), L(75), H(3985.0, 3995.0), hl('普通人，<span style="color:#F3B35A">还有机会吗</span>？')),
    (L(76), L(78), ('ground',), doc('ltr2017_p11.png', [[158, 687, 1190, 28]], '十年累计：指数基金 <b>+125.8%</b>，基金组合平均约 <b>+36%</b>', 740, '来源：伯克希尔 2017 年致股东信', focus=[750, 700], tr_x=170)),
    (L(79), L(80), ('ground',), ('bet', dict(d=1.4))),
    (L(81), L(82), M(('D_EU', 76.0), ('HBO', 3990.0)), tag('伯克希尔股东大会', pos='bl', small=True)),
    (L(83), L(84), H(4665.0, 4620.0), ('counter', dict(value=99, unit='%', sub='承诺捐出的财富'))),
    (L(85), L(86), ('ground',), ('handover', dict(a=.3, b_key=L(86)))),
    (L(87), L(88), H(3984.0, 4005.0), qc('别人贪婪的时候恐惧，<br>别人恐惧的时候贪婪。', '巴菲特')),
    (L(89), None, M(('D_BZ', 0.5)), qc('只有退潮的时候，<br>才知道谁在裸泳。', '巴菲特')),
    (L(90), L(91), M(('D_EU', 0.5), ('HBO', 4035.0), ('TRIB', 1.0)), None),
    (L(92), L(94), ('ground',), ('life', dict(text='慢慢变富', sub='时间是最好的朋友', at_key=L(93)))),
    ('end', None, ('ground',), ('endbf', {})),
]
DIM = {'headline', 'quotecard', 'worries', 'counter'}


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
        out.append(dict(a=round(a, 3), b=round(b, 3), bg=list(bg), ov=o, label=False, dim=bool(o) and bg[0] != 'ground' and o[0] in DIM))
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
