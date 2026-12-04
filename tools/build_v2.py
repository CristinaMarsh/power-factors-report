import re, json, subprocess, sys, html as H
sys.path.insert(0, '/tmp/work')
from fx2 import X
from revise import R as REV
from ref import market_table, directory, REF_CSS, REF_JS
from derived import derived_section, DV_CSS
from visuals import timeline, LEGEND, coverage, sg1_figs, my1_fig, gb3_figs, gb3_price_fig, FIG_CSS, GB3_CSS

SRC = sys.argv[1] if len(sys.argv) > 1 else '/tmp/work/src_original.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/power-factors-report/index.html'
s = open(SRC, encoding='utf-8').read()
s = s.replace('\u73b0\u7f51', '\u57fa\u7840\u6570\u636e\u96c6')
card_src, rows_meta = {}, {}

# ---------- math rendering ----------
tex_items = []
def mark(tex, disp):
    tex_items.append([tex, disp]); return f'\u0001{len(tex_items)-1}\u0002'
def inl(txt):
    return re.sub(r'\[\[(.+?)\]\]', lambda m: mark(m.group(1), False), txt)

# ---------- helpers ----------
MARKET = [('E-S', '欧洲共用'), ('DE', '德国'), ('FR', '法国'), ('GB', '英国'), ('NL', '荷兰'), ('BE', '比利时'),
          ('ES', '西班牙'), ('IT', '意大利'), ('DK', '丹麦'), ('FI', '芬兰'), ('NO', '挪威'), ('SE', '瑞典'),
          ('US-S', '美国共用'), ('CA', 'CAISO'), ('NY', 'NYISO'), ('SPP', 'SPP'), ('JP', '日本'), ('MY', '马来西亚'), ('SG', '新加坡')]
REGION = {'E-S': '欧洲', 'DE': '欧洲', 'FR': '欧洲', 'GB': '欧洲', 'NL': '欧洲', 'BE': '欧洲', 'ES': '欧洲', 'IT': '欧洲',
          'DK': '欧洲', 'FI': '欧洲', 'NO': '欧洲', 'SE': '欧洲', 'US-S': '美国', 'CA': '美国', 'NY': '美国', 'SPP': '美国',
          'JP': '亚洲', 'MY': '亚洲', 'SG': '亚洲'}
def market_of(fid):
    for p, name in MARKET:
        if re.fullmatch(re.escape(p) + r'-?\d+', fid):
            return p, name
    raise ValueError(fid)

STATUS = {'ok': ('已核', 'b-ok'), 'part': ('部分核对', 'b-part'), 'todo': ('待核', 'b-todo'),
          'der': ('派生特征', 'b-der'), 'raw': ('无需计算', 'b-raw')}
GATE_OVERRIDE = {'E-S6': (True, True), 'GB-1': (True, False), 'US-S2': (True, False), 'NL-2': (True, True), 'GB-3': (True, True),
                 'FI-3': (True, True), 'NO-2': (True, True), 'SPP-4': (True, True), 'JP-4': (False, True), 'MY-2': (True, False)}
UNV_OVERRIDE = {'GB-1': True, 'JP-4': True, 'MY-2': True}
COST_OVERRIDE = {'FI-3': 'free', 'E-S6': 'paid'}

def text(x):
    return re.sub('<[^>]+>', '', x)

def priority_levels(p):
    lv = re.findall(r'(?:^|/\s*)(高|中|低)(?=（|\s|$|，)', text(p).strip())
    out = []
    for l in lv:
        if l not in out: out.append(l)
    return out or ['?']

def formula_block(fid):
    d = X[fid]
    st = d['status']; lab, cls = STATUS[st]
    if st == 'raw':
        chk = f'<span class="fx-note">{inl(d["check"])}</span>' if d.get('check') else ''
        return (f'<div class="fx fx-compact"><span class="fx-label">计算</span><span class="badge {cls}">{lab}</span>'
                f'<span>{inl(d["meaning"])}</span>{chk}</div>')
    parts = [f'<div class="fx fxs-{st}"><div class="fx-head"><span class="fx-label">计算公式</span><span class="badge {cls}">{lab}</span></div>']
    if d.get('meaning'):
        parts.append(f'<p class="fx-mean"><b>含义</b>{inl(d["meaning"])}</p>')
    if d.get('eq'):
        parts.append('<div class="fx-eqs">' + ''.join(f'<div class="fx-eq">{mark(e, True)}</div>' for e in d['eq']) + '</div>')
    if d.get('sym'):
        rows = ''.join(f'<tr><td class="c-sym">{mark(a, False)}</td><td>{inl(b)}</td><td class="c-unit">{inl(c)}</td></tr>' for a, b, c in d['sym'])
        parts.append(f'<table class="fx-sym"><thead><tr><th>符号</th><th>含义</th><th>单位 / 取值</th></tr></thead><tbody>{rows}</tbody></table>')
    if fid == 'SG-1': parts.append(sg1_figs())
    if fid == 'MY-1': parts.append(my1_fig())
    if fid == 'GB-3': parts.append(gb3_figs()); parts.append(gb3_price_fig())
    if d.get('use'):
        parts.append(f'<p class="fx-use"><b>预测中怎么用</b>{inl(d["use"])}</p>')
    if d.get('check'):
        open_ = ' open' if st == 'todo' else ''
        parts.append(f'<details class="fx-check"{open_}><summary>出处与核对说明</summary><p>{inl(d["check"])}</p></details>')
    parts.append('</div>')
    return ''.join(parts)

# ---------- transform factor blocks ----------
rows = []
def card(m):
    title_html, ol = m.group(1), m.group(2)
    title = text(title_html)
    fid = title.split('：')[0].replace('因子', '').strip()
    name = title.split('：', 1)[1].strip()
    lis = re.findall(r'<li(?: class="[^"]*")?>(.*?)</li>', ol, re.S)
    d = {}
    for li in lis:
        k, v = text(li).split('：', 1)[0], li.split('：', 1)[1] if '：' in li else li
        d[k] = v
    revised = {}
    for field, mode, payload, reason in REV.get(fid, []):
        old = d[field]
        if mode == 'replace_all':
            new = payload
        elif mode == 'sub':
            assert payload[0] in old, (fid, field)
            new = old.replace(payload[0], payload[1])
        else:
            new, k = re.subn(payload[0], payload[1], old, flags=re.S)
            assert k == 1, (fid, field)
        d[field] = new
        revised[field] = (old, reason)
    t_pub = text(revised['因子名称与发布时点'][0] if '因子名称与发布时点' in revised else d['因子名称与发布时点'])
    pre = bool(re.search('闸门前已公布|早已公布|闸门前可得|闸门前已|闸门前实时可用|均已公布|早于.{0,30}闸门', t_pub))
    lag = bool(re.search('滞后特征|仅作滞后', t_pub))
    if fid in GATE_OVERRIDE: pre, lag = GATE_OVERRIDE[fid]
    unv = UNV_OVERRIDE.get(fid, '未证实' in t_pub)
    pri = priority_levels(d['建议优先级'])
    if fid == 'GB-3': pri = ['\u4e2d', '\u9ad8']
    com = '商业源' in title or '商业源' in text(d['建议优先级'])
    free = ('免费' in text(d['公开数据源']) or COST_OVERRIDE.get(fid) == 'free') and COST_OVERRIDE.get(fid) != 'paid'
    cost = ('免费 + 部分商业' if free else '商业源') if com else '免费'
    mk, mname = market_of(fid)
    fst = X[fid]['status']

    chips = []
    pcls = {'高': 'p-hi', '中': 'p-mid', '低': 'p-lo'}
    if fid == 'GB-3':
        chips.append('<span class="chip p-mid">优先级 中</span>')
        chips.append('<span class="chip p-hi">15:30 半小时拍卖：高</span>')
        chips.append('<span class="chip p-lo">09:20/09:50 早盘：只用历史值</span>')
    else:
        chips.append('<span class="chip ' + pcls.get(pri[0], '') + '">优先级 ' + ' / '.join(pri) + '</span>')
    if pre and lag: chips.append('<span class="chip g-mix" title="部分字段闸门前公布，其余字段闸门后才公布，只能用历史值">部分字段闸门前可得</span>')
    elif pre: chips.append('<span class="chip g-pre">闸门前可得</span>')
    elif lag: chips.append('<span class="chip g-lag">闸门后公布，只用历史值</span>')
    if unv: chips.append('<span class="chip g-unv">' + ('部分时点未证实' if (pre or lag) else '发布时点未证实') + '</span>')
    chips.append(f'<span class="chip c-cost">{cost}</span>')

    def row(k, field, cls=''):
        v = d[field]
        if field in revised:
            old, reason = revised[field]
            v = (f'<span class="rev-tag">v2 修订</span>{v}<details class="rev-old"><summary>修订原因与原版表述</summary>'
                 f'<p class="rev-why">{reason}</p><div class="rev-orig">{old}</div></details>')
            cls += ' frow-rev'
        return f'<div class="frow {cls}"><div class="fk">{k}</div><div class="fv">{v}</div></div>'
    body = [row('发布时点', '因子名称与发布时点'), row('影响机制', '电价影响机制')]
    more = [row('公开数据源', '公开数据源'), row('与基础数据集差别', '\u548c\u5df2\u6709\u6570\u636e\u7684\u5dee\u522b'), row('优先级理由', '建议优先级')]

    card_src[fid] = d['公开数据源']; rows_meta[fid] = (mname, REGION[mk])
    rows.append(dict(rev=bool(revised), fid=fid, name=name, mk=mk, mname=mname, region=REGION[mk], pri=pri, pre=pre, lag=lag, unv=unv, cost=cost, fst=fst))
    gate_attr = 'pre' if pre else ('lag' if lag else 'na')
    return (f'<section class="fcard viz" id="f-{fid}" data-fid="{fid}">'
            f'<div class="fcard-head"><span class="fid">{fid}</span><h4>{name}</h4></div>'
            f'<div class="fmeta"><span class="f-mkt">适用：{text(d["适用市场"]).rstrip("。")}</span>{"".join(chips)}</div>{timeline(fid)}'
            f'<div class="fbody">{"".join(body)}{formula_block(fid)}'
            f'<details class="fmore"><summary>数据源 · 与基础数据集差别 · 优先级理由</summary>{"".join(more)}</details></div>'
            f'</section>')

s2, n = re.subn(r'<h4><strong>(因子 [^<]+)</strong></h4>\s*<ol>(.*?)</ol>', card, s, flags=re.S)
assert n == 72, n
assert set(r['fid'] for r in rows) == set(X), set(X) ^ set(r['fid'] for r in rows)

# ---------- overview ----------
def cnt(f): return sum(1 for r in rows if f(r))
stats = [
  (cnt(lambda r: '高' in r['pri']), '个因子含高优先级'),
  (cnt(lambda r: r['pre']), '个全部或部分闸门前可得'),
  (cnt(lambda r: r['cost'] == '免费'), '个完全免费'),
  (cnt(lambda r: r['fst'] in ('ok', 'part', 'todo', 'der')), '个需计算或派生'),
  (cnt(lambda r: r['fst'] == 'ok'), '个公式已核'),
]
stat_html = ''.join(f'<div class="stat"><div class="stat-n">{a}</div><div class="stat-l">{b}</div></div>' for a, b in stats)

decide = [
  ('GB-3', '按两场拍卖重新定级：总体“中”，15:30 半小时拍卖“高”',
   '依据 Elexon LOLPDRM 与系统价三年全量数据：早盘闸门前不覆盖晚高峰，15:30 闸门前覆盖 99.72%；RSVP 对系统价传导弱。英国分析机构（Modo、LCP Enact 相关报道）与 NESO 均把 LoLP/DRM 主要用作日内与尾部预警，且日前成交集中在较早闭市的拍卖。'),
  ('SG-1', '气价均价窗口更正为“上一季度首日至该季第三个月 15 日”', '依据 EMA 2023–2028 归属合约计算规程第 3.2.1.1 条。'),
  ('JP-5', '“価格感応度”更正为虚拟系统价，不再写作 dP/dQ', '依据 JEPX《価格感応度について》。'),
  ('SG-4', '删去早期转图时被截断的一句残文', '所引 EMC 数据订阅页本次无法访问，无法还原，不作猜补。'),
]
todo_ids = '、'.join(f'<a href="#f-{r["fid"]}">{r["fid"]}</a>' for r in rows if r['fst'] == 'todo')
dec_html = ''.join(
  f'<li><div class="d-title">{(f"<a href=\'#f-{f}\'>{f}</a> " if f else "")}{t}</div><div class="d-body">{b}</div></li>'
  for f, t, b in decide)

trs = []
for r in rows:
    pcls = {'高': 'p-hi', '中': 'p-mid', '低': 'p-lo'}.get(r['pri'][0], '')
    gk = ('mix' if r['lag'] else 'pre') if r['pre'] else ('lag' if r['lag'] else 'na')
    gate = {'pre': '闸门前可得', 'mix': '部分可得', 'lag': '只用历史值', 'na': '未证实'}[gk]
    lab, cls = STATUS[r['fst']]
    trs.append(
      f'<tr data-region="{r["region"]}" data-pri="{"".join(r["pri"])}" data-gate="{gk}" data-fx="{r["fst"]}">'
      f'<td class="t-mkt">{r["mname"]}</td><td class="t-id"><a href="#f-{r["fid"]}">{r["fid"]}</a></td>'
      f'<td class="t-name"><a href="#f-{r["fid"]}" title="{H.escape(r["name"])}">{r["name"]}</a></td>'
      f'<td><span class="chip {pcls}">{" / ".join(r["pri"])}</span></td><td class="t-gate">{gate}</td>'
      f'<td class="t-cost">{r["cost"]}</td><td><span class="badge {cls}">{lab}</span></td></tr>')

overview = f'''
<section class="ov" id="overview">
  <h2 id="sec-overview">速览：72 个增量因子</h2>
  <p class="ov-lead">每个因子按“优先级 · 是否闸门前可得 · 费用 · 公式状态”四个维度归类。点表格行跳到对应因子卡片；卡片里先看发布时点、影响机制和计算公式，数据源等细节默认折叠。文中“基础数据集”指报告假定各市场已具备的常规数据（价格、负荷、风光出力与预测等），各市场的具体范围见对应段落。“时点”一栏分三档：<b>闸门前可得</b>指日前闸门前已能拿到交割日 D 的数值；<b>部分可得</b>指一部分字段闸门前公布，另一部分闸门后才公布；<b>只用历史值</b>指数据在闸门后才公布，预测时只能用 D-1 及更早已公布的值（即机器学习里的滞后特征）。每张卡片顶部的时点条把该因子各项数据的公布时刻画在相对日前闸门的时间轴上：</p>
  {LEGEND}
  <div class="stats">{stat_html}</div>
  <div class="decide">
    <div class="decide-h">v2 修订记录（{len(decide)} 处，正文原文保留在各卡片的折叠框，原版已归档）</div>
    <ol>{dec_html}</ol>
    <div class="d-todo">仍待补资料：{todo_ids} 的公式或关键参数未能在所引来源中核对到，已留空。</div>
  </div>
  {coverage(rows)}
  <div class="ov-filters">
    <div class="fgrp" data-key="region"><span>地区</span><button class="on" data-v="">全部</button><button data-v="欧洲">欧洲</button><button data-v="美国">美国</button><button data-v="亚洲">亚洲</button></div>
    <div class="fgrp" data-key="pri"><span>优先级</span><button class="on" data-v="">全部</button><button data-v="高">含高</button><button data-v="中">含中</button><button data-v="低">含低</button></div>
    <div class="fgrp" data-key="gate"><span>时点</span><button class="on" data-v="">全部</button><button data-v="pre">闸门前可得</button><button data-v="mix">部分可得</button><button data-v="lag">只用历史值</button></div>
    <div class="fgrp" data-key="fx"><span>公式</span><button class="on" data-v="">全部</button><button data-v="ok">已核</button><button data-v="part">部分核对</button><button data-v="todo">待核</button><button data-v="der">派生</button><button data-v="raw">无需计算</button></div>
    <span class="ov-count" id="ovCount"></span>
  </div>
  <div class="ov-table-wrap">
    <table class="ov-table"><colgroup><col style="width:84px"><col style="width:66px"><col><col style="width:78px"><col style="width:104px"><col style="width:116px"><col style="width:92px"></colgroup><thead><tr><th>市场</th><th>编号</th><th>因子</th><th>优先级</th><th>时点</th><th>费用</th><th>公式</th></tr></thead>
    <tbody id="ovBody">{"".join(trs)}</tbody></table>
  </div>
</section>
'''
# insert overview right before the report <h1> title (after dashboard banner)
anchor = '<h1><strong>欧美及亚太 17 个电力市场日前电价预测增量公开因子与数据源核查报告</strong></h1>'
assert anchor in s2
s2 = s2.replace(anchor, overview + market_table() + directory(card_src, rows_meta) + derived_section(mark) + anchor, 1)

# remove the v1 inline formula CSS block is harmless; add v2 CSS
css = open('/tmp/work/v2.css', encoding='utf-8').read() + FIG_CSS + GB3_CSS + REF_CSS + DV_CSS + '.lang-switch{margin-left:8px;font-size:12px;font-weight:600;padding:2px 9px;border:1px solid var(--border);border-radius:999px;color:var(--accent);text-decoration:none;white-space:nowrap}.lang-switch:hover{background:var(--surface-muted)}'
i = s2.find('</style>'); s2 = s2[:i] + css + s2[i:]

# version switch + filter script
s2 = s2.replace('<span class="brand-tag">2026-11 口径</span>',
                '<span class="brand-tag">2026-11 口径</span><span class="brand-tag v2tag">v2</span><a class="lang-switch" href="en.html" hreflang="en" lang="en">EN</a>', 1)

js = open('/tmp/work/v2.js', encoding='utf-8').read() + REF_JS
i = s2.rfind('</body>'); s2 = s2[:i] + '<script>' + js + '</script>' + s2[i:]

# ---------- render math ----------
json.dump(tex_items, open('/tmp/work/tex2.json', 'w'))
subprocess.run(['node', '/tmp/work/render.js', '/tmp/work/tex2.json', '/tmp/work/mml2.json'], check=True)
mml = json.load(open('/tmp/work/mml2.json'))
s2 = re.sub('\u0001(\\d+)\u0002', lambda m: mml[int(m.group(1))], s2)
assert '\u0001' not in s2
open(OUT, 'w', encoding='utf-8').write(s2)
print('ok', len(rows), len(tex_items), [ (a,b) for a,b in stats])
