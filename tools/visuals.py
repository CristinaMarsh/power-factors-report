import html as H
from tl import T, GATE, g

X0, X1, HMIN, HMAX = 92, 700, -26.0, 10.0
def xp(h):
    return X0 + (max(HMIN, min(HMAX, h)) - HMIN) / (HMAX - HMIN) * (X1 - X0)

def timeline(fid):
    ev = T[fid]
    pts = sorted([e for e in ev if isinstance(e[0], (int, float))], key=lambda e: e[0])
    cont = [e for e in ev if e[0] == 'cont']
    early = [e for e in ev if e[0] == 'early']
    post = [e for e in ev if e[0] == 'post']
    notes = [e for e in ev if e[0] == 'note']
    W, AX = 760, 30
    o = []
    gx = xp(0)
    o.append(f'<rect class="tl-pre-zone" x="{X0}" y="{AX-13}" width="{gx-X0:.1f}" height="26" rx="4"/>')
    o.append(f'<rect class="tl-post-zone" x="{gx:.1f}" y="{AX-13}" width="{X1-gx:.1f}" height="26" rx="4"/>')
    o.append(f'<line class="tl-axis" x1="{X0}" x2="{X1}" y1="{AX}" y2="{AX}"/>')
    for h in (-24, -18, -12, -6, 6):
        x = xp(h)
        o.append(f'<text class="tl-tl" x="{x:.1f}" y="{AX+26}" text-anchor="middle">{h:+d}h</text>')
    o.append(f'<line class="tl-gate" x1="{gx:.1f}" x2="{gx:.1f}" y1="{AX-17}" y2="{AX+17}"/>'
             f'<text class="tl-gl" x="{gx:.1f}" y="{AX+28}" text-anchor="middle">{GATE[g(fid)]}</text>')
    if fid == 'GB-3':
        g2 = xp(6.17)
        o.append(f'<line class="tl-gate tl-gate2" x1="{g2:.1f}" x2="{g2:.1f}" y1="{AX-26}" y2="{AX+17}"/>'
                 f'<text class="tl-gl tl-gl2" x="{g2+4:.1f}" y="{AX-30}" text-anchor="end">半小时拍卖闸门 D-1 15:30</text>')
    o.append(f'<text class="tl-side" x="{X0-8}" y="{AX+4}" text-anchor="end">← 更早</text>')
    o.append(f'<text class="tl-side" x="{X1+6}" y="{AX+4}">交割后 →</text>')
    items = []
    if cont:
        o.append(f'<line class="tl-cont" x1="{X0+4}" x2="{gx-3:.1f}" y1="{AX}" y2="{AX}"><title>{H.escape(cont[0][1])}</title></line>')
        items.append(('<i class="li-cont"></i>', cont[0][1], ''))
    for e in early:
        o.append(f'<path class="tl-arrow" d="M{X0+12},{AX-5} L{X0+3},{AX} L{X0+12},{AX+5} Z"><title>{H.escape(e[1])}</title></path>')
        items.append(('<b class="li-sym li-pre">◀</b>', e[1], '提前数日以上已知'))
    # numbered dots, vertical stacking for near-coincident points
    lastx, stack = -1e9, 0
    for n, (h, lab, k) in enumerate(pts, 1):
        x = xp(h)
        stack = stack + 1 if x - lastx < 15 else 0
        lastx = x
        y = AX - stack * 15
        cls = {'pre': 'tl-dot-pre', 'lag': 'tl-dot-lag', 'unv': 'tl-dot-unv'}[k]
        rel = f'闸门前 {abs(h):g} h' if h < 0 else f'闸门后 {h:g} h'
        tip = H.escape(f'{lab}（{rel}）')
        if stack:
            o.append(f'<line class="tl-lead" x1="{x:.1f}" x2="{x:.1f}" y1="{AX}" y2="{y:.1f}"/>')
        o.append(f'<g class="tl-ev"><circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="7.5"/>'
                 f'<text class="tl-num {"tl-num-unv" if k=="unv" else ""}" x="{x:.1f}" y="{y+3.5:.1f}" text-anchor="middle">{n}</text>'
                 f'<circle class="tl-hit" cx="{x:.1f}" cy="{y:.1f}" r="11"><title>{tip}</title></circle></g>')
        items.append((f'<b class="li-num li-{k}">{n}</b>', lab, rel + ('，时钟未证实' if k == 'unv' else '')))
    for e in post:
        o.append(f'<path class="tl-arrow-post" d="M{X1-12},{AX-5} L{X1-3},{AX} L{X1-12},{AX+5} Z"><title>{H.escape(e[1])}</title></path>')
        items.append(('<b class="li-sym li-lag">▶</b>', e[1], '交割后公布'))
    top = min([AX - 15 * 3] + [AX])
    svg = f'<svg class="tl-svg" viewBox="0 -14 {W} 76" role="img" aria-label="{fid} 发布时点相对闸门">' + ''.join(o) + '</svg>'
    lst = ''.join(f'<span class="tl-item">{sym}{H.escape(lab)}{f"<em>{H.escape(r)}</em>" if r else ""}</span>' for sym, lab, r in items)
    lst += ''.join(f'<span class="tl-item tl-item-note"><b class="li-sym li-unv">○</b>{H.escape(nn[1])}</span>' for nn in notes)
    return f'<div class="tl">{svg}<div class="tl-list">{lst}</div></div>'

LEGEND = ('<div class="tl-legend"><span><i class="lg-pre"></i>闸门前公布（时钟已核）</span>'
          '<span><i class="lg-unv"></i>时钟未证实</span><span><i class="lg-lag"></i>闸门后公布，只用历史值</span>'
          '<span><i class="lg-cont"></i>实时或滚动更新</span><span>◀ 提前数日以上已知</span><span>▶ 交割后才公布</span></div>')

# ---------------- coverage matrix ----------------
CATS = ['燃料与气价', '碳价', '停运与可用容量', '跨区输电与阻塞', '备用与辅助服务', '预测修正', '水文', '稀缺与不平衡', '市场微观结构']
C = {  # fid: (primary, [secondary])
 'E-S1': ('跨区输电与阻塞', []), 'E-S2': ('跨区输电与阻塞', []), 'E-S3': ('备用与辅助服务', []),
 'E-S4': ('备用与辅助服务', ['稀缺与不平衡']), 'E-S5': ('燃料与气价', []), 'E-S6': ('市场微观结构', []),
 'DE-1': ('燃料与气价', []), 'DE-2': ('备用与辅助服务', []), 'DE-3': ('跨区输电与阻塞', []), 'DE-4': ('稀缺与不平衡', ['跨区输电与阻塞']),
 'FR-1': ('备用与辅助服务', []), 'FR-2': ('水文', []), 'FR-3': ('跨区输电与阻塞', []), 'FR-4': ('预测修正', ['稀缺与不平衡']),
 'GB-1': ('燃料与气价', []), 'GB-2': ('碳价', []), 'GB-3': ('稀缺与不平衡', ['停运与可用容量', '预测修正']),
 'GB-4': ('跨区输电与阻塞', []), 'GB-5': ('备用与辅助服务', []),
 'NL-1': ('跨区输电与阻塞', []), 'NL-2': ('备用与辅助服务', []), 'NL-3': ('碳价', []),
 'BE-1': ('预测修正', []), 'BE-2': ('停运与可用容量', []), 'BE-3': ('跨区输电与阻塞', []), 'BE-4': ('稀缺与不平衡', []),
 'ES-1': ('燃料与气价', []), 'ES-2': ('停运与可用容量', []), 'ES-3': ('水文', []), 'ES-4': ('备用与辅助服务', ['市场微观结构']),
 'IT-1': ('跨区输电与阻塞', []), 'IT-2': ('停运与可用容量', ['备用与辅助服务']), 'IT-3': ('跨区输电与阻塞', []),
 'IT-4': ('燃料与气价', []), 'IT-5': ('水文', []),
 'DK-1': ('跨区输电与阻塞', []), 'DK-2': ('备用与辅助服务', ['燃料与气价']),
 'FI-1': ('停运与可用容量', []), 'FI-2': ('预测修正', []), 'FI-3': ('备用与辅助服务', ['水文', '燃料与气价']),
 'NO-1': ('水文', []), 'NO-2': ('停运与可用容量', []),
 'SE-1': ('停运与可用容量', []), 'SE-2': ('备用与辅助服务', []), 'SE-3': ('水文', []),
 'US-S1': ('停运与可用容量', []), 'US-S2': ('燃料与气价', []),
 'CA-1': ('燃料与气价', []), 'CA-2': ('碳价', []), 'CA-3': ('停运与可用容量', []),
 'CA-4': ('备用与辅助服务', ['跨区输电与阻塞']), 'CA-5': ('预测修正', ['水文']),
 'NY-1': ('碳价', []), 'NY-2': ('停运与可用容量', ['预测修正']), 'NY-3': ('跨区输电与阻塞', ['备用与辅助服务', '水文']),
 'NY-4': ('燃料与气价', []),
 'SPP-1': ('稀缺与不平衡', ['备用与辅助服务']), 'SPP-2': ('停运与可用容量', []), 'SPP-3': ('预测修正', ['跨区输电与阻塞']),
 'SPP-4': ('燃料与气价', ['水文']),
 'JP-1': ('跨区输电与阻塞', []), 'JP-2': ('燃料与气价', []), 'JP-3': ('水文', ['碳价']), 'JP-4': ('备用与辅助服务', []),
 'JP-5': ('市场微观结构', []),
 'MY-1': ('燃料与气价', []), 'MY-2': ('预测修正', ['停运与可用容量']), 'MY-3': ('燃料与气价', []),
 'SG-1': ('燃料与气价', ['碳价']), 'SG-2': ('备用与辅助服务', []), 'SG-3': ('预测修正', []), 'SG-4': ('稀缺与不平衡', ['停运与可用容量']),
}

def coverage(rows):
    by = {}
    order = []
    for r in rows:
        if r['mname'] not in by:
            by[r['mname']] = r['region']; order.append(r['mname'])
    pr = {r['fid']: r['pri'][0] for r in rows}
    head = '<tr><th>市场</th>' + ''.join(f'<th>{c}</th>' for c in CATS) + '</tr>'
    body = []
    last_region = None
    for m in order:
        fids = [r['fid'] for r in rows if r['mname'] == m]
        if by[m] != last_region:
            body.append(f'<tr class="cv-region"><td colspan="{len(CATS)+1}">{by[m]}</td></tr>'); last_region = by[m]
        cells = []
        for c in CATS:
            chips = []
            for f in fids:
                p, sec = C[f]
                cls = {'高': 'cv-hi', '中': 'cv-mid', '低': 'cv-lo'}.get(pr[f], '')
                if p == c:
                    chips.append(f'<a class="cv {cls}" href="#f-{f}" title="{f} · 优先级 {pr[f]}">{f}</a>')
                elif c in sec:
                    chips.append(f'<a class="cv cv-sec" href="#f-{f}" title="{f} · 次要类别">{f}</a>')
            cells.append(f'<td class="{"cv-empty" if not chips else ""}">{"".join(chips)}</td>')
        body.append(f'<tr><th class="cv-m">{m}</th>{"".join(cells)}</tr>')
    leg = ('<div class="cv-legend"><span><i class="cv cv-hi">高</i>主类别，高优先级</span><span><i class="cv cv-mid">中</i>中</span>'
           '<span><i class="cv cv-lo">低</i>低</span><span><i class="cv cv-sec">次</i>次要类别</span><span>空格 = 本报告未提出该类增量因子</span></div>')
    return (f'<div class="cv-wrap"><div class="cv-title">覆盖矩阵：各市场在哪些类别有增量因子</div>{leg}'
            f'<div class="cv-scroll"><table class="cv-table"><thead>{head}</thead><tbody>{"".join(body)}</tbody></table></div></div>')

# ---------------- SG-1 figures ----------------
def sg1_figs():
    comp = [('资本', 34.15, 's1'), ('固定运维', 9.79, 's2'), ('可变运维', 7.34, 's3'), ('燃料', 58.11, 's4'), ('碳', 1.85, 's5')]
    tot = sum(v for _, v, _ in comp)
    W, L, R = 640, 20, 620
    x = L; segs = []; labs = []
    sc = (R - L) / tot
    for i, (n, v, c) in enumerate(comp):
        w = v * sc
        gap = 2 if i < len(comp) - 1 else 0
        segs.append(f'<rect class="{c}" x="{x:.1f}" y="34" width="{max(w-gap,1):.1f}" height="26" rx="{4 if i in (0,len(comp)-1) else 0}"><title>{n}：{v:.2f} S$/MWh（{v/tot*100:.1f}%）</title></rect>')
        cx = x + w / 2
        if w > 40:
            labs.append(f'<text class="fig-lab" x="{cx:.1f}" y="27" text-anchor="middle">{n} {v:.2f}</text>')
        else:
            labs.append(f'<text class="fig-lab" x="{x+w:.1f}" y="78" text-anchor="end">{n} {v:.2f}</text>')
        x += w
    stack = (f'<svg class="fig-svg" viewBox="0 0 {W} 86" role="img" aria-label="BVP 五项成本构成">'
             + ''.join(segs) + ''.join(labs) +
             f'<text class="fig-sub" x="{L}" y="12">2021–2022 核定 LRMC 构成（S$/MWh），合计 111.23，燃料约占 52%</text></svg>')
    # carbon steps
    steps = [('2019–2023', 5, 1.85), ('2024–2025', 25, 9.24), ('2026–2027', 45, 16.63)]
    H2, base, top = 150, 120, 26
    mx = 18.0
    bars = []
    for i, (yr, tax, c) in enumerate(steps):
        bx = 70 + i * 170; bh = c / mx * (base - top)
        bars.append(f'<rect class="s1" x="{bx}" y="{base-bh:.1f}" width="64" height="{bh:.1f}" rx="4"><title>{yr}：碳税 S${tax}/t → {c:.2f} S$/MWh</title></rect>'
                    f'<text class="fig-val" x="{bx+32}" y="{base-bh-6:.1f}" text-anchor="middle">{c:.2f}</text>'
                    f'<text class="fig-lab" x="{bx+32}" y="{base+16}" text-anchor="middle">{yr}</text>'
                    f'<text class="fig-sub2" x="{bx+32}" y="{base+30}" text-anchor="middle">碳税 S${tax}/t</text>')
    carbon = (f'<svg class="fig-svg" viewBox="0 0 600 {H2+4}" role="img" aria-label="碳成本阶跃">'
              f'<text class="fig-sub" x="20" y="12">碳成本 = 7.385 GJ/MWh × 0.05003 t/GJ × 碳税（S$/MWh）</text>'
              f'<line class="fig-base" x1="50" x2="590" y1="{base}" y2="{base}"/>' + ''.join(bars) + '</svg>')
    # averaging window timeline (month spans: Q-1 month1..3, then quarter Q)
    M0, MW = 30, 110
    def sx(m): return M0 + (m + 3) * MW   # m=-3,-2,-1 are Q-1 months; m=0 is start of Q
    tl = [f'<line class="fig-base" x1="{sx(-3)}" x2="{sx(1)}" y1="86" y2="86"/>']
    for m in (-3, -2, -1, 0, 1):
        tl.append(f'<line class="fig-tick" x1="{sx(m)}" x2="{sx(m)}" y1="82" y2="90"/>')
    for m, lab in ((-3, 'Q-1 第 1 月'), (-2, 'Q-1 第 2 月'), (-1, 'Q-1 第 3 月'), (0, '季度 Q')):
        tl.append(f'<text class="fig-sub2" x="{sx(m)+MW/2}" y="104" text-anchor="middle">{lab}</text>')
    w0, w1 = sx(-3), sx(-1) + MW * 14 / 30
    tl.append(f'<rect class="s1" x="{w0}" y="28" width="{w1-w0:.1f}" height="14" rx="4"><title>规程均价窗口：上一季度首日至该季第三个月 15 日</title></rect>'
              f'<text class="fig-lab" x="{w0}" y="20">规程窗口：Q-1 首日 → 第 3 月 15 日</text>')
    tl.append(f'<rect class="fig-hatch" x="{sx(-1)}" y="52" width="{MW}" height="12" rx="3"><title>正文“M-1 月”的一种理解：季度开始前一个月</title></rect>'
              f'<text class="fig-sub2" x="{sx(0)+6}" y="62">← 正文“M-1 月”（若理解为季度前一月）</text>')
    pub = sx(0) - MW * 10 / 30
    tl.append(f'<line class="fig-gate" x1="{pub:.1f}" x2="{pub:.1f}" y1="12" y2="92"/>'
              f'<text class="fig-sub2" x="{pub+5:.1f}" y="20">价格公布（季度前 ≥10 天）</text>')
    window = (f'<svg class="fig-svg" viewBox="0 0 640 112" role="img" aria-label="均价窗口对比">' + ''.join(tl) + '</svg>')
    leg = ('<div class="fig-legend">' + ''.join(f'<span><i class="{c}"></i>{n}</span>' for n, _, c in comp) + '</div>')
    return ('<div class="fx-figs"><div class="fig"><div class="fig-t">① 五项成本构成</div>' + leg + stack + '</div>'
            '<div class="fig"><div class="fig-t">② 碳成本随碳税阶跃（已复算）</div>' + carbon + '</div>'
            '<div class="fig"><div class="fig-t">③ 燃料均价窗口：规程与正文的差异（见“待你决定”）</div>' + window + '</div></div>')

# ---------------- MY-1 waterfall ----------------
def my1_fig():
    steps = [('AFA 毛值', 7.45, 'total'), ('KWIE 基金承担', -2.68, 'dec'), ('ECTUA 节省', -0.98, 'dec'), ('AFA 净值', 3.79, 'total')]
    base, top, mx = 130, 26, 8.0
    def y(v): return base - v / mx * (base - top)
    o = [f'<line class="fig-base" x1="40" x2="600" y1="{base}" y2="{base}"/>']
    cur = 0.0
    for i, (n, v, k) in enumerate(steps):
        x = 70 + i * 135
        if k == 'total':
            y0, y1 = y(v), base; cls = 's1'; cur = v
            val = f'{v:.2f}'
        else:
            y0, y1 = y(cur), y(cur + v); cls = 'fig-dec'; cur += v
            val = f'−{abs(v):.2f}'
        o.append(f'<rect class="{cls}" x="{x}" y="{min(y0,y1):.1f}" width="70" height="{abs(y1-y0):.1f}" rx="4"><title>{n}：{val} sen/kWh</title></rect>'
                 f'<text class="fig-val" x="{x+35}" y="{min(y0,y1)-6:.1f}" text-anchor="middle">{val}</text>'
                 f'<text class="fig-lab" x="{x+35}" y="{base+16}" text-anchor="middle">{n}</text>')
        if i < len(steps) - 1:
            o.append(f'<line class="fig-conn" x1="{x+70}" x2="{x+135}" y1="{y(cur):.1f}" y2="{y(cur):.1f}"/>')
    svg = (f'<svg class="fig-svg" viewBox="0 0 620 150" role="img" aria-label="2026 年 12 月 AFA 分解">'
           f'<text class="fig-sub" x="20" y="12">2026 年 12 月（sen/kWh，Single Buyer AFA 页）</text>' + ''.join(o) + '</svg>')
    return '<div class="fx-figs"><div class="fig"><div class="fig-t">AFA 从毛值到净值</div>' + svg + '</div></div>'

FIG_CSS = '''
/* timeline */
.tl{margin:2px 0 10px}
.tl-svg{width:100%;height:auto;display:block;overflow:visible}
.tl-pre-zone{fill:var(--ok-bg)}.tl-post-zone{fill:var(--raw-bg)}
.tl-axis{stroke:var(--border);stroke-width:1}
.tl-tick{stroke:var(--text-sub);stroke-width:1;opacity:.5}
.tl-tl{font-size:10px;fill:var(--text-sub)}
.tl-gate{stroke:var(--accent);stroke-width:2}
.tl-gl{font-size:10.5px;fill:var(--accent);font-weight:600}
.tl-gate2{stroke-dasharray:4 3}.tl-gl2{font-weight:500}
.tl-side{font-size:10px;fill:var(--text-sub)}
.tl-cont{stroke:var(--ok);stroke-width:3;stroke-dasharray:2 3;stroke-linecap:round}
.tl-dot-pre{fill:var(--ok);stroke:var(--surface);stroke-width:2}
.tl-dot-lag{fill:var(--raw);stroke:var(--surface);stroke-width:2}
.tl-dot-unv{fill:var(--surface);stroke:var(--part);stroke-width:2}
.tl-hit{fill:transparent}
.tl-lead{stroke:var(--text-sub);stroke-width:.8;opacity:.45}
.tl-lab{font-size:11px;fill:var(--text)}
.tl-lab-lag{fill:var(--text-sub)}
.tl-lab-unv{fill:var(--part)}
.tl-arrow{fill:var(--ok)}.tl-arrow-post{fill:var(--raw)}
.tl-ev:hover .tl-lead{opacity:1}
.tl-num{font-size:9.5px;font-weight:700;fill:#fff;pointer-events:none}
.tl-num-unv{fill:var(--part)}
.tl-list{display:flex;flex-wrap:wrap;gap:3px 16px;font-size:12.5px;line-height:1.6;margin-top:0}
.tl-item em{font-style:normal;color:var(--text-sub);margin-left:6px;font-size:11.5px}
.tl-item-note{color:var(--part)}
.li-num{display:inline-flex;align-items:center;justify-content:center;width:16px;height:16px;border-radius:50%;font-size:10px;color:#fff;margin-right:5px;vertical-align:1px}
.li-pre{background:var(--ok)}.li-lag{background:var(--raw)}.li-unv{background:transparent;color:var(--part);border:1.5px solid var(--part)}
b.li-sym{background:none!important;border:none!important;font-size:11px;margin-right:5px}
b.li-sym.li-pre{color:var(--ok)}b.li-sym.li-lag{color:var(--raw)}b.li-sym.li-unv{color:var(--part)}
.li-cont{display:inline-block;width:16px;height:3px;margin-right:6px;vertical-align:3px;background:repeating-linear-gradient(90deg,var(--ok) 0 3px,transparent 3px 5px)}
.tl-legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--text-sub);margin:10px 0 0}
.tl-legend i{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:0}
.lg-pre{background:var(--ok)}.lg-lag{background:var(--raw)}.lg-unv{border:2px solid var(--part);width:7px!important;height:7px!important}
.lg-cont{border-radius:0!important;height:3px!important;width:14px!important;background:repeating-linear-gradient(90deg,var(--ok) 0 3px,transparent 3px 5px);vertical-align:2px!important}
/* coverage */
.cv-wrap{margin:4px 0 18px}
.cv-title{font-weight:700;font-size:14px;margin-bottom:4px}
.cv-legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--text-sub);margin-bottom:8px}
.cv-legend i{font-style:normal;margin-right:4px}
.cv-scroll{overflow-x:auto;border:1px solid var(--border);border-radius:10px}
.markdown-body table.cv-table{display:table;border-collapse:collapse;width:100%;font-size:12px;margin:0;min-width:820px}
.markdown-body .cv-table thead{display:table-header-group}.markdown-body .cv-table tbody{display:table-row-group}
.markdown-body .cv-table tr{display:table-row}.markdown-body .cv-table th,.markdown-body .cv-table td{display:table-cell}
.cv-table th{font-weight:600;color:var(--text-sub);background:var(--surface-muted);padding:6px 6px;text-align:center;border-bottom:1px solid var(--border);font-size:11.5px;line-height:1.35}
.cv-table th.cv-m{text-align:left;background:var(--surface);color:var(--text);white-space:nowrap;padding-left:10px;border-right:1px solid var(--border)}
.cv-table td{padding:4px;border-bottom:1px solid var(--border);border-left:1px solid var(--border);text-align:center;vertical-align:middle;width:auto}
.cv-table td.cv-empty{background-color:transparent!important;background:repeating-linear-gradient(135deg,transparent 0 6px,var(--surface-muted) 6px 7px)!important}
.cv-region td{background:var(--surface-muted);font-weight:700;font-size:12px;text-align:left!important;padding:4px 10px!important;color:var(--text-sub)}
a.cv,i.cv{display:inline-block;margin:1px;padding:0 5px;border-radius:4px;font-size:11px;line-height:1.7;text-decoration:none;font-weight:600;font-style:normal;white-space:nowrap}
.cv-hi{background:var(--todo-bg);color:var(--hi)!important}
.cv-mid{background:var(--part-bg);color:var(--mid)!important}
.cv-lo{background:var(--raw-bg);color:var(--lo)!important}
.cv-sec{border:1px dashed var(--border);color:var(--text-sub)!important;font-weight:500}
a.cv:hover{outline:2px solid var(--accent)}
/* figures */
.viz{--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--s5:#ee7fac}
:root[data-theme="dark"] .viz{--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--s5:#e24d8b}
.fx-figs{display:grid;gap:10px;margin:10px 0}
.fig{background:var(--surface);border-radius:8px;padding:10px 12px}
.fig-t{font-size:12.5px;font-weight:600;color:var(--text-sub);margin-bottom:4px}
.fig-svg{width:100%;max-width:680px;height:auto;display:block}
.fig-svg .s1{fill:var(--s1)}.fig-svg .s2{fill:var(--s2)}.fig-svg .s3{fill:var(--s3)}.fig-svg .s4{fill:var(--s4)}.fig-svg .s5{fill:var(--s5)}
.fig-legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12px;color:var(--text-sub)}
.fig-legend i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.fig-legend .s1{background:var(--s1)}.fig-legend .s2{background:var(--s2)}.fig-legend .s3{background:var(--s3)}.fig-legend .s4{background:var(--s4)}.fig-legend .s5{background:var(--s5)}
.fig-lab{font-size:11.5px;fill:var(--text)}
.fig-val{font-size:12px;fill:var(--text);font-weight:600}
.fig-sub{font-size:11px;fill:var(--text-sub)}
.fig-sub2{font-size:10.5px;fill:var(--text-sub)}
.fig-base{stroke:var(--border);stroke-width:1}
.fig-tick{stroke:var(--text-sub);opacity:.6}
.fig-gate{stroke:var(--accent);stroke-width:2}
.fig-conn{stroke:var(--text-sub);stroke-dasharray:3 3;opacity:.7}
.fig-dec{fill:var(--raw);opacity:.55}
.fig-hatch{fill:none;stroke:var(--todo);stroke-width:1.5;stroke-dasharray:4 3}
.fig-svg rect:hover{opacity:.85}
'''


# ---------------- GB-3 figures (data: Elexon LOLPDRM 2024-01 to 2026-11, aggregated by DRM bin, view=final) ----------------
GB3_BINS = [  # drm_left, n, median, p90, max
 (0,1,0.3480266,0.3480266,0.3480266),(500,1,0.1043731,0.1043731,0.1043731),(1000,6,0.0956183,0.13631815,0.1431482),
 (1500,9,0.0383133,0.0497236,0.0505976),(2000,16,0.01513985,0.0254522,0.0267347),(2500,38,0.00371575,0.00821283,0.0127693),
 (3000,48,0.00094755,0.00443478,0.0074635),(3500,59,0.0002544,0.0015753,0.0030502),(4000,80,4.385e-05,0.00113934,0.0016863),
 (4500,122,4.35e-06,0.00030961,0.0008664),(5000,150,2e-07,8.33e-05,0.0003033),(5500,230,0,5.592e-05,0.0001606),
 (6000,259,0,1.812e-05,7e-05),(6500,354,0,9.57e-06,4.02e-05),(7000,450,0,2.51e-06,3.16e-05),(7500,547,0,1.14e-06,1.56e-05),
 (8000,632,0,4.9e-07,4.5e-06),(8500,742,0,2e-07,2.9e-06),(9000,756,0,1e-07,1.3e-06),(9500,909,0,0,5e-07),
 (10000,981,0,0,4e-07),(10500,1107,0,0,1e-07),(11000,1194,0,0,1e-07),(11500,1260,0,0,1e-07)]

def gb3_figs():
    import math
    W, L, R, T0, B = 660, 70, 600, 22, 210
    xmin, xmax = 0, 12000
    ymin, ymax = -7, 0  # log10 LoLP
    def X(v): return L + (v - xmin) / (xmax - xmin) * (R - L)
    def Y(p): return B - (math.log10(p) - ymin) / (ymax - ymin) * (B - T0)
    o = []
    for e in range(ymin, ymax + 1):
        y = Y(10 ** e); rsvp = 6000 * 10 ** e
        lab = f'10<tspan dy="-5" font-size="8">{e}</tspan>' if e else '1'
        o.append(f'<line class="fig-grid" x1="{L}" x2="{R}" y1="{y:.1f}" y2="{y:.1f}"/>'
                 f'<text class="fig-sub2" x="{L-6}" y="{y+4:.1f}" text-anchor="end">{lab}</text>')
        if e in (-5, -3, -1):
            o.append(f'<text class="fig-sub2" x="{R+4}" y="{y+4:.1f}">£{rsvp:g}</text>')
    for v in range(0, 12001, 2000):
        o.append(f'<text class="fig-sub2" x="{X(v):.1f}" y="{B+16}" text-anchor="middle">{v//1000}</text>')
    o.append(f'<line class="fig-base" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    o.append(f'<text class="fig-sub" x="{(L+R)/2}" y="{B+32}" text-anchor="middle">去额定裕度 DRM（GW，500 MW 分箱）</text>')
    o.append(f'<text class="fig-sub" x="{L-6}" y="{T0-8}" text-anchor="end">LoLP</text>')
    o.append(f'<text class="fig-sub" x="{R+4}" y="{T0-8}">RSVP</text>')
    series = [('max', 4, 'q3', '最大值'), ('p90', 3, 'q2', '90% 分位'), ('median', 2, 'q1', '中位数')]
    for name, idx, cls, lab in series:
        pts = [(X(b[0] + 250), Y(b[idx])) for b in GB3_BINS if b[idx] > 0]
        d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        o.append(f'<path class="fig-line {cls}" d="{d}"/>')
        for (x, y), b in zip(pts, [b for b in GB3_BINS if b[idx] > 0]):
            o.append(f'<circle class="fig-pt {cls}" cx="{x:.1f}" cy="{y:.1f}" r="3.2"><title>DRM {b[0]}–{b[0]+500} MW，n={b[1]}，{lab} LoLP={b[idx]:.2e}（RSVP £{b[idx]*6000:.2f}/MWh）</title></circle>')
    # annotation of extreme event
    ax, ay = X(5600), Y(0.2)
    o.append(f'<line class="fig-conn" x1="{X(250)+5:.1f}" y1="{Y(0.348):.1f}" x2="{ax-4:.1f}" y2="{ay-4:.1f}"/>'
             f'<text class="fig-lab" x="{ax:.1f}" y="{ay:.1f}">2024-10-13 SP38（三年最紧）</text>'
             f'<text class="fig-sub2" x="{ax:.1f}" y="{ay+15:.1f}">DRM 239 MW，LoLP 0.35，RSVP £2,088/MWh</text>')
    gx = X(5000)
    o.append(f'<line class="fig-gate" x1="{gx:.1f}" x2="{gx:.1f}" y1="{T0}" y2="{B}" stroke-dasharray="4 3"/>'
             f'<text class="fig-sub2" x="{gx+20:.1f}" y="{Y(1.7e-7):.1f}">DRM &gt; 5 GW：中位数为 0</text>')
    leg = ('<div class="fig-legend"><span><i class="q1"></i>中位数</span><span><i class="q2"></i>90% 分位</span>'
           '<span><i class="q3"></i>最大值</span><span>右侧刻度 RSVP = LoLP × £6,000/MWh</span></div>')
    svg1 = f'<svg class="fig-svg" viewBox="0 0 {W} 250" role="img" aria-label="DRM 与 LoLP 的关系">' + ''.join(o) + '</svg>'
    # coverage strip: two gates
    c = []
    cw, x0 = 11.0, 118
    rows = [('09:20 早盘', 34, lambda sp: sp <= 10), ('15:30 半小时拍卖', 66, lambda sp: True)]
    for lab, y, on in rows:
        c.append(f'<text class="fig-lab" x="{x0-8}" y="{y+15}" text-anchor="end">{lab}</text>')
        for sp in range(1, 49):
            cls = 'cov-on' if on(sp) else 'cov-off'
            tm = f"{(sp-1)//2:02d}:{'30' if sp % 2 == 0 else '00'}"
            c.append(f'<rect class="{cls}" x="{x0+(sp-1)*cw:.1f}" y="{y}" width="{cw-1.5:.1f}" height="22" rx="2"><title>{lab} 闸门前，SP{sp}（{tm}）：{"已有预测" if on(sp) else "无预测"}</title></rect>')
    for sp, lab in ((1, '00:00'), (11, '05:00'), (19, '09:00'), (35, '17:00'), (48, '23:30')):
        c.append(f'<text class="fig-sub2" x="{x0+(sp-1)*cw+cw/2:.1f}" y="104" text-anchor="middle">{lab}</text>')
    c.append(f'<rect class="fig-hatch" x="{x0+34*cw-1:.1f}" y="29" width="{5*cw+1:.1f}" height="64" rx="3"/>'
             f'<text class="fig-sub2" x="{x0+36.5*cw:.1f}" y="22" text-anchor="middle">晚高峰 SP35–39</text>')
    c.append(f'<text class="fig-lab" x="{x0}" y="12">D 日 48 个结算时段，闸门前是否已有 LOLPDRM 预测</text>')
    svg2 = f'<svg class="fig-svg" viewBox="0 0 660 112" role="img" aria-label="两场日前拍卖闸门前的预测覆盖">' + ''.join(c) + '</svg>'
    bias = [('&lt; 3 GW', 71, 1890, 111, 3507), ('3–5 GW', 309, 1753, -563, 3775), ('5–8 GW', 1990, 2013, -200, 3977),
            ('8–12 GW', 7547, 1897, -382, 4128), ('≥ 12 GW', 41137, 1890, -268, 4138)]
    brows = ''.join(f'<tr><td>{a}</td><td class="num">{n:,}</td><td class="num">{m:+,}</td><td class="num">{p:+,}</td><td class="num">{q:+,}</td></tr>' for a, n, m, p, q in bias)
    btbl = ('<table class="fx-sym fig-tbl"><thead><tr><th>临近交割 DRM</th><th class="num">时段数</th><th class="num">偏差中位数（MW）</th>'
            '<th class="num">p10</th><th class="num">p90</th></tr></thead><tbody>' + brows + '</tbody></table>')
    note = ('<div class="fig-note">09:20 早盘：闸门前最后一批约 D-1 08:04 UTC 公布，只覆盖 SP1–10，晚高峰仅 5 / 5,330 个时段有预测。'
            '15:30 半小时拍卖：晚高峰覆盖 99.72%（5,315 / 5,330），闸门前 DRM 与临近交割 DRM 相关系数 0.934。</div>')
    bnote = ('<div class="fig-note">偏差 = 15:30 闸门前 DRM − 临近交割 DRM。各档中位数约 +1.75 至 +2.01 GW：闸门前口径系统性偏宽松。'
             '最紧时段被明显看淡：晚高峰闸门前 DRM 最低 1,677 MW，临近交割最低 239 MW。直接用闸门前 DRM 推算 LoLP 会低估风险。</div>')
    return ('<div class="fx-figs"><div class="fig"><div class="fig-t">① DRM 越小，LoLP 越陡峭地上升（临近交割口径，2024-01 至 2026-11）</div>' + leg + svg1 + '</div>'
            '<div class="fig"><div class="fig-t">② 两场日前拍卖闸门前的覆盖：早盘只到凌晨，15:30 半小时拍卖覆盖全天</div>'
            '<div class="fig-legend"><span><i class="cov-on"></i>闸门前已有预测</span><span><i class="cov-off"></i>闸门前无预测</span></div>' + svg2 + note + '</div>'
            '<div class="fig"><div class="fig-t">⑤ 15:30 闸门前 DRM 系统性偏宽松约 1.9 GW</div>' + btbl + bnote + '</div></div>')

GB3_CSS = """
.viz{--q1:#0b4f8a;--q2:#3a86c8;--q3:#9cc6ea}
:root[data-theme="dark"] .viz{--q1:#9cc6ea;--q2:#5aa0dc;--q3:#2c6aa3}
.fig-grid{stroke:var(--border);stroke-width:.7}
.fig-line{fill:none;stroke-width:2}
.fig-line.q1{stroke:var(--q1)}.fig-line.q2{stroke:var(--q2)}.fig-line.q3{stroke:var(--q3)}
.fig-pt{stroke:var(--surface);stroke-width:1.5}.fig-pt.q1{fill:var(--q1)}.fig-pt.q2{fill:var(--q2)}.fig-pt.q3{fill:var(--q3)}
.fig-legend .q1{background:var(--q1)}.fig-legend .q2{background:var(--q2)}.fig-legend .q3{background:var(--q3)}
.cov-on{fill:var(--ok)}.cov-off{fill:var(--raw-bg);stroke:var(--border);stroke-width:.6}
.fig-legend .cov-on{background:var(--ok)}.fig-legend .cov-off{background:var(--raw-bg);border:1px solid var(--border)}
.fig-note{font-size:12.5px;color:var(--text-sub);margin-top:4px;line-height:1.6}
.fig-pt-small{fill:var(--surface)!important;stroke-width:1.6}.fig-pt-small.q1{stroke:var(--q1)}.fig-pt-small.q2{stroke:var(--q2)}.fig-pt-small.q3{stroke:var(--q3)}
.markdown-body .fig-tbl td,.markdown-body .fig-tbl th{padding:4px 10px!important;font-size:12.5px}
.fig-tbl td.num,.fig-tbl th.num{text-align:right;font-variant-numeric:tabular-nums}
"""


GB3_PRICE = [  # drm_left, n, median, p90, p99  (system price, GBP/MWh)
 (1000,6,1314.24,2900,2900),(1500,9,180,1083.21,2718.32),(2000,16,122.6,2900,2900),(2500,38,125.74,456.5,2900),
 (3000,48,129,302.81,1278.41),(3500,59,135.2,247.85,401.33),(4000,80,129.5,227.55,840.95),(4500,122,122.75,203.03,521.69),
 (5000,150,125.69,189,285.69),(5500,230,117.3,204.44,665.44),(6000,259,114.95,178.78,386.5),(6500,354,116.62,178.43,387.25),
 (7000,450,110.69,178.99,294.74),(7500,547,110,176.3,284.3),(8000,632,108.93,159.97,300),(8500,742,108.54,164.04,273.3),
 (9000,756,106.9,172.72,270),(9500,909,104.9,156.75,257.59),(10000,981,104.12,159,275.58),(10500,1107,105,155.85,287.56),
 (11000,1194,101.03,156.48,260.12),(11500,1260,100.52,159,259.84),(12000,1309,99,149.2,257.95),(12500,1470,98.17,153.08,261.63),
 (13000,1467,96.93,152,260.25),(13500,1589,95,146.9,254.12),(14000,1629,94.5,147,240.8),(14500,1623,94.3,150,248.78),
 (15000,1599,93,142.87,237.05),(15500,1655,93.47,143.46,253.15),(16000,1569,90,140,245.32),(16500,1657,89,140.22,232.5),
 (17000,1736,88.3,139.95,238.99),(17500,1610,86.52,143.03,240.45),(18000,1512,83.83,141.99,218.68),(18500,1537,85,137,234.96),
 (19000,1524,85.51,145,238.19),(19500,1536,83.46,138.95,234.97),(20000,1483,84,134.97,240.2),(20500,1454,79.29,132.97,217.77),
 (21000,1263,78.69,136.99,230),(21500,1316,73.65,127.73,229),(22000,1196,75,131.3,230),(22500,1104,72,126.46,212.9),
 (23000,975,70,127.16,217.71),(23500,847,71.25,127.29,214.82),(24000,832,66.69,125.92,222.47),(24500,802,64.07,122.56,217.5),
 (25000,662,67.78,119.46,206.91),(25500,596,66.21,125,217.57),(26000,561,59.5,115.8,203.16),(26500,548,58.8,123.97,228),
 (27000,419,51.68,118.64,227.23),(27500,389,57.06,120.56,216.56),(28000,372,62.85,119.9,209.9),(28500,302,59.56,118.83,194.92),
 (29000,247,52.74,114.85,195.22),(29500,232,51.49,112.18,179.24)]
GB3_RSVP = [('0', 48915, 87.85, 144.5, 0.942), ('(0, 1]', 1145, 117.9, 174.98, 1.0), ('(1, 10]', 126, 130.07, 250.23, 1.0),
            ('(10, 100]', 61, 139.65, 662.0, 0.984), ('(100, 1000]', 21, 269.0, 2900.0, 0.524), ('> 1000', 1, 180.0, 180.0, 0.0)]

def gb3_price_fig():
    import math
    W, L, R, T0, B = 660, 70, 600, 20, 210
    def X(v): return L + v / 30000 * (R - L)
    lo, hi = math.log10(40), math.log10(3500)
    def Y(p): return B - (math.log10(p) - lo) / (hi - lo) * (B - T0)
    o = []
    for p in (50, 100, 200, 500, 1000, 3000):
        o.append(f'<line class="fig-grid" x1="{L}" x2="{R}" y1="{Y(p):.1f}" y2="{Y(p):.1f}"/>'
                 f'<text class="fig-sub2" x="{L-6}" y="{Y(p)+4:.1f}" text-anchor="end">£{p:,}</text>')
    for v in range(0, 30001, 5000):
        o.append(f'<text class="fig-sub2" x="{X(v):.1f}" y="{B+16}" text-anchor="middle">{v//1000}</text>')
    o.append(f'<line class="fig-base" x1="{L}" x2="{R}" y1="{B}" y2="{B}"/>')
    o.append(f'<text class="fig-sub" x="{(L+R)/2}" y="{B+32}" text-anchor="middle">临近交割 DRM（GW，500 MW 分箱）</text>')
    o.append(f'<text class="fig-sub" x="{L-6}" y="{T0-6}" text-anchor="end">系统价</text>')
    ser = [('p99', 4, 'q3', '99% 分位'), ('p90', 3, 'q2', '90% 分位'), ('median', 2, 'q1', '中位数')]
    for name, idx, cls, lab in ser:
        pts = [(X(b[0] + 250), Y(max(b[idx], 41)), b) for b in GB3_PRICE]
        o.append(f'<path class="fig-line {cls}" d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y, _ in pts) + '"/>')
        for x, y, b in pts:
            small = b[1] < 20
            o.append(f'<circle class="fig-pt {cls}{" fig-pt-small" if small else ""}" cx="{x:.1f}" cy="{y:.1f}" r="{3.2 if not small else 3.6}">'
                     f'<title>DRM {b[0]/1000:g}–{(b[0]+500)/1000:g} GW，n={b[1]}{"（样本少）" if small else ""}，{lab} £{b[idx]:,.2f}/MWh</title></circle>')
    gx = X(3000)
    o.append(f'<line class="fig-gate" x1="{gx:.1f}" x2="{gx:.1f}" y1="{T0}" y2="{B}" stroke-dasharray="4 3"/>'
             f'<text class="fig-sub2" x="{gx+6:.1f}" y="{Y(2600):.1f}">DRM &lt; 3 GW：尾部跳到 £2,900（每档样本 ≤ 38 个）</text>'
             f'<text class="fig-sub2" x="{X(7000):.1f}" y="{Y(66):.1f}">中位数：约 £125（3–5 GW）→ 约 £51（30 GW）</text>')
    svg = f'<svg class="fig-svg" viewBox="0 0 {W} 250" role="img" aria-label="按 DRM 分箱的系统价分布">' + ''.join(o) + '</svg>'
    leg = ('<div class="fig-legend"><span><i class="q1"></i>中位数</span><span><i class="q2"></i>90% 分位</span>'
           '<span><i class="q3"></i>99% 分位</span><span>空心点：该档样本少于 20 个</span></div>')
    rows = ''.join(f'<tr><td>{a}</td><td class="num">{n:,}</td><td class="num">£{m:,.2f}</td><td class="num">£{p:,.2f}</td><td class="num">{s:.0%}</td></tr>'
                   for a, n, m, p, s in GB3_RSVP)
    tbl = ('<table class="fx-sym fig-tbl"><thead><tr><th>官方 RSVP（£/MWh）</th><th class="num">时段数</th><th class="num">系统价中位数</th>'
           '<th class="num">系统价 p90</th><th class="num">系统价 ≥ RSVP 的比例</th></tr></thead><tbody>' + rows + '</tbody></table>')
    note = ('<div class="fig-note">系统价为 Elexon 不平衡结算价（2024-01 至 2026-11 共 51,120 个时段，SSP 与 SBP 全部相等），'
            '不是日前价。RSVP 越高，系统价跟上 RSVP 的比例反而越低：唯一一次 RSVP 超过 £1,000 的时段（2024-10-13 SP38，£2,088）系统价只有 £180。'
            '£2,900 在尾部反复出现，原因未核实。</div>')
    return ('<div class="fx-figs"><div class="fig"><div class="fig-t">③ DRM 收窄时系统价整体抬升，尾部在 3 GW 以下才爆发</div>' + leg + svg + '</div>'
            '<div class="fig"><div class="fig-t">④ RSVP 对系统价的传导很弱</div>' + tbl + note + '</div></div>')
