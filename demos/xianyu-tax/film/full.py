"""《闲鱼卖闲置要交税吗》时间线（删减版 v3，用户配音，1.08 倍）。

时间线：旁白第一句直接开场（黄金 5 秒：第一句就点题）→ 配音第 1–3 份，中间插 9 段原声 → 片尾署名。
画面由 film4/storyboard.py 驱动；这里只管时间线、字幕、混音。
每句旁白的起止时间来自 配音/v1/lines_aligned.json（整条配音按份切开后逐句对齐）。
用法：cd film && VL_OUT=/home/user/ukraine_war_film python3 full.py   → full/mix.wav
"""
import json, os, re, subprocess
import render as R

PROJ = R.PROJ
OUT = os.path.join(os.environ.get('VL_OUT', '/home/user/xianyu_film'), 'full')
os.makedirs(OUT, exist_ok=True)
VOD = os.path.join(PROJ, '配音', os.environ.get('XY_VO', 'v1_x1.08'))
PARTS = (1, 2, 3)
VO = {p: os.path.join(VOD, f'narrator_part{p}.mp3') for p in PARTS}

# ---------------- 素材（Dailymotion 上新闻机构官方账号，见 素材/来源表.md）----------------
V = {k: f'video/{v}_C.mp4' for k, v in dict(
    P_DRAFT='P_DRAFT', P_FIRST='P_FIRST', P_EFFECT='P_EFFECT', APP26='APP_2026', APP19='APP_2019', HQB='PHONE_HQB', REFURB='PHONE_REFURB',
    TRADEIN='PHONE_TRADEIN', TICKET='TICKET', XY20='XY_2020', XY21='XY_2021', XY26='XY_2026').items()}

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
    (1, 26): ('P_FIRST', 7.35, 17.20, '“今年（2025年）10月1号起，平台企业首次向税务部门正式报送平台内经营者和从业人员的身份信息、收入信息。”',
              '', '央视《朝闻天下》· 2025-10-17'),
    (2, 12): ('HQB', 36.40, 39.75, '“如果说你用得不好，直接二手平台出掉，也扣不了多少钱。”', '', '深圳华强北 · 消费者 · 央视财经 2026-10'),
    (3, 8): ('P_DRAFT', 31.95, 38.95, '“包括销售收入、经营收入、劳务收入、佣金收入、打赏收入、广告收入等。”', '', '央视 · 报送规定（征求意见稿）报道 2024-12'),
    (3, 13): ('P_EFFECT', 24.45, 32.35, '“互联网平台企业涉税信息报送规定实施后，平台内缴税商户比实施前增长32%。”', '', '央视《正点财经》· 2026-03'),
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
NUM = [('十二月四日', '12月4日'), ('二零二五年六月', '2025年6月'), ('六千块', '6000块'), ('两千块', '2000块'), ('四千块', '4000块'),
       ('百分之二十', '20%'), ('接近两千万', '接近2000万')]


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
            for pc in PIECES:          # 句子起点落进原声段 / 跨过原声的，挪到原声之后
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
            zh, d = pc[5], pc[3] - pc[2]          # 原声是中文：拆成几行依次出
            cs = chunks(zh.strip('“”'), 17); n = sum(len(c) for c in cs); tt = pc[4]
            for k, c in enumerate(cs):
                dd = d * len(c) / n
                subs.append((tt, tt + dd, ('“' if k == 0 else '') + c.rstrip('，；。、') + ('”' if k == len(cs) - 1 else ''))); tt += dd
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
    T = TOTAL
    t2, t3 = L0(2, 1), L0(3, 1)
    cues = [dict(segments=snap([(SA, 19.4, 67.4), (SA, 38.6, 67.4)]), start=0.0, end=t2, level=-11, fade_in=0.2),
            dict(segments=snap([(SA, 86.6, 134.6), (SA, 105.8, 134.6)]), start=t2, end=t3, level=-11),
            dict(segments=snap([(SA, 0.16, 67.4), (SA, 19.4, 67.4)]), start=t3, end=T - 0.2, level=-11, align='end', fade_out=1.0)]
    for c in cues[:-1]:
        c['fade_out'] = 0.8
        c.setdefault('fade_in', 0.35)
    drops = []
    for pc in PIECES:
        if pc[0] == 'bite':
            drops.append((pc[4] - 0.3, pc[4] + pc[3] - pc[2] + 0.3, 0.3, 0.3, 0.7))
    drops += [(L0(1, 33) - 0.3, L1(1, 33) + 0.5, 0.2, 0.35, 0.9),      # 平台报送，不等于你要交税
              (L0(2, 31) - 0.3, L1(2, 31) + 0.5, 0.2, 0.35, 0.9)]      # 空子被焊死了
    score.build_mix(path, TOTAL, speech, cues, drops, [])


if __name__ == '__main__':
    build_audio(os.path.join(OUT, 'mix.wav'))
    json.dump([list(pc[:5]) for pc in PIECES], open(os.path.join(OUT, 'pieces.json'), 'w'), ensure_ascii=False)
    print('total', round(TOTAL, 2), 'bites', sum(1 for pc in PIECES if pc[0] == 'bite'))
