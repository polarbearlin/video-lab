"""《巴菲特走了》时间线（定稿 v3 中年焦虑版，用户的即梦配音，1.15 倍）。

时间线：旁白第一句直接开场（黄金 5 秒：第一句就点题）→ 配音第 1–3 份，中间插 9 段原声 → 片尾署名。
画面由 film4/storyboard.py 驱动；这里只管时间线、字幕、混音。
每句旁白的起止时间来自 配音/v1/lines_aligned.json（整条配音按份切开后逐句对齐）。
用法：cd film && VL_OUT=/home/user/ukraine_war_film python3 full.py   → full/mix.wav
"""
import json, os, re, subprocess
import render as R

PROJ = R.PROJ
OUT = os.path.join(os.environ.get('VL_OUT', '/home/user/buffett_film'), 'full')
os.makedirs(OUT, exist_ok=True)
VOD = os.path.join(PROJ, '配音', os.environ.get('BF_VO', 'v1_x1.15'))
PARTS = (1,)
VO = {p: os.path.join(VOD, f'narrator_part{p}.mp3') for p in PARTS}

# ---------------- 素材（Dailymotion 上新闻机构官方账号，见 素材/来源表.md）----------------
V = {k: f'video/{v}.mp4' for k, v in dict(
    D_EU='death_euronews', D_ACM='death_acm', D_AFR='death_africanews', D_BZ='death_benzinga', TRIB='tributes_star',
    OMAHA='omaha_afp_2013', ABEL='abel_benzinga', KIP='advice_kiplinger', SAL='SALOMON_CSPAN', SAL_HBO='SALOMON_HBO', SAL169='SALOMON_HBO_169',
    HBO='HBO_DOC', RULE1='RULE1_HBO', DON='DONATE_HBO', ADV='ADVICE', CRASH='CRASH5').items()}

VO_LEN = {p: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VO[p]],
                                  capture_output=True, text=True).stdout) for p in PARTS}
byp = {p: [] for p in PARTS}
for x in json.load(open(os.path.join(VOD, 'lines_aligned.json'))):
    byp[x['part']].append(x)
IDX = {p: list(range(1, len(byp[p]) + 1)) for p in PARTS}


def silences(part, min_len=0.12):
    import librosa, numpy as np
    y, sr = librosa.load(VO[part], sr=16000, mono=True)
    r = librosa.feature.rms(y=y, frame_length=400, hop_length=160)[0]
    db = 20 * np.log10(r + 1e-7); thr = db.max() - 38
    out, st = [], None
    for i, q in enumerate(db < thr):
        if q and st is None: st = i
        if (not q or i == len(db) - 1) and st is not None:
            if (i - st) * 0.01 >= min_len: out.append((st * 0.01, i * 0.01))
            st = None
    return out


for p in PARTS:      # 句子边界吸到真实停顿上
    L = byp[p]
    sil = silences(p)
    for i in range(len(L) - 1):
        e, s2 = L[i]['end'], L[i + 1]['start']
        cand = [(a0, b0) for a0, b0 in sil if a0 <= max(e, s2) + 0.6 and b0 >= min(e, s2) - 0.6]
        if cand:
            a0, b0 = min(cand, key=lambda z: abs((z[0] + z[1]) / 2 - (e + s2) / 2))
            L[i]['end'], L[i + 1]['start'] = a0, b0


def line(p, i):
    return byp[p][IDX[p].index(i)]


# 原声：(份, 句) 之后插入：(素材键, 原片起, 原片止, 中文字幕, 原话, 画面标签)；剪接点在两句之间静音的中点
BITES = {
    (1, 10): ('D_ACM', 0.0, 4.45, '“我爱我做的事。就算要倒贴钱，我也愿意干。可别告诉股东。”',
              "I love what I do. I mean, I would do this if I had to pay to do it, but don't tell the shareholders that.", '巴菲特 · 采访（ACM 讣告新闻）'),
    (1, 36): ('HBO', 2091.70, 2094.95, '“这让我非常生气，于是我就开始买更多的股票。”',
              'And that made me very mad, so I just started buying more stock.', '巴菲特 · HBO《成为沃伦·巴菲特》'),
    (1, 44): ('HBO', 2350.40, 2360.15, '“芒格对我影响很大，让我转向用合理的价格买伟大的公司，而不是用便宜的价格买一般的公司。”',
              'Charlie Munger has had a big impact on me in moving me toward looking for wonderful companies at fair prices rather than fair companies at wonderful prices.', '巴菲特 · HBO《成为沃伦·巴菲特》'),
    (1, 60): ('SAL169', 353.85, 359.85, '“让公司亏钱，我可以理解；让公司的名誉受损，哪怕一丝一毫，我绝不留情。”',
              'Lose money for the firm and I will be understanding. Lose a shred of reputation for the firm and I will be ruthless.', '巴菲特 · 1991 年国会作证（HBO《成为沃伦·巴菲特》）'),
    (1, 65): ('D_ACM', 59.35, 70.25, '“您在奥马哈这栋房子住了多久？——五十多年吧。想过换栋大房子吗？——没有，我在这儿挺开心。”',
              "You live in the same house… for how long now? — A little over 50 years. — Ever tempted to build one of those bigger houses? — No, I'm happy where I am.", '巴菲特 · 采访'),
    (1, 67): ('HBO', 256.65, 266.30, '“3.17 美元是培根鸡蛋芝士饼。不过今天早上大盘跌了，我就不点 3.17 了，点 2.95 那份。”',
              "317 is a bacon, egg and cheese biscuit. But the market's down this morning, so I think I'll pass up the 317 and go with the 295.", '巴菲特 · HBO《成为沃伦·巴菲特》'),
    (1, 72): ('HBO', 1353.60, 1365.95, '“我办公室里，你看不到内布拉斯加大学的学位，也看不到哥伦比亚大学的硕士学位，但能看到卡耐基课程那张小证书。”',
              "In my office, you will not see the degree I got from the University of Nebraska… But you'll see the little award certificate I got from the Dale Carnegie course.", '巴菲特 · HBO《成为沃伦·巴菲特》'),
    (1, 73): ('D_ACM', 70.20, 76.30, '“成功是得到你想要的，幸福是想要你得到的。”',
              'Success is getting what you want and happiness is wanting what you get.', '巴菲特'),
}
CUT = {p: [] for p in PARTS}
for (p, i), b in BITES.items():
    nxt = IDX[p][IDX[p].index(i) + 1]
    CUT[p].append(((line(p, i)['end'] + line(p, nxt)['start']) / 2, i, b))

# ---------------- 时间线 ----------------
COLD, TITLE, GAP, BGAP = 3.1, 0.0, 0.25, 0.30   # 冷开场：股东大会“女士们先生们，沃伦·巴菲特先生”
PIECES = []    # ('vo', 份, 源起, 源止, 全片起) / ('bite', 键, 源起, 源止, 全片起, 中文, 原话, 标签)
t = COLD
for p in PARTS:
    a = 0.0
    for c, i, (key, b0, b1, zh, en, lab) in sorted(CUT[p]):
        PIECES.append(('vo', p, a, c, t)); t += c - a + BGAP
        PIECES.append(('bite', key, b0, b1, t, zh, en, lab)); t += b1 - b0 + BGAP
        a = c
    PIECES.append(('vo', p, a, VO_LEN[p], t)); t += VO_LEN[p] - a + GAP
END_START, END_LEN = t + 0.4, 5.0
TOTAL = END_START + END_LEN


def g(part, s):
    for pc in PIECES:
        if pc[0] == 'vo' and pc[1] == part and pc[2] <= s < pc[3] + 1e-6:
            return pc[4] + s - pc[2]
    last = [pc for pc in PIECES if pc[0] == 'vo' and pc[1] == part][-1]
    return last[4] + s - last[2]


def L0(p, i):
    return g(p, line(p, i)['start'])


def L1(p, i):
    return g(p, line(p, i)['end'])


# ---------------- 字幕 ----------------
NUM = [('百分之九十九', '99%'), ('五十岁', '50岁'), ('九十六岁', '96岁'), ('二零一七年', '2017年'), ('三四十岁', '三四十岁'),
       ('十一岁', '11岁'), ('十三岁', '13岁'), ('三十八美元', '38美元'), ('二十七', '27'), ('熬到四十', '熬到40'), ('两百多', '200多'),
       ('三十五美元', '35美元'), ('一九六二年', '1962年'), ('十一块三毛七五', '11.375美元'), ('十一块五', '11.5美元'), ('十二美分半', '12.5美分'),
       ('两千亿美元', '2000亿美元'), ('一九七二年', '1972年'), ('两千五百万美元', '2500万美元'), ('几十亿美元', '几十亿美元'),
       ('一九九三年', '1993年'), ('一九九一年', '1991年'), ('一九五八年', '1958年'), ('三万一千五百美元', '31500美元'), ('六十多年', '60多年'),
       ('五罐', '5罐'), ('四分之一', '1/4'), ('二零零七年', '2007年'), ('一百万美元', '100万美元'), ('标普五百', '标普500'), ('八十多年', '80多年'),
       ('每股赚两块', '每股赚2美元'), ('三股', '3股')]


def disp(s):
    for a, b in NUM:
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()


def chunks(text, maxn=17):
    parts = [x for x in re.split(r'(?<=[，、：；。？！—])', text) if x]
    out, cur = [], ''
    for p in parts:
        if cur and len(cur) + len(p) > maxn:
            out.append(cur); cur = p
        else:
            cur += p
    out += [cur] if cur else []
    res = []
    for c in out:      # 还超长的（没有标点可断）对半切
        while len(c.rstrip('，、：；。—')) > maxn + 3:
            k = len(c) // 2; res.append(c[:k]); c = c[k:]
        res.append(c)
    return res


def build_subs():
    subs = [(0.1, 2.95, '“女士们先生们，沃伦·巴菲特先生。”\\N{\\fs26\\c&HB4B4B4&}Ladies and gentlemen, Mr. Warren E. Buffett.')]
    for p in PARTS:
        L = byp[p]
        for i, x in enumerate(L):
            a, b = g(p, x['start']), g(p, x['end']) + 0.15
            for pc in PIECES:          # 句子起点落进原声段的，挪到原声之后
                if pc[0] == 'bite' and (pc[4] - 0.05 <= a < pc[4] + pc[3] - pc[2] + BGAP or a < pc[4] < b - 1.0):
                    a = pc[4] + pc[3] - pc[2] + BGAP
            if i + 1 < len(L):
                b = min(b, g(p, L[i + 1]['start']) - 0.05)
            cs = chunks(disp(x['text']))
            n = sum(len(c) for c in cs)
            tt = a
            for c in cs:
                d = (b - a) * len(c) / n
                subs.append((tt, tt + d, c.rstrip('，、：；—')))
                tt += d
    for pc in PIECES:
        if pc[0] == 'bite':
            zh, d = pc[5], pc[3] - pc[2]          # 长原声：中文拆成几行依次出，英文太长就不挂
            cs = chunks(zh.strip('“”'), 17); n = sum(len(c) for c in cs); tt = pc[4]
            for k, c in enumerate(cs):
                dd = d * len(c) / n
                line_ = ('“' if k == 0 else '') + c.rstrip('，；。') + ('”' if k == len(cs) - 1 else '')
                if len(pc[6]) <= 75 and len(cs) == 1:
                    line_ += f'\\N{{\\fs26\\c&HB4B4B4&}}{pc[6]}'
                subs.append((tt, tt + dd, line_)); tt += dd
    return sorted(subs)


# ---------------- 声音 ----------------
def build_audio(path):
    import score
    speech = [(R.src_path(V['D_EU']), 0.0, 2.9, 0.0, -17.0, False)]      # 冷开场原声
    for pc in PIECES:
        if pc[0] == 'vo':
            speech.append((VO[pc[1]], pc[2], pc[3], pc[4], -16.0, True))
        else:
            speech.append((R.src_path(V[pc[1]]), pc[2], pc[3], pc[4], -17.5, False))
    SA, SB = R.src_path('audio/suno/suno_a.mp3'), R.src_path('audio/suno/suno_b.mp3')
    BARS = json.load(open(R.src_path('audio/suno/bars.json')))

    def snap(seglist):
        out = []
        for pth, a, b in seglist:
            bars = BARS['suno_a' if pth == SA else 'suno_b']['bars']
            f = lambda x: min(bars, key=lambda y: abs(y - x)) if min(abs(y - x) for y in bars) < 0.4 else x
            out.append((pth, f(a), f(b)))
        return out
    T = TOTAL
    cues = [dict(segments=snap([(SA, 0.16, 67.4), (SA, 19.4, 67.4)]), start=0.0, end=L0(1, 28), level=-10, fade_in=0.3),
            dict(segments=snap([(SA, 86.6, 134.6), (SA, 105.8, 134.6)]), start=L0(1, 28), end=L0(1, 62), level=-10),
            dict(segments=snap([(SA, 19.4, 67.4), (SA, 38.6, 67.4)]), start=L0(1, 62), end=L0(1, 83), level=-10),
            dict(segments=snap([(SB, 134.6, 175.3)]), start=L0(1, 83), end=T - 0.2, level=-11, align='end', fade_out=0.8)]
    for c in cues[:-1]:
        c['fade_out'] = 0.8
        c.setdefault('fade_in', 0.35)
    drops = [(0.0, 3.0, 0.05, 0.3, 0.6)]      # 冷开场原声下压低配乐
    for pc in PIECES:
        if pc[0] == 'bite':
            drops.append((pc[4] - 0.3, pc[4] + pc[3] - pc[2] + 0.3, 0.3, 0.3, 0.7))
    drops += [(L0(1, 7) - 0.3, L1(1, 7) + 0.4, 0.2, 0.35, 0.9),      # 不涨反跌
              (L0(1, 61) - 0.3, L1(1, 61) + 0.4, 0.2, 0.35, 0.9),    # 名声比钱难赚
              (L0(1, 94) - 0.4, L1(1, 94) + 0.8, 0.2, 0.4, 0.9)]     # 慢慢变富
    score.build_mix(path, TOTAL, speech, cues, drops, [])


if __name__ == '__main__':
    build_audio(os.path.join(OUT, 'mix.wav'))
    json.dump([list(pc[:5]) for pc in PIECES], open(os.path.join(OUT, 'pieces.json'), 'w'), ensure_ascii=False)
    print('total', round(TOTAL, 2), 'bites', sum(1 for pc in PIECES if pc[0] == 'bite'))
