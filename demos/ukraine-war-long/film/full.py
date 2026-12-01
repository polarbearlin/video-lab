"""《俄乌战争 1700 多天，为什么停不下来？》时间线（定稿 v2，用户的豆包配音，原速）。

时间线：旁白第一句直接开场（黄金 5 秒：第一句就点题）→ 配音第 1–3 份，中间插 9 段原声 → 片尾署名。
画面由 film4/storyboard.py 驱动；这里只管时间线、字幕、混音。
每句旁白的起止时间来自 配音/v1/lines_aligned.json（整条配音按份切开后逐句对齐）。
用法：cd film && VL_OUT=/home/user/ukraine_war_film python3 full.py   → full/mix.wav
"""
import json, os, re, subprocess
import render as R

PROJ = R.PROJ
OUT = os.path.join(os.environ.get('VL_OUT', '/home/user/ukraine_war_film'), 'full')
os.makedirs(OUT, exist_ok=True)
VOD = os.path.join(PROJ, '配音', os.environ.get('UW_VO', 'v1'))
PARTS = (1, 2, 3)
VO = {p: os.path.join(VOD, f'narrator_part{p}.mp3') for p in PARTS}

# ---------------- 素材（Dailymotion 上新闻机构官方账号，见 素材/来源表.md）----------------
V = {k: f'video/{v}.mp4' for k, v in dict(
    AD_AFR='abudhabi_africanews_1110', AD_AWANI='abudhabi_awani_1110', AD_END='abudhabi_end_euronews_1111', AD_END2='abudhabi_end_euronews_1111b',
    AK_ELP='alaska_elpais', AK_DMX='alaska_diariomx', ANNEX='annex4_euronews', ANNIV='anniv4_euronews', ANNIV2='anniv4_vdl_euronews',
    C22='counter2022_dw', C23A='counter2023_afp', C23F='counter2023_france24', DRONE='droneattack_euronews_2512',
    GB_ALA='glidebomb_alarabiya', GB_NYP='glidebomb_nypost', IST_PPN='istanbul2022_ppn', IST_TS='istanbul2022_telesur',
    KZ='killzone_dw', KYIV='kyivwinter_euronews', POW='pow_1000_euronews', PUT_AFP='putin0614_afp', PUT_CG='putin0614_cgtn',
    PUT='putin0614_euronews', REC='recruit_afp', REF_EU='refinery_euronews', REF_MB='refinery_manila_1102', REF_NYP='refinery_nypost',
    BUDGET='russia_budget_aajtak', FIN='russia_fin_buzzline', TANK='tanker_euronews', TANK2='tanker_italy_euronews',
    ZNPP='znpp_euronews', ZEL='zelensky_noland_alarabiya_0215', ZEL_FR='zelensky_freeze_euronews_1027').items()}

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
    (1, 4): ('AD_AFR', 48.80, 54.95, '“说实话，没什么期待。就想让他们见面、谈完，赶紧结束吧。”',
             'Honestly, there are no expectations, just thoughts like let them meet, talk and finally get it over with.', '乌克兰民众 · Africanews 11/10'),
    (1, 17): ('KZ', 0.85, 6.40, '“这就是乌克兰的杀伤区：无人机像猎人一样追杀士兵。”',
              "This is what happens in Ukraine's kill zone. Drones hunt and kill soldiers like prey.", '德国之声'),
    (1, 21): ('C23F', 160.35, 164.55, '“乌克兰想做成的，几乎是不可能的事。”',
              'So Ukraine is basically trying to pull off something which is nigh impossible.', '法国 24 台 · 2023 年 6 月'),
    (1, 29): ('KZ', 146.85, 155.35, '“两边的杀伤区加起来，是一条五六十公里宽的带子，贯穿一千二百多公里的整条战线。”',
              "If you add both sides of the kill zone, that's a strip 50 or 60 kilometers wide, running the entire 1200 plus kilometers of the front line.", '德国之声'),
    (2, 7): ('REC', 95.30, 101.65, '“支持率可以很高，前提是不强拉任何人上前线。”',
             'Мы можем иметь огромные цифры поддержки, но при условии, что никого тянуть насильно туда не будут.', '列瓦达中心 丹尼斯·沃尔科夫 · 法新社'),
    (2, 23): ('PUT', 44.70, 56.10, '“……并正式通知放弃加入北约，我们会立即、就在同一分钟，下令停火、开始谈判。”',
              '…а также официально уведомят об отказе от планов вступления в НАТО, с нашей стороны незамедлительно, буквально в ту же минуту, последует приказ прекратить огонь и начать переговоры.', '普京 · 2024-06-14 俄外交部'),
    (2, 26): ('ZEL', 0.00, 10.95, '“我们不能，就是不能从自己的领土撤出，也不能拿领土去交换。”',
              "We can't, just can't withdraw from our territory or exchange our territory.", '泽连斯基 · 2026 年 2 月'),
    (2, 35): ('AD_END', 1.65, 15.98, '“乌俄原则上同意大规模换俘，但在双方的核心分歧上，谈判没有突破。”',
              'Ukraine and Russia have agreed in principle to a major prisoner exchange… although negotiations ended without a breakthrough on the central issues dividing the two sides.', 'euronews · 11/11'),
    (3, 4): ('ANNEX', 35.80, 45.75, '“顿涅茨克、卢甘斯克、扎波罗热和赫尔松人民的选择，不容讨论。俄罗斯不会背叛这个选择。”',
             'The choice that the people of Donetsk, Luhansk, Zaporizhzhia and Kherson have made is not subject to discussion. Russia will not betray this choice.', '普京 · 2022-09-30（euronews 英语同传）'),
}
CUT = {p: [] for p in PARTS}
for (p, i), b in BITES.items():
    nxt = IDX[p][IDX[p].index(i) + 1]
    CUT[p].append(((line(p, i)['end'] + line(p, nxt)['start']) / 2, i, b))

# ---------------- 时间线 ----------------
COLD, TITLE, GAP, BGAP = 0.0, 0.0, 0.25, 0.30
PIECES = []    # ('vo', 份, 源起, 源止, 全片起) / ('bite', 键, 源起, 源止, 全片起, 中文, 原话, 标签)
t = 0.0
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
NUM = [('一千七百多天', '1700多天'), ('一千四百一十八天', '1418天'), ('十一月最后一周', '11月最后一周'), ('将近两千架', '将近2000架'),
       ('一千六百多枚', '1600多枚'), ('二零二二年二月二十四日', '2022年2月24日'), ('二零二二年三月', '2022年3月'), ('二零二二年', '2022年'),
       ('二零二三年', '2023年'), ('二零二四年六月', '2024年6月'), ('二零二五年八月', '2025年8月'), ('二零二七年', '2027年'),
       ('十四点九万亿', '14.9万亿'), ('百分之六点三', '6.3%'), ('四点六万亿', '4.6万亿'), ('十二月一日', '12月1日'), ('十二月五日', '12月5日'),
       ('第五条', '第5条'), ('三倍多', '3倍多'), ('十倍以上', '10倍以上'), ('几十公里', '几十公里')]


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
    subs = []
    for p in PARTS:
        L = byp[p]
        for i, x in enumerate(L):
            a, b = g(p, x['start']), g(p, x['end']) + 0.15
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
            zh, d = pc[5], pc[3] - pc[2]
            subs.append((pc[4], pc[4] + d, f'{zh}\\N{{\\fs26\\c&HB4B4B4&}}{pc[6]}'))
    return sorted(subs)


# ---------------- 声音 ----------------
def build_audio(path):
    import score
    speech = []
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
    r1, r2, r3, r4, end = L0(1, 12), L0(2, 1), L0(2, 19), L0(3, 1), L0(3, 14)
    cues = [dict(segments=snap([(SB, 67.3, 105.7), (SB, 86.6, 105.7)]), start=0.0, end=r1, level=-9, fade_in=0.4),          # 钩子：暗色满编
            dict(segments=snap([(SB, 105.7, 125.0), (SB, 67.3, 105.7), (SB, 86.6, 105.7)]), start=r1, end=r2, level=-9),   # 战场：压力
            dict(segments=snap([(SB, 0.0, 19.4), (SB, 57.8, 67.3), (SB, 0.0, 19.4), (SB, 57.8, 67.3)]), start=r2, end=r3, level=-9),   # 账本：稀疏、冷静
            dict(segments=snap([(SB, 86.6, 125.0), (SB, 105.7, 125.0)]), start=r3, end=r4, level=-9),                     # 目标：紧
            dict(segments=snap([(SB, 0.0, 19.4), (SB, 57.8, 67.3), (SB, 0.0, 19.4)]), start=r4, end=end, level=-10),        # 输不起：压低
            dict(segments=snap([(SB, 134.6, 175.3)]), start=end, end=TOTAL - 0.2, level=-10, align='end', fade_out=0.8)]   # 结尾
    for c in cues[:-1]:
        c['fade_out'] = 0.8
        c.setdefault('fade_in', 0.35)
    drops = []
    for pc in PIECES:
        if pc[0] == 'bite':
            drops.append((pc[4] - 0.3, pc[4] + pc[3] - pc[2] + 0.3, 0.3, 0.3, 0.7))
    drops += [(L0(1, 15) - 0.4, L1(1, 15) + 0.4, 0.2, 0.35, 0.9),      # 为什么？因为无人机。
              (L0(3, 13) - 0.4, L1(3, 13) + 0.5, 0.2, 0.35, 0.9),      # 却不够把它结束
              (L0(3, 22) - 0.4, L1(3, 22) + 0.4, 0.2, 0.35, 0.9),      # 炮火没停
              (L0(3, 25) - 0.4, L1(3, 25) + 0.6, 0.2, 0.4, 0.9)]       # 谁先撑不住
    score.build_mix(path, TOTAL, speech, cues, drops, [])


if __name__ == '__main__':
    build_audio(os.path.join(OUT, 'mix.wav'))
    json.dump([list(pc[:5]) for pc in PIECES], open(os.path.join(OUT, 'pieces.json'), 'w'), ensure_ascii=False)
    print('total', round(TOTAL, 2), 'bites', sum(1 for pc in PIECES if pc[0] == 'bite'))
