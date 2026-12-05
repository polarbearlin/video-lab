"""《国考七年首次降温》分镜表：一份表同时驱动底层视频轨（compose.py）和网页图层（index.html）。

画面 = 考场 / 培训 / 备考实拍 + 新闻原声 + 网页组件（趋势柱、比值、漏斗、案卷、年龄轴等）。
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
G = ('ground',)
XH = '来源：新华社 2026-11-29'
GM = '来源：光明网 2026-11-29'
GM2 = '来源：光明网 2026-11-30'
CC = '来源：央视新闻 2026-11-30'
GJ = '来源：国家公务员局 2027 年度考录专题网站'
def D(img, w, hl, tr, tr_y, src, **kw): return ('doc', dict(img=f'assets/{img}', w=w, hl=hl, tr=tr, tr_y=tr_y, src=src, **kw))
O = '<span style="color:#F3B35A">'
R = '<span style="color:#E8341F">'
E_ = '</span>'

B = [
    # ===== 开头：钩子 =====
    (L(1, 1), None, M(('KUN', 0.5), ('GZU', 1.0)), tag('<span class="k">2027 国考</span>过审 345 万 · 七年来首次下降')),
    (L(1, 2), None, M(('ZHANG', 1.0), ('JIMU', 4.0)), hl(f'年轻人{O}想通了{E_}？')),
    (L(1, 3), None, M(('JIMU', 0.2), ('KUN', 4.0)), tag('2026.11.29 · 国考笔试', pos='bl', small=True)),
    (L(1, 4), None, M(('GZU', 21.0), ('ZHANG', 16.0)), hl(f'“降温”？{O}高兴早了{E_}')),
    (L(1, 5), None, G, ('onevs', dict(title='吉林延边 · 一个一线基层岗', a='只招 <b>1</b> 人', n=650, count=6000, unit='多人过审'))),
    bite(1, vertical=True),
    (L(1, 6), L(1, 7), G, ('ratio2', dict(title='参考人数 : 招录人数', la='2026 年度', a='74:1', lb='2027 年度', b='76:1', note='不降反升', src=CC, at=5.3))),
    (L(1, 8), None, M(('KUN', 6.0), ('GZU', 26.0)), hl(f'人少了，考场{R}反而更挤{E_}？')),
    (L(1, 9), None, M(('JIMU', 6.0), ('ZHANG', 11.0), ('BKH', 70.0)), tag('把<b>招录名额</b>和<b>考场出勤</b>合在一起算')),
    # ===== 算账 =====
    (L(1, 10), None, G, ('trend', dict(title='国考过审人数（万 · 按招考年度）', src='来源：新华社、光明网等历年公开报道', stamp='七年首降',
        data=[['2019', 137.9], ['2020', 143.7], ['2021', 157.6], ['2022', 212.3], ['2023', 259.8], ['2024', 303.3], ['2025', 341.6], ['2026', 371.8], ['2027', 345]]))),
    (L(1, 11), None, G, D('x_plan.png', 2400, [[396, 600, 560, 36]], '一共招 <b>3.57 万</b>，比上年少约 2400 人', 680, XH, focus=[676, 618], tr_x=300)),
    (L(1, 12), None, M(('GZU', 11.0)), hl(f'连续{O}第二年{E_}缩招')),
    (L(1, 13), L(1, 14), G, ('fraction', dict(title='平均过审比：过审人数 ÷ 招录名额', cols=[['2026 年度', '371.8万', '3.81万', '98:1'], ['2027 年度', '345万', '3.57万', '97:1']], at=4.0))),
    (L(1, 15), None, M(('KUN', 2.0), ('JIMU', 2.0)), hl(f'更说明问题的：{O}出勤率{E_}')),
    (L(1, 16), L(1, 17), G, D('g_2704.png', 2400, [[226, 503, 164, 40]], '全国 <b>248 个城市</b>开考', 580, GM, focus=[308, 523], tr_x=60,
        hl2=[[828, 503, 301, 40]], tr2='实际参考 <b>270.4 万人</b>', tr2_y=580, tr2_x=760, focus2=[978, 523])),
    (L(1, 18), L(1, 19), G, ('gauge', {'title': '缴费确认考生的参考率', 'sub': '去年 87.4% → 今年 <b>88.6%</b>', 'src': CC, 'from': 87.4, 'to': 88.6, 'at': 1.4})),
    bite(2),
    (L(1, 20), None, G, D('x_top.png', 2400, [[977, 600, 272, 36]], '前十热门岗，<b>都已突破 3400 人</b>', 680, XH, focus=[1113, 618], tr_x=700)),
    (L(1, 21), None, G, ('funnel', dict(title='从报名到考场：一层层收窄', src='来源：新华社、央视新闻', hot=3,
        rows=[['报名注册', 423, ''], ['提交报名', 393.5, ''], ['资格审查', 345, '七年首降'], ['实际参考', 270.4, '参考率 88.6%'], ['招录名额', 3.57, '']], ats=[.2, .6, 1.0, 1.6, 2.6]))),
    # ===== 少掉的人去哪了 =====
    (L(1, 22), None, G, D('g_268.png', 2400, [[1624, 600, 36, 40], [80, 668, 171, 40]], '过审 <b>减少 26.8 万人</b>', 750, GM2, focus=[700, 660], tr_x=60)),
    (L(1, 23), None, M(('ZHANG', 16.0), ('GZU', 16.0)), hl(f'两股力量，同时{O}挤水分{E_}')),
    (L(1, 24), None, M(('GZU', 31.0), ('JIMU', 7.0), ('KUN', 7.5)), tag('<span class="k">力量一</span>连续两年缩招，劝退观望者')),
    (L(1, 25), None, G, D('scs_notice.png', 1580, [[808, 390, 416, 32], [808, 425, 132, 32]], '<span class="k">力量二</span>报名先过<b>实名实人认证</b>', 560, GJ, focus=[1000, 430], tr_x=560)),
    (L(1, 26), None, M(('LIB', 60.0), ('BKH', 63.0)), hl(f'{O}本人核验{E_}通过才能提交')),
    (L(1, 27), None, G, ('twoword', dict(a='观望凑数', b='钻空子占位', at=9))),
    (L(1, 28), L(1, 29), M(('JIMU', 4.5), ('LIB', 90.0), ('ZHANG', 1.5)), tag('<span class="k">水分一</span>随手注册、凑热闹、托人代报')),
    (L(1, 30), None, G, D('g_wg.png', 2400, [[1372, 1107, 288, 40], [80, 1175, 180, 40]], '<span class="k">水分二</span>“抱团围岗”：<b>人为制造</b>竞争假象', 1260, GM2, focus=[900, 1150], tr_x=300)),
    (L(1, 31), None, G, ('queue', dict(title='像菜市场门口雇人排假队', tag='假队把<b>真买家</b>吓走'))),
    bite(3, vertical=True),
    # ===== 案例 =====
    (L(1, 32), L(1, 33), G, ('casefile', dict(title='公开报道的一起真实案例', src='来源：主流媒体公开报道', rows=[['2024—2025', '考生联手机构人员'], ['5000+', '份非正常渠道获取的他人信息']], ats=[1.2, 5.2]))),
    (L(1, 34), None, M(('BKH', 86.0), ('LIB', 205.0)), hl(f'两年 {R}700 多次{E_}<br>无效占位报名')),
    (L(1, 35), L(1, 36), G, ('steps', dict(title='围岗怎么运作', label='示意', items=[['1', '挑中目标岗<br>批量占位'], ['2', '几十人的普通岗<br>刷成“大热门”']], ats=[.3, 2.7]))),
    (L(1, 37), None, M(('KUN', 5.0), ('JIMU', 3.0)), hl(f'假账号集体弃考<br>自己{R}低分进面{E_}')),
    bite(4, vertical=True),
    (L(1, 38), None, G, ('casefile', dict(title='怎么被发现的', src='来源：主流媒体公开报道', rows=[['2025.02', '一名考生报名时发现身份被冒用'], ['申诉', '核查后查清全貌']], ats=[.6, 3.4]))),
    (L(1, 39), None, M(('KUN', 0.5), ('ZHANG', 11.0)), tag('<span class="k">2025 年底</span>涉事人员依法受到追责和处罚')),
    (L(1, 40), None, M(('GZU', 6.0), ('JIMU', 6.5)), hl(f'暴露的是{O}低门槛注册{E_}的空子')),
    (L(1, 41), None, G, D('g_wg.png', 2400, [[908, 600, 216, 40]], '强实名上线：<b>凑数号、占位号成本拉高</b>', 680, GM2, focus=[1016, 620], tr_x=600)),
    (L(1, 42), None, G, D('g_2704.png', 2400, [[1165, 503, 276, 40]], '过审回落，参考率反升到 <b>88.6%</b>', 580, GM, focus=[1303, 523], tr_x=800)),
    (L(1, 43), None, M(('BKH', 66.0), ('LIB', 62.0)), tag('坐进考场的，都是<b>真备考</b>的人', pos='bl')),
    # ===== 三个现实变化 =====
    (L(1, 44), None, M(('JIMU', 0.5), ('KUN', 2.5)), hl('考生和家长<br>该看什么？')),
    (L(1, 45), None, M(('GZU', 23.0)), hl(f'{O}三个{E_}现实变化')),
    (L(1, 46), None, G, ('tip', dict(no=1, title='看热度别只盯总人数<br>落回官方职位表', sub='国家公务员局考录专题网 · 职位表'))),
    (L(1, 47), None, M(('LIB', 207.0), ('BKH', 95.0)), tag('算清你的硬条件能筛掉多少人')),
    (L(1, 48), None, M(('GZU', 27.0), ('ZHANG', 2.0)), hl(f'几千比一的，多是<br>{O}专业不限{E_}的大池子')),
    (L(1, 49), None, G, ('steps', dict(title='真正拉开差距的硬条件', items=[['1', '专业对口'], ['2', '应届身份'], ['3', '基层经历'], ['4', '资格证']], ats=[1.2, 2.1, 2.8, 3.6]))),
    (L(1, 50), None, M(('BKH', 72.0), ('LIB', 92.0)), tag('再核对<b>历年进面分</b>，报名时就避开盲目竞争', pos='bl')),
    (L(1, 51), None, G, ('tip', dict(no=2, title='看清名额流向', sub='3.57 万个计划去了哪'))),
    (L(1, 52), None, G, ('share', dict(title='3.57 万个招录计划', src=XH, rows=[['县区级及以下直属机构', '2.69万', 75.3, '超四分之三'], ['面向应届高校毕业生', '2.46万', 68.9, '接近七成']], ats=[.4, 3.6]))),
    (L(1, 53), None, G, D('x_jc.png', 2400, [[0, 744, 222, 36]], '<b>2.46 万个</b>面向应届毕业生', 820, XH, focus=[300, 760], tr_x=40)),
    (L(1, 54), None, M(('JCX', 36.0), ('JCG', 96.0)), hl(f'“喝茶看报”的工位？<br>{R}早不是主流{E_}')),
    (L(1, 55), None, M(('JCX', 51.0), ('JCX', 66.0), ('JCX', 111.0)), tag('资料画面：基层公务员日常', pos='bl', small=True)),
    (L(1, 56), None, M(('JCG', 81.0)), hl(f'只冲“清闲”去，{O}落差很大{E_}')),
    (L(1, 57), L(1, 58), G, ('tip', dict(no=3, title='留意对手结构', sub='年龄放宽，考场上的人更多元'))),
    (L(1, 59), None, G, D('x_age.png', 2400, [[1415, 600, 195, 36]], '普通报考：<b>38 周岁以下</b>', 680, XH, focus=[1512, 618], tr_x=1000,
        hl2=[[627, 672, 190, 36]], tr2='应届硕士、博士：<b>43 周岁以下</b>', tr2_y=750, tr2_x=300, focus2=[722, 690])),
    (L(1, 60), None, M(('JIMU', 8.0), ('KUN', 6.5)), hl(f'你的对手{O}不只是应届生{E_}')),
    (L(1, 61), None, G, ('ages', dict(title='35—38 岁在职考生，目标更笃定', src='年龄政策来源：新华社', band='35—38 岁在职考生', band_at=2.2))),
    (L(1, 62), None, G, ('steps', dict(title='盲目脱产硬拼，试错成本更高', items=[['1', '盘子微缩'], ['2', '对手更认真'], ['3', '年龄层更宽']], ats=[.3, 1.6, 2.9]))),
    # ===== 结尾 =====
    (L(1, 63), None, M(('KUN', 1.0), ('GZU', 2.0)), tag('<span class="k">345 万人</span>的争论，其实不复杂')),
    (L(1, 64), None, G, ('twoword', dict(a='上岸', b='围城', at=9))),
    (L(1, 65), None, M(('JCX', 52.0), ('JCX', 112.0), ('JCG', 116.0)), tag('门槛透明 · 岗位下沉 · 竞争没松')),
    (L(1, 66), None, M(('BKH', 87.0), ('LIB', 206.0)), tag('先盘清硬条件，再掂量县区一线的节奏', pos='bl')),
    (L(1, 67), None, M(('KUN', 3.0)), None),
    ('end', None, G, ('endgk', {})),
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
