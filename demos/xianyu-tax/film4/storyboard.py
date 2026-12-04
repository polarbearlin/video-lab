"""《闲鱼卖闲置要交税吗》分镜表：一份表同时驱动底层视频轨（compose.py）和网页图层（index.html）。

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


def L(p, i): return (p, i)
def hl(html): return ('headline', dict(html=html, center=True))
def qc(text, sub): return ('quotecard', dict(text=text, sub=sub))
def M(*xs): return ('multi', [list(x) for x in xs])
def C(k, t): return ('clip', k, t)
def doc(img, w, hl, tr, tr_y, src, hl2=None, tr2=None, tr2_y=None, focus=None, focus2=None, tr_x=None):
    d = dict(img=f'assets/{img}', w=w, hl=hl, tr=tr, tr_y=tr_y, src=src, tr_x=tr_x)
    if hl2: d.update(hl2=hl2, tr2=tr2, tr2_y=tr2_y)
    if focus: d['focus'] = focus
    if focus2: d['focus2'] = focus2
    return ('doc', d)
def app(imgs, **kw): return ('appshot', dict(imgs=imgs, **kw))
G = ('ground',)
QA = '来源：国家税务总局 12366 热点问答（新京报转载）2026-12-04'
DETAIL = dict(src='assets/app_detail.png', iw=480, hl=[[18, 420, 444, 84]], hl_at=[.9])
QA1 = [[982, 598, 342, 40], [716, 662, 342, 40]]
QA2 = [[1096, 662, 228, 40], [60, 726, 456, 40]]
QA3 = [[492, 1610, 684, 40]]


B = [
    # ===== 开头 =====
    (L(1, 1), None, M(('P_EFFECT', 40.0), ('XY20', 64.0)), tag('<span class="k">2026.12</span>平台涉税信息报送')),
    (L(1, 2), None, M(('XY26', 34.0), ('XY26', 46.0)), None),
    (L(1, 3), None, M(('XY21', 42.0), ('XY20', 40.0)), tag('闲鱼 · 千岛 · 转转', pos='bl', small=True)),
    (L(1, 4), None, C('APP19', 26.5), tag('个税 App', pos='bl', small=True)),
    (L(1, 5), L(1, 8), G, ('mockstat', {})),
    (L(1, 9), L(1, 10), M(('HQB', 70.0), ('XY26', 24.0)), None),
    (L(1, 11), L(1, 12), G, app([dict(src='assets/app_tax39.png', iw=479, hl=[[10, 755, 460, 60]], hl_at=[.6])], w=440, tag='有人点进申报页：<b>应补税 39 元</b>', tag_at=.9)),
    (L(1, 13), None, M(('XY20', 52.0), ('XY20', 30.0)), hl('先别<span style="color:#F3B35A">自己吓自己</span>')),
    (L(1, 14), None, G, doc('app_official.jpg', 906, [[60, 150, 0, 40]], '国家税务总局 · <b>二手交易个人所得税相关问答</b>', 40, '国家税务总局税费服务平台 2026-12-04', focus=[450, 300])),
    (L(1, 15), L(1, 19), G, ('worries', dict(words=['为什么？', '谁该慌？', '变天了？'], at_keys=[L(1, 16), L(1, 17), L(1, 18)], title='几分钟，把这事儿扒透'))),
    (L(1, 20), L(1, 23), G, doc('doc_gov_rule.png', 2232, [[349, 528, 480, 34]], '<b>国务院令第 810 号</b> · 2025 年 6 月公布', 600, '来源：中国政府网', hl2=[[1510, 1591, 128, 34], [1670, 1591, 128, 34]], tr2='平台要报送经营者的<b>身份信息、收入信息</b>', tr2_y=1660, focus=[590, 540], focus2=[1500, 1600], tr_x=360)),
    (L(1, 24), L(1, 26), G, ('flow', {})),
    bite(1),
    (L(1, 27), None, M(('P_DRAFT', 50.0)), hl('两颗<span style="color:#F3B35A">定心丸</span>')),
    (L(1, 28), L(1, 29), G, app([DETAIL], w=440, tag='这只是<b>平台报送的记录</b>，不是催税账单', tag_at=1.0)),
    (L(1, 30), L(1, 32), M(('XY21', 60.0), ('XY26', 90.0)), qc('平台报送：收入总额 · 退款金额 · 收入净额<br>退了款的订单，不算净收入', '国家税务总局 2025 年第 15 号公告')),
    (L(1, 33), None, G, ('flow', dict(stamp_at=.6))),
    (L(1, 34), L(1, 36), G, ('twoword', dict(a='处理闲置回血', b='变相做生意', at_key=L(1, 36)))),
    # ===== 三类人 =====
    (L(2, 1), L(2, 2), G, doc('doc_sgh_case.png', 2400, [[537, 598, 116, 40], [1337, 598, 116, 40]], '上海税务“申税小微”的案例', 680, '来源：上观新闻转载“申税小微”', focus=[1000, 610], tr_x=500)),
    (L(2, 3), L(2, 4), G, ('threelines', dict(at=[.2, .5, .8], v_delay=.4))),
    (L(2, 5), L(2, 6), M(('TRADEIN', 26.0), ('TRADEIN', 40.0)), tag('<span class="k">第一类</span>普通人折价断舍离')),
    (L(2, 7), L(2, 9), G, ('receipt', dict(item='手机 · 用了两年', buy=6000, sell=2000, calc=['2000 − 6000', '= −4000', '亏了，没有所得'], verdict='不交个税', good=True, b_at=1.4, calc_at=2.6, stamp_at=5.2, tag='上海税务的例子'))),
    (L(2, 10), None, M(('XY20', 30.0)), qc('个人销售自己使用过的物品<br>免征增值税', '《增值税法》第二十四条 · 2026 年 1 月 1 日起施行')),
    (L(2, 11), L(2, 12), G, doc('doc_qa.png', 1360, QA1, '折价出售个人闲置物品，<b>无需缴纳个税</b>', 520, QA, focus=[900, 640], tr_x=330)),
    bite(2),
    (L(2, 13), None, M(('HQB', 26.0), ('HQB', 52.0)), hl('真正要交税的，是<span style="color:#F3B35A">后面这两类</span>')),
    (L(2, 14), None, C('TICKET', 18.5), tag('<span class="k">第二类</span>加价倒手赚差价')),
    (L(2, 15), None, M(('TICKET', 28.0), ('TICKET', 47.0)), None),
    (L(2, 16), L(2, 17), G, ('receipt', dict(item='演唱会门票（举例）', a_head='RECEIPT · 买入', buy=800, sell=1500, calc=['1500 − 800 = 700', '700 × 20%', '= 140 元'], verdict='差价交 20%', b_at=.7, calc_at=1.6, stamp_at=4.0))),
    (L(2, 18), None, G, doc('doc_qa.png', 1360, QA2, '高于原价：按<b>财产转让所得</b>自行申报', 780, QA, focus=[700, 690], tr_x=200)),
    (L(2, 19), None, M(('APP19', 28.0)), hl('而且要<span style="color:#F3B35A">自行申报</span>')),
    (L(2, 20), L(2, 22), M(('HQB', 13.0), ('HQB', 39.5), ('HQB', 82.0)), tag('<span class="k">第三类</span>职业二道贩子')),
    (L(2, 23), None, G, doc('doc_sgh_case.png', 2400, [[681, 1192, 144, 40]], '长期收购手机，<b>简单维修</b>后再卖', 1260, '来源：上观新闻转载“申税小微”', focus=[760, 1210], tr_x=500)),
    (L(2, 24), L(2, 25), M(('REFURB', 92.0), ('REFURB', 112.0), ('REFURB', 130.0)), tag('资料画面：翻新手机', pos='bl', small=True)),
    (L(2, 26), L(2, 27), M(('HQB', 60.0), ('HQB', 90.0)), hl('不办执照、不挂招牌的<br><span style="color:#F3B35A">“隐形门店”</span>')),
    (L(2, 28), L(2, 29), M(('P_EFFECT', 47.0)), qc('按「经营所得」：5% – 35%<br>还可能涉及增值税', '个人所得税法')),
    (L(2, 30), L(2, 31), M(('P_DRAFT', 59.0), ('P_DRAFT', 67.0)), hl('这个空子，<span style="color:#E8341F">被焊死了</span>')),
    # ===== 背后风向 =====
    (L(3, 1), L(3, 2), G, hl('跟我<span style="color:#F3B35A">没关系</span>了吧？')),
    (L(3, 3), L(3, 5), M(('P_EFFECT', 23.0), ('P_EFFECT', 31.0)), hl('背后的<span style="color:#F3B35A">风向</span>')),
    (L(3, 6), L(3, 7), G, ('counter', dict(value=1962, unit=' 万', sub='2025 年在闲鱼发布技能服务的卖家（研究数据，据 36 氪等报道）'))),
    (L(3, 8), None, M(('XY20', 76.0), ('XY20', 88.0)), tag('设计 · 咨询 · 翻译 · 代购', pos='bl', small=True)),
    bite(3),
    (L(3, 9), L(3, 11), G, ('balance', dict(at=99, text='一边照章纳税，一边没人盯着'))),
    (L(3, 12), None, M(('P_DRAFT', 50.0), ('P_DRAFT', 59.0)), None),
    (L(3, 13), None, G, ('balance', dict(at=.2))),
    bite(4),
    (L(3, 14), None, M(('P_EFFECT', 39.0), ('P_EFFECT', 55.0)), tag('只要走平台、留流水，<b>全是明账</b>', pos='bl')),
    # ===== 四条建议 =====
    (L(3, 15), L(3, 16), G, hl('四条<span style="color:#F3B35A">实操建议</span>')),
    (L(3, 17), L(3, 18), G, ('tip', dict(no=1, title='既做小生意，又卖过闲置？<br>去 App 里手动剔除', sub='把卖个人闲置的那几笔，取消勾选'))),
    (L(3, 19), L(3, 20), G, app([DETAIL], w=440, tag='平台销售货物收入 → 收入报送明细', tag_at=.4, note='截图来源：腾讯财经报道（示意）')),
    (L(3, 21), L(3, 22), G, app([dict(src='assets/app_detail.png', iw=480, hl=[], tick=[45, 462, 44], tick_at=1.0)], w=440, tag='取消勾选：<b>不按经营所得申报</b>', tag_at=1.4, note='示意图 · 截图来源：腾讯财经报道')),
    (L(3, 23), None, G, ('tip', dict(no=2, title='买大件的凭证<br>千万别删', sub='订单截图 · 付款记录 · 电子发票'))),
    (L(3, 24), L(3, 25), M(('TRADEIN', 32.0), ('HQB', 100.0)), None),
    (L(3, 26), L(3, 27), G, app([dict(src='assets/app_cost780.jpg', iw=484, hl=[], hl_at=[])], w=440, tag='凭证在手：成本填上，<b>应纳税所得额变 0</b>', tag_at=.8)),
    (L(3, 28), None, G, ('tip', dict(no=3, title='别被流水总额吓懵<br>盯紧「收入净额」', sub='保留退款记录，按实际交易凭证核对'))),
    (L(3, 29), L(3, 30), M(('XY21', 60.0), ('XY21', 75.0)), None),
    (L(3, 31), L(3, 32), G, ('tip', dict(no=4, title='想靠线上副业长久赚钱<br>早点把合规账算进去', sub='把可能的税费成本，算进你的报价'))),
    (L(3, 33), None, M(('XY20', 40.0), ('P_EFFECT', 31.0)), None),
    # ===== 结尾 =====
    (L(3, 34), L(3, 35), G, ('threelines', dict(at=[.1, .3, .5], v_delay=.2, title='一句话：对号入座'))),
    (L(3, 36), L(3, 38), M(('P_EFFECT', 70.0), ('P_EFFECT', 60.0)), hl('灰色的红利<span style="color:#F3B35A">终有尽头</span>')),
    (L(3, 39), None, M(('XY20', 52.0), ('XY26', 22.0)), None),
    (L(3, 40), L(3, 41), G, ('mockstat', {})),
    ('end', None, G, ('endxy', {})),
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
