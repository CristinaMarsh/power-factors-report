import re, html as H
from srcdir import parse_src

SDAC_LIM = '+4,000 / −600 €/MWh'
SDAC_LIM_NOTE = '上限自 2022-05 起为 +4,000；下限自 2026-05-28 交易日起由 −500 调至 −600。ACER 第 02/2026 号决定（2026-02）修订了调整规则，以 NEMO 最新公告为准。'
O831 = 'FERC 第 831 号令框架：报价上限取 $1,000/MWh 与经核实成本中较高者；计算 LMP 时经核实成本报价上限 $2,000/MWh'

def sdac(code, name, nemo, carbon, cards):
    return dict(code=code, name=name, region='欧洲', da=f'SDAC 日前耦合（{nemo}）', gate='D-1 12:00 CET/CEST',
                mtu='15 分钟<sup>①</sup>', lim=SDAC_LIM + '<sup>②</sup>', lim_note='', carbon=carbon, cards=cards)

MARKETS = [
 sdac('DE-LU', '德国-卢森堡', 'EPEX SPOT、Nord Pool 等', 'EU ETS', ['DE-1', 'DE-2', 'DE-3', 'DE-4']),
 sdac('FR', '法国', 'EPEX SPOT、Nord Pool 等', 'EU ETS', ['FR-1', 'FR-2', 'FR-3', 'FR-4']),
 sdac('NL', '荷兰', 'EPEX SPOT、Nord Pool 等', 'EU ETS + 国家发电最低碳价（见 NL-3）', ['NL-1', 'NL-2', 'NL-3']),
 sdac('BE', '比利时', 'EPEX SPOT、Nord Pool 等', 'EU ETS', ['BE-1', 'BE-2', 'BE-3', 'BE-4']),
 sdac('ES', '西班牙', 'OMIE', 'EU ETS', ['ES-1', 'ES-2', 'ES-3', 'ES-4']),
 sdac('IT', '意大利', 'GME 等', 'EU ETS', ['IT-1', 'IT-2', 'IT-3', 'IT-4', 'IT-5']),
 sdac('DK', '丹麦', 'Nord Pool、EPEX SPOT 等', 'EU ETS', ['DK-1', 'DK-2']),
 sdac('FI', '芬兰', 'Nord Pool、EPEX SPOT 等', 'EU ETS', ['FI-1', 'FI-2', 'FI-3']),
 sdac('NO', '挪威', 'Nord Pool、EPEX SPOT 等', 'EU ETS（经欧洲经济区参与）', ['NO-1', 'NO-2']),
 sdac('SE', '瑞典', 'Nord Pool、EPEX SPOT 等', 'EU ETS', ['SE-1', 'SE-2', 'SE-3']),
 dict(code='GB', name='英国', region='欧洲', da='本地拍卖：EPEX 60 分钟、N2EX 小时、EPEX 30 分钟',
      gate='D-1 09:20 / 09:50 / 15:30（英国当地时间）', mtu='60 分钟（09:20、09:50）；30 分钟（15:30）',
      lim='EPEX：60 分钟 −9,000 至 +9,000 £/MWh；30 分钟 −500 至 +6,000 £/MWh', lim_note='据 EPEX SPOT 交易手册（2024-07），2026 版待复核。',
      carbon='UK ETS + 碳价支持税 £18/tCO2（至 2028-04，见 GB-2）', cards=['GB-1', 'GB-2', 'GB-3', 'GB-4', 'GB-5'],
      extra='备用稀缺价 RSVP = LoLP × £6,000/MWh（见 GB-3）'),
 dict(code='CAISO', name='美国加州', region='美国', da='CAISO 日前市场（DAM）', gate='D-1 10:00 PT', mtu='60 分钟',
      lim='软上限 $1,000 / 硬上限 $2,000 /MWh', lim_note='2021 年按 FERC 第 831 号令实施；CAISO 曾讨论将软上限升至 $2,000，现值待复核。',
      carbon='加州总量控制与交易，LMP 含温室气体分量（见 CA-2）', cards=['CA-1', 'CA-2', 'CA-3', 'CA-4', 'CA-5']),
 dict(code='NYISO', name='美国纽约', region='美国', da='NYISO 日前市场（DAM）', gate='D-1 05:00 ET', mtu='60 分钟',
      lim=O831, lim_note='NYISO 现行实施细节待复核。', carbon='RGGI 区域温室气体倡议（见 NY-1）', cards=['NY-1', 'NY-2', 'NY-3', 'NY-4']),
 dict(code='SPP', name='美国西南电力库', region='美国', da='SPP 日前市场（DA Market）', gate='D-1 09:30 CPT', mtu='60 分钟',
      lim=O831, lim_note='SPP 现行实施细节待复核。', carbon='无区域碳价', cards=['SPP-1', 'SPP-2', 'SPP-3', 'SPP-4'],
      extra='运行备用需求曲线 ORDC（见 SPP-1）'),
 dict(code='JP', name='日本', region='亚洲', da='JEPX 一日前市场（スポット）', gate='D-1 10:00 JST', mtu='30 分钟（48 コマ）',
      lim='待核', lim_note='', carbon='待核', cards=['JP-1', 'JP-2', 'JP-3', 'JP-4', 'JP-5']),
 dict(code='MY', name='马来西亚（半岛）', region='亚洲', da='非竞价市场：Single Buyer 日前调度（D-1 初版）', gate='D-1 初版调度', mtu='30 分钟',
      lim='不适用', lim_note='', carbon='待核', cards=['MY-1', 'MY-2', 'MY-3'], extra='自动燃料调整 AFA 按月浮动（见 MY-1）'),
 dict(code='SG', name='新加坡', region='亚洲', da='无日前市场：NEMS 实时市场', gate='实时，约 T-65 分钟', mtu='30 分钟',
      lim='报价上限 S$4,500/MWh，另设临时价格上限 TPC', lim_note='见 SG-4；TPC 现行参数待核。',
      carbon='碳税 S$45/tCO2e（2026–2027，见 SG-1）', cards=['SG-1', 'SG-2', 'SG-3', 'SG-4'], extra='归属合约价 VCP 按季核定（见 SG-1）'),
]

def market_table():
    rows = []
    last = None
    for m in MARKETS:
        if m['region'] != last:
            rows.append(f'<tr class="mk-region"><td colspan="7">{m["region"]}</td></tr>'); last = m['region']
        def cell(v, cls=''):
            c = 'mk-todo' if v.startswith('待核') else cls
            return f'<td class="{c}">{v}</td>'
        lim = m['lim'] + (f'<span class="mk-note">{m["lim_note"]}</span>' if m['lim_note'] else '')
        extra = f'<span class="mk-note">{m["extra"]}</span>' if m.get('extra') else ''
        cards = ' '.join(f'<a class="cv cv-lo" href="#f-{c}">{c}</a>' for c in m['cards'])
        rows.append(f'<tr><th class="mk-m">{m["name"]}<span class="mk-code">{m["code"]}</span></th>'
                    f'<td>{m["da"]}{extra}</td><td>{m["gate"]}</td><td>{m["mtu"]}</td>'
                    f'<td class="{"mk-todo" if m["lim"].startswith("待核") else ""}">{lim}</td>'
                    f'{cell(m["carbon"])}<td class="mk-cards">{cards}</td></tr>')
    head = '<tr><th>市场</th><th>日前市场与运营方</th><th>闸门</th><th>时段粒度</th><th>日前价格上下限</th><th>碳价机制</th><th>相关因子</th></tr>'
    notes = ('<div class="mk-src"><b>①</b> SDAC 自 2025-10-01 交割日起改为 15 分钟时段，同时仍可提交 30 分钟与 60 分钟产品。'
             '<b>②</b> ' + SDAC_LIM_NOTE + '</div>')
    srcs = ('<div class="mk-src">核对来源：SDAC 15 分钟时段与闸门见 SDAC/NEMO 2025-10-01 公告及 Nord Pool 说明；SDAC 价格上下限见 NEMO 委员会 2022-04、2022-09 与 2026-05-07 公告；'
            '英国三场拍卖时间见 EPEX SPOT 与 Modo Energy 市场说明；美国价格上限见 FERC 第 831 号令及 CAISO 2021 年实施文件；其余项目引自本报告各因子卡片。“待核”表示本次未找到可靠官方来源。</div>')
    return ('<section class="ref" id="market-ref"><h2 id="sec-market-ref">市场机制速查：17 个市场</h2>'
            '<p class="ov-lead">各市场日前交易的基本规则一表对照。时间均为当地时间，2026-12 口径；点“相关因子”跳到对应卡片。</p>'
            f'<div class="mk-wrap"><table class="mk-table"><thead>{head}</thead><tbody>{"".join(rows)}</tbody></table></div>{notes}{srcs}</section>')

# ---------------- data source directory ----------------
NAME_FIX = {'E-S6': 'EPEX SPOT 日内指数（经 EEX 数据商店）', 'NY-4': 'EIA Today in Energy Daily Prices', 'SG-4': 'EMC NEMS 价格页与数据订阅',
            'E-S1': 'JAO Core 潮流耦合发布工具', 'FI-3': 'Fingrid Open Data API 等', 'ES-2': 'ENTSO-E 透明度平台 15.1（及 REE ESIOS）',
            'IT-2': 'ENTSO-E 透明度平台 15.1（及 GME/IPEX PIP）', 'SE-2': 'ENTSO-E A81 与 Svenska kraftnät', 'ES-3': '西班牙各流域 SAIH（datos.gob.es 聚合）'}
ACCESS_FIX = {'E-S6': '商业订阅', 'FI-3': '免费注册取 key', 'ES-4': '免费注册取 key'}
COST_FIX = {'E-S6': '商业', 'FI-3': '免费（另有商业替代）'}

def directory(card_src, rows_meta):
    """card_src: {fid: html of 公开数据源 field}; rows_meta: {fid: (market name, region)}"""
    trs = []
    for fid, html in card_src.items():
        r = parse_src(fid, html)
        name = H.unescape(NAME_FIX.get(fid, r['name']))
        access = ACCESS_FIX.get(fid, r['access'])
        cost = COST_FIX.get(fid, r['cost'])
        url = r['urls'][0] if r['urls'] else ''
        link = f'<a href="{H.escape(url)}" target="_blank" rel="noopener">{H.escape(re.sub(r"^https?://(www\.)?", "", url).split("/")[0])}</a>' if url else '—'
        mname, region = rows_meta[fid]
        acls = {'免注册': 'b-ok', '免费注册取 key': 'b-der', '商业订阅': 'b-todo'}.get(access, 'b-raw')
        ccls = {'免费': 'b-ok', '商业': 'b-todo'}.get(cost, 'b-part' if '商业' in cost else 'b-raw')
        trs.append(
          f'<tr data-region="{region}" data-access="{access}" data-cost="{"paid" if cost == "商业" else ("mixed" if "商业" in cost else "free")}" '
          f'data-q="{H.escape((fid + " " + mname + " " + name + " " + r["raw"]).lower())}">'
          f'<td class="t-mkt">{mname}</td><td class="t-id"><a href="#f-{fid}">{fid}</a></td>'
          f'<td class="ds-name">{H.escape(name)}<details class="ds-more"><summary>原文</summary><div>{html}</div></details></td>'
          f'<td><span class="badge {acls}">{access}</span></td><td><span class="badge {ccls}">{cost}</span></td><td class="ds-link">{link}</td></tr>')
    api = r'''<div class="ds-api"><div class="ds-api-h">已验证的接口示例（Elexon，免 key，BSC Open Data Licence）</div>
<pre><code># LOLPDRM（失负荷概率与去额定裕度）：普通端点单次最多 12 小时；stream 端点可按月拉取
curl "https://data.elexon.co.uk/bmrs/api/v1/datasets/LOLPDRM?publishDateTimeFrom=2026-11-01T00:00Z&amp;publishDateTimeTo=2026-11-01T12:00Z&amp;format=csv"
curl "https://data.elexon.co.uk/bmrs/api/v1/datasets/LOLPDRM/stream?publishDateTimeFrom=2026-11-01T00:00:00Z&amp;publishDateTimeTo=2026-12-01T00:00:00Z"

# 系统价（含 ReserveScarcityPrice）：只能按结算日逐日请求，不支持日期区间
curl "https://data.elexon.co.uk/bmrs/api/v1/balancing/settlement/system-prices/2026-11-30?format=csv"</code></pre>
<div class="ds-api-note">以上三个请求已用于下载 2024-01 至 2026-11 的全量数据并与官方 CSV 抽查一致。系统价端点只返回每个时段最新一次结算运行的结果。</div></div>'''
    filt = '''<div class="ov-filters ds-filters">
    <div class="fgrp" data-key="region"><span>地区</span><button class="on" data-v="">全部</button><button data-v="欧洲">欧洲</button><button data-v="美国">美国</button><button data-v="亚洲">亚洲</button></div>
    <div class="fgrp" data-key="access"><span>访问</span><button class="on" data-v="">全部</button><button data-v="免注册">免注册</button><button data-v="免费注册取 key">免费注册取 key</button><button data-v="公开网页/文件">公开网页/文件</button><button data-v="商业订阅">商业订阅</button></div>
    <div class="fgrp" data-key="cost"><span>费用</span><button class="on" data-v="">全部</button><button data-v="free">免费</button><button data-v="mixed">免费 + 商业替代</button><button data-v="paid">商业</button></div>
    <input class="ds-search" id="dsSearch" type="search" placeholder="搜索平台、市场或关键词，如 ENTSO-E、水文">
    <span class="ov-count" id="dsCount"></span></div>'''
    return ('<section class="ref" id="data-dir"><h2 id="sec-data-dir">数据源目录：72 个因子的取数入口</h2>'
            '<p class="ov-lead">每个因子对应的主要数据平台、访问方式与费用。访问方式与费用按报告原文归类：“公开网页/文件”表示报告未注明需要注册；点“原文”可看到更新频率、历史深度与许可条款的完整说明。使用前请以平台现行条款为准。</p>'
            + api + filt +
            '<div class="ov-table-wrap ds-wrap"><table class="ov-table ds-table"><colgroup><col style="width:84px"><col style="width:66px"><col><col style="width:118px"><col style="width:132px"><col style="width:170px"></colgroup>'
            '<thead><tr><th>市场</th><th>因子</th><th>主要数据平台</th><th>访问方式</th><th>费用</th><th>入口</th></tr></thead>'
            f'<tbody id="dsBody">{"".join(trs)}</tbody></table></div></section>')

REF_CSS = '''
.ref{background:var(--surface);border:1px solid var(--border);border-radius:14px;padding:22px 24px;margin:0 0 30px;box-shadow:var(--shadow)}
.markdown-body .ref h2{margin:0 0 6px;border:none;padding:0;font-size:20px}
.mk-wrap{overflow-x:auto;border:1px solid var(--border);border-radius:10px;margin-top:12px}
.markdown-body table.mk-table{display:table;border-collapse:collapse;width:100%;min-width:0;font-size:12.5px;margin:0}
.markdown-body .mk-table thead{display:table-header-group}.markdown-body .mk-table tbody{display:table-row-group}
.markdown-body .mk-table tr{display:table-row}.markdown-body .mk-table th,.markdown-body .mk-table td{display:table-cell}
.mk-table thead th{background:var(--surface-muted);color:var(--text-sub);font-weight:600;font-size:12px;text-align:left;padding:7px 10px;border-bottom:1px solid var(--border);white-space:nowrap}
.mk-table td,.mk-table th.mk-m{padding:7px 10px;border-bottom:1px solid var(--border);vertical-align:top;line-height:1.55;width:auto}
.mk-table th.mk-m{text-align:left;white-space:nowrap;font-weight:600;background:var(--surface)}
.mk-code{display:block;font-size:11px;color:var(--text-sub);font-weight:500}
.mk-note{display:block;font-size:11.5px;color:var(--text-sub);margin-top:2px}
.mk-todo{color:var(--part)}
.mk-region td{background:var(--surface-muted);font-weight:700;color:var(--text-sub);padding:4px 10px!important}
.mk-cards{width:132px}
.mk-cards a.cv{margin:1px}
.mk-src{font-size:12px;color:var(--text-sub);margin-top:8px;line-height:1.6}
.ds-api{background:var(--surface-muted);border:1px solid var(--border);border-radius:10px;padding:10px 14px;margin:12px 0}
.ds-api-h{font-weight:700;font-size:13px;margin-bottom:6px}
.ds-api pre{margin:0;overflow-x:auto;background:var(--surface);border-radius:8px;padding:10px 12px;font-size:12px;line-height:1.6}
.ds-api-note{font-size:12px;color:var(--text-sub);margin-top:6px}
.ds-search{font:inherit;font-size:12.5px;padding:4px 10px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--text);min-width:260px}
.ds-wrap{max-height:560px}
.ds-table td{vertical-align:top!important}
.ds-name{line-height:1.5}
.ds-more{margin-top:2px}
.ds-more>summary{cursor:pointer;font-size:11.5px;color:var(--text-sub);list-style:none}
.ds-more>summary::before{content:"▸ "}.ds-more[open]>summary::before{content:"▾ "}
.ds-more>summary::-webkit-details-marker{display:none}
.ds-more>div{font-size:12px;color:var(--text-sub);line-height:1.65;padding:4px 0 2px;white-space:normal;word-break:break-word}
.ds-link a{color:var(--accent);text-decoration:none;font-size:12px;word-break:break-all}
@media (max-width:760px){.markdown-body table.mk-table{min-width:900px}.ref{padding:16px 14px}.ds-search{min-width:0;width:100%}}
'''

REF_JS = r'''
(function(){
  var body=document.getElementById('dsBody'); if(!body) return;
  var st={region:'',access:'',cost:''}, q='';
  var cnt=document.getElementById('dsCount');
  function apply(){
    var n=0;
    body.querySelectorAll('tr').forEach(function(tr){
      var ok=(!st.region||tr.dataset.region===st.region)&&(!st.access||tr.dataset.access===st.access)&&(!st.cost||tr.dataset.cost===st.cost)&&(!q||tr.dataset.q.indexOf(q)!==-1);
      tr.style.display=ok?'':'none'; if(ok) n++;
    });
    cnt.textContent='显示 '+n+' / '+body.children.length;
  }
  document.querySelectorAll('.ds-filters .fgrp').forEach(function(g){
    g.addEventListener('click',function(e){var b=e.target.closest('button'); if(!b) return;
      g.querySelectorAll('button').forEach(function(x){x.classList.remove('on')}); b.classList.add('on'); st[g.dataset.key]=b.dataset.v; apply();});
  });
  document.getElementById('dsSearch').addEventListener('input',function(e){q=e.target.value.trim().toLowerCase(); apply();});
  apply();
})();
'''
