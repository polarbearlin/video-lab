"""《俄乌战争为什么停不下来》分镜表：一份表同时驱动底层视频轨（compose.py）和网页图层（index.html）。

这次没有叙事插画：画面 = 新闻片段 + 原声 + 示意地图 + 网页组件。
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


B = [
    # ===== 钩子 =====
    ((1, 1), (1, 2), ('ground',), ('days', dict(at_b=.15, at_a_key=(1, 2), stamp_at_key=(1, 2), stamp_at_plus=2.2))),
    ((1, 3), (1, 4), ('multi', [['AD_AWANI', 11.0], ['AD_AWANI', 23.0]]), tag('<span class="k">2026.11.10</span>阿布扎比 · 俄美乌三方会谈')),
    bite(1, vertical=True),
    ((1, 5), None, ('clip', 'DRONE', 15.0), tag('空袭后的乌克兰居民楼', pos='bl', small=True)),
    ((1, 6), (1, 8), ('ground',), ('salvo', dict(at_key=(1, 8)))),
    ((1, 9), None, ('clip', 'C22', 0.5), tag('<span class="k">2022.02.24</span>开战', pos='bl')),
    ((1, 10), (1, 11), ('ground',), ('fourcards', dict(at=.9))),
    # ===== 原因一 · 进攻太贵 =====
    ((1, 12), None, ('clip', 'KZ', 22.0), chap('原因一', '战场上，进攻变得太贵')),
    ((1, 13), None, ('clip', 'C22', 22.0), tag('<span class="k">2022</span>乌克兰东部战壕', small=True)),
    ((1, 14), None, ('ground',), ('uamap', dict(front=True, from23=True, occ=True, chip=True, m_at=.3, m_d=1.8))),
    ((1, 15), None, ('clip', 'KZ', 583.0), tag('无人机操作员', pos='bl', small=True)),
    ((1, 16), (1, 17), ('multi', [['KZ', 25.0], ['KZ', 101.0]]), tag('道路上方架起防无人机网', pos='bl', small=True)),
    bite(2),
    ((1, 18), None, ('ground',), ('uamap', dict(front=True, occ=True, kz=True, kz_at=.2, kz_label='杀伤区', cam0=[1300, 640, 1.0], cam1=[1400, 620, 1.7]))),
    ((1, 19), None, ('clip', 'KZ', 178.0), None),
    ((1, 20), None, ('clip', 'C23A', 6.0), tag('<span class="k">2023 夏</span>乌军大反攻 · 乌国防部通报', small=True)),
    ((1, 21), None, ('clip', 'C23F', 36.0), None),
    bite(3),
    ((1, 22), (1, 23), ('ground',), ('uamap', dict(front=True, from23=True, occ=True, chip=True, m_at=.2, m_d=3.0, cam0=[1400, 600, 1.6], cam1=[1440, 610, 2.4], cities=['波克罗夫斯克']))),
    ((1, 24), (1, 25), ('ground',), ('quotecard', dict(text='掌握主动的一方，<br>推进速度在历史上都算极慢', sub='美国战略与国际研究中心（CSIS）'))),
    ((1, 26), (1, 27), ('multi', [['GB_NYP', 26.0], ['GB_NYP', 41.0], ['GB_NYP', 67.0]]), tag('俄军滑翔炸弹袭击后 · 乌克兰', pos='bl', small=True)),
    ((1, 28), None, ('clip', 'REF_EU', 9.6), tag('乌军远程无人机袭击俄南部油库', pos='bl', small=True)),
    ((1, 29), None, ('ground',), ('uamap', dict(front=True, occ=True, kz=True, kz_at=.1, kz_label='杀伤区 · 两侧合计约 50–60 公里', cam0=[1250, 650, 1.05], cam1=[1250, 650, 1.15]))),
    bite(4),
    ((1, 30), (1, 31), ('ground',), ('headline', dict(html='比谁更能<span style="color:#F3B35A">撑</span>的消耗战', center=True))),
    # ===== 原因二 · 普京的账本 =====
    ((2, 1), None, ('ground',), ('chapter', dict(no='原因二', text='普京的账本', solo=True))),
    ((2, 2), None, ('clip', 'REC', 0.5), tag('<span class="k">莫斯科</span>街头征兵广告', pos='bl', small=True)),
    ((2, 3), (2, 4), ('ground',), ('ratio', dict(rows=[['人口', 3.4, 1, '3 倍多'], ['经济', 10, 1, '10 倍以上']], at_key=(2, 4)))),
    ((2, 5), (2, 6), ('ground',), ('budget', dict(at_key=(2, 6)))),
    ((2, 7), None, ('clip', 'REC', 50.0), tag('征兵广告：签合同，高额月薪', pos='bl', small=True)),
    bite(5),
    ((2, 8), (2, 9), ('ground',), ('oil', dict(at_key=(2, 9)))),
    ((2, 10), (2, 11), ('clip', 'TANK', 5.0), tag('俄罗斯“影子船队”油轮', pos='bl', small=True)),
    ((2, 12), (2, 14), ('ground',), ('deficit', dict(at_key=(2, 13)))),
    ((2, 15), (2, 16), ('multi', [['ANNIV2', 7.5], ['ANNIV2', 15.5]]), tag('<span class="k">2026.02.24</span>欧盟委员会主席抵达基辅', small=True)),
    ((2, 17), (2, 18), ('ground',), ('ledger', dict(a=.3, b_key=(2, 18), b_plus=1.4))),
    # ===== 原因三 · 目标没有变 =====
    ((2, 19), None, ('clip', 'PUT', 20.0), chap('原因三', '普京的目标没有变')),
    ((2, 20), None, ('clip', 'PUT', 0.5), None),
    ((2, 21), None, ('clip', 'PUT', 28.0), tag('<span class="k">2024.06.14</span>普京在俄外交部讲话', small=True)),
    ((2, 22), (2, 23), ('ground',), ('uamap', dict(occ=True, front=True, four=True, four_at=[.5, 1.4, 2.4, 3.3], cam0=[1250, 700, 1.25], cam1=[1300, 720, 1.4]))),
    bite(6),
    ((2, 24), (2, 26), ('ground',), ('terms', dict(at=.2))),
    bite(7, vertical=True),
    ((2, 27), None, ('ground',), ('terms', dict(at=0, stamp_at=.9))),
    ((2, 28), (2, 29), ('ground',), ('headline', dict(html='真没接近过吗？', center=True))),
    ((2, 30), (2, 31), ('clip', 'IST_PPN', 2.0), tag('<span class="k">2022.03</span>伊斯坦布尔谈判 · 现场报道', small=True)),
    ((2, 32), (2, 33), ('vframe', 'AK_ELP', 8.0), tag('<span class="k">2025.08.15</span>阿拉斯加 · 特朗普与普京', small=True)),
    ((2, 34), (2, 35), ('ground',), ('talks', dict(at=[.1, .45, .9]))),
    bite(8),
    ((2, 36), (2, 38), ('ground',), ('quotecard', dict(text='只要俄罗斯还相信自己能赢，<br>谈判就很难成功', sub='英国国际战略研究所（IISS）· 2026 年 2 月'))),
    # ===== 原因四 · 谁都输不起 =====
    ((3, 1), None, ('ground',), ('chapter', dict(no='原因四', text='谁都输不起', solo=True))),
    ((3, 2), None, ('clip', 'ANNIV', 30.0), tag('<span class="k">2026.02.24</span>开战四周年 · 基辅', small=True)),
    ((3, 3), (3, 4), ('multi', [['ANNEX', 1.0], ['ANNEX', 26.0]]), tag('<span class="k">2022.09.30</span>普京宣布将四州“并入”俄罗斯', small=True)),
    bite(9),
    ((3, 5), (3, 7), ('multi', [['ANNIV', 7.5], ['ANNIV', 16.0], ['ANNIV', 38.0]]), tag('乌克兰 · 悼念阵亡者', pos='bl', small=True)),
    ((3, 8), (3, 11), ('multi', [['ANNIV2', 22.0], ['ANNIV2', 31.0], ['ANNIV2', 45.0]]), tag('西方：援助给多少？', pos='bl')),
    ((3, 12), (3, 13), ('ground',), ('scale', dict(at_key=(3, 13)))),
    # ===== 结尾 =====
    ((3, 14), (3, 16), ('vframe', 'ZEL_FR', 2.0), tag('泽连斯基：可以考虑沿现有战线停火', small=True)),
    ((3, 17), None, ('clip', 'AD_END', 100.0), tag('克里姆林宫：年底前可能还有新一轮谈判', pos='bl', small=True)),
    ((3, 18), (3, 21), ('multi', [['ZNPP', 11.5], ['ZNPP', 22.5], ['ZNPP', 33.0]]), tag('<span class="k">12/01</span>俄方提议 12/5 起核电站附近局部停火 · 乌方未答应', pos='bl', small=True)),
    ((3, 22), None, ('clip', 'DRONE', 30.0), None),
    ((3, 23), (3, 25), ('ground',), ('sincetl', dict(text='谁先撑不住？', at_key=(3, 25)))),
    ((3, 26), (3, 27), ('ground',), ('uamap', dict(intro=True, occ='grow', front='draw', cap='它会在 2027 年停下来吗？', cap_at=.8))),
    ('end', None, ('ground',), ('endwar', {})),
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
                if k.endswith('_key'):      # 某句开始时的相对秒数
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
