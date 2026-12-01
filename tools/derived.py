GH = 'https://github.com/'
R543 = 'https://eur-lex.europa.eu/eli/reg/2013/543/oj'
IPCC = 'https://www.ipcc-nggip.iges.or.jp/public/2006gl/vol2.html'

def gh(repo, sha, path, label=None):
    url = f'{GH}{repo}/blob/{sha}/{path}'
    return f'<a href="{url}" target="_blank" rel="noopener">{label or repo + " · " + path.split("/")[-1]}</a>'

OBS = ('jo20ow/Obsyd', '02aa33e7ed')
QZ = ('qauzal/german-power-merit-order', '0e852dc7e6')
BN = ('blakenimmo/uk-power-price-model', '8481ba35af')
EPF = ('jeslago/epftoolbox', '47d6e0629f')
PFM = ('runyao-yu/PriceFM', '102d58ca23')
NEG = ('Mohammadrezarefaei/german-dayahead-negative-price-classification', 'b0c9697c64')

# gate: pre / mix / lag ; each item: id, name, gate, gate_note, eq (display tex list), sym, meaning, use, markets, overlap, src, check
ITEMS = [
 dict(id='DV-1', name='预测剩余负荷及其所处的供给曲线区段', gate='mix',
  gate_note='日前负荷预测按欧盟 543/2013 第 6.2(b) 条须在日前闸门前 2 小时公布；风光日前预测按第 14.2 条最晚 18:00（布鲁塞尔时间；英国转化版为 17:00）公布，晚于 12:00 闸门，能否在闸门前拿到取决于各 TSO 的实际发布时刻，需逐市场核对。',
  eq=[r'\hat R_t=\hat L_t-\hat W_t-\hat S_t', r'\hat R^{GB}_t=\hat L^{T}_t-\hat W_t'],
  sym=[(r'\hat L_t', '交割时段 t 的日前负荷预测（MW）'), (r'\hat W_t,\ \hat S_t', '风电、光伏日前出力预测（MW）'), (r'\hat L^{T}_t', '英国输电网口径需求预测；分布式光伏已体现为输电需求下降，不再重复扣减')],
  meaning='剩余负荷是负荷扣除风光之后必须由可调度机组（火电、水电、进口）满足的部分。它直接决定边际机组落在供给曲线的哪一段。',
  use='同一 GW 的变化在不同区段对价格的影响差别很大：英国 2025 年半小时数据中，剩余需求低于约 12 GW 时价格塌陷（其中 38% 为负价），15 至 35 GW 由燃机定价、斜率平缓，约 38 GW 以上峰荷机组进场、价格陡升。建模时宜用分段线性或样条，而不是单一线性项；分段节点需按市场单独标定。',
  markets='全部有风光预测的市场；BE-1、ES-2 已在本市场使用该量',
  src=[gh(*OBS, 'backend/situation/physical.py'), gh(*BN, 'README.md', 'blakenimmo/uk-power-price-model · README（英国分段结果与输电口径说明）'), gh(*NEG, 'README.md', 'german-dayahead-negative-price-classification · README（德国口径）')],
  check='公式与三个仓库代码或说明一致；英国分段阈值来自单一仓库对 2025 年数据的拟合，仅作量级参考。'),
 dict(id='DV-2', name='风光占比与分区自适应“枯风枯光”标记', gate='mix', gate_note='依赖 DV-1 中的风光与负荷日前预测，时点同 DV-1。',
  eq=[r's_t=\dfrac{\hat W_t+\hat S_t}{\hat L_t}', r'\mathrm{DF}_{z,d}=\mathbb 1\!\left[s_{z,d}<0.15\ \wedge\ s_{z,d}<Q_{0.02}\!\left(s_{z,\,m(d)}\right)\ \wedge\ \operatorname{med}(s_z)\ge 0.10\right]'],
  sym=[(r's_t', '风光出力占负荷比例'), (r'Q_{0.02}(s_{z,m(d)})', '该分区历史上同一日历月日度占比的 2% 分位数（至少 60 个同月样本）'), (r'\operatorname{med}(s_z)', '该分区全部历史的占比中位数；低于 10% 说明风光装机太小，标记不适用')],
  meaning='占比本身是连续特征；标记只在“对这个分区、这个月份而言确实罕见”的低风光日才触发，避免把挪威、瑞士这类水电区天天标成枯风。',
  use='连续占比 s 直接入模；标记适合做尾部情形的哑变量或样本加权。原项目在 30 个适用分区、约 5.5 年数据上校准，触发率约 1.4% 的分区日，德国约每个冬季 6 天。',
  markets='欧洲各分区（风光装机中位占比 ≥ 10% 的分区）',
  src=[gh(*OBS, 'backend/power/dunkelflaute.py'), gh(*OBS, 'backend/signals/detectors/power.py')],
  check='三重条件与阈值按仓库代码逐项核对；阈值是该项目的经验标定，不是官方定义。'),
 dict(id='DV-3', name='强迫停运容量占装机比例', gate='pre', gate_note='按欧盟 543/2013 第 15.2 条，计划停运须在决定后 1 小时内、实际可用容量变化须在变化后 1 小时内公布，闸门前已发生的停运均可得；分母装机容量为年度数据。',
  eq=[r'u_{z}=\dfrac{\sum_{i\in\mathcal F_z}\left(C^{nom}_i-C^{avail}_i\right)}{C^{inst}_z}'],
  sym=[(r'\mathcal F_z', '分区 z 内正在进行的强迫停运事件（ENTSO-E A77，businessType A54；剔除已撤回版本，只取每个事件最新修订）'), (r'C^{nom}_i,\ C^{avail}_i', '机组额定容量与停运期间可用容量（MW）'), (r'C^{inst}_z', '分区装机容量（ENTSO-E A68，最新年度）')],
  meaning='同样 1 GW 停运，在德国（约 295 GW 装机）只是噪声，在丹麦 DK2（约 5 GW）就是紧急事件。按装机归一化后，各分区的数值才能相互比较。',
  use='比例与绝对量同时入模。原项目的告警阈值为 3%（且 ≥ 300 MW）和 8%（且 ≥ 500 MW）。注意 A71 发布单元清单只覆盖约 100 MW 以上机组，不能替代 A68 做分母。',
  markets='欧洲；本报告 BE-2、IT-2、FI-1、NO-2、SE-1 已列出原始停运量，本项是对它们的归一化',
  src=[gh(*OBS, 'backend/signals/detectors/power.py'), gh(*OBS, 'backend/power/entsoe_outages.py')],
  check='计算与阈值按仓库代码核对；A68 只覆盖约一半欧洲分区（原项目 2026-07 统计为 19/37），缺失时只能用绝对量。'),
 dict(id='DV-4', name='水库蓄水相对历年同周区间的位置', gate='lag', gate_note='ENTSO-E A72 水库蓄水为周度数据，按欧盟 543/2013 第 16.2(d) 条于该周之后第三个工作日公布（原项目实测常见滞后约两周），只能用历史值。',
  eq=[r'b_{w}=\dfrac{E_w-\min_{k}E_{w-52k}}{\max_{k}E_{w-52k}-\min_{k}E_{w-52k}}'],
  sym=[(r'E_w', '最新一周的蓄水量（MWh）'), (r'E_{w-52k}', '第 k 个往年同一 ISO 周的蓄水量（按 364 天回推，容许 ±4 天匹配），k = 1, 2, …')],
  meaning='蓄水有强季节性，春季融雪期用滚动窗口会把每年的正常上升都判成异常；与往年同周比较才能看出今年偏丰还是偏枯。b < 0 表示低于历年最低，b > 1 表示高于历年最高。',
  use='水电是储存的能量，蓄水偏离季节区间会抬高或压低整个供给曲线的水价（水的机会成本）。至少需要 3 个往年样本，否则不计算。',
  markets='NO、SE、FI 及其他有 A72 数据的水电分区；本报告 NO-1、ES-3 已有原始库容，本项是季节归一化',
  src=[gh(*OBS, 'backend/power/entsoe_hydro.py')],
  check='比较方法按仓库代码核对；原项目只输出低于、处于、高于区间三档，此处的连续比例 b 是同一区间的线性归一化写法。'),
 dict(id='DV-5', name='机组短期边际成本与燃料切换碳价', gate='mix',
  gate_note='用 D-2 结算价可在闸门前算出；D-1 结算价晚于 12:00 闸门，只能用历史值。若要用闸门前的盘中报价，通常需要商业数据源。',
  eq=[r'\mathrm{SRMC}_i=\dfrac{P^{fuel}_{f(i)}+e_{f(i)}\,P^{CO_2}}{\eta_i}+c^{VOM}_i',
      r'P^{CO_2,*}=\dfrac{\left(P^{g}/\eta_g+c^{VOM}_g\right)-\left(P^{c}/\eta_c+c^{VOM}_c\right)}{e_c/\eta_c-e_g/\eta_g}'],
  sym=[(r'P^{fuel}_{f}', '燃料价（€/MWh 热值），煤价需按汇率与热值从 $/t 换算'), (r'e_f', '燃料排放因子（tCO2/MWh 热值）：天然气约 0.202，烟煤约 0.341，对应 IPCC 2006 缺省值 56.1 与 94.6 tCO2/TJ'), (r'\eta_i,\ c^{VOM}_i', '机组效率与可变运维成本'), (r'P^{CO_2,*}', '使某台燃机与某台煤机成本相等的碳价')],
  meaning='SRMC 是机组每多发 1 MWh 的成本；把各类机组的 SRMC 排序就是简化的供给曲线。切换碳价说明碳价要到多少，燃机才比煤机便宜。',
  use='当前碳价与切换碳价之差衡量气煤排序的稳定程度：差值接近零时，气价或碳价的小幅变动就会改变边际机组，价格对燃料价格的敏感度跳变。原项目发现燃机定价小时数稳定在 42% 至 57%，而燃机耗气量减半，说明“谁定价”与“烧多少气”是两回事。',
  markets='欧洲有气煤并存的市场（DE、NL、IT、ES 等）；英国另加 CPS；美国可用 NY-1 的 RGGI 碳成本',
  src=[gh(*QZ, 'merit_order.ipynb'), f'<a href="{IPCC}" target="_blank" rel="noopener">IPCC 2006 国家温室气体清单指南 第 2 卷 第 1 章 表 1.4</a>'],
  check='两条公式按仓库代码核对（该仓库在代码里用断言校验了燃机与煤机 SRMC）。效率与运维成本为该项目假设，需按市场替换。另一仓库 Obsyd 的“clean spark spread”注释与实现不符：实际未扣碳成本，引用时注意。'),
 dict(id='DV-6', name='跨境净进口（计划交换）', gate='lag', gate_note='日前计划交换（ENTSO-E A09）来自日前出清结果，闸门后才产生；实际潮流更晚。预测 D 日时只能用 D-1 及更早的值。',
  eq=[r'N_t=\sum_{j}I_{j\to z,t}-\sum_{j}E_{z\to j,t}'],
  sym=[(r'I_{j\to z,t},\ E_{z\to j,t}', '分区 z 与相邻分区 j 之间的进口与出口（MW）')],
  meaning='净进口为正说明本区依赖外部电力，边际价格更多由邻区决定；持续净出口通常对应本区低价。',
  use='PriceFM 的零样本设定把进出口总量只作为历史输入（截止到 D-1 12:00），不对 D 日做预测输入，正是这一时点约束的写法。闸门前可用的替代量是 E-S1、E-S2 的潮流域参数和 JP-1 的空容量。',
  markets='欧洲各分区；日本可用 JP-1 的连系线计划潮流',
  src=[gh(*PFM, 'src/PriceFM_Plus/zs_data.py')],
  check='输入定义与信息截止时点按仓库代码核对。'),
]

LAGS = ('<div class="dv-recipe"><div class="dv-recipe-h">“只用历史值”的因子怎么进模型：epftoolbox 的 LEAR 输入结构</div>'
        '<p>开源基准 epftoolbox（Lago 等，2021，Applied Energy）给出了日前电价模型的标准输入：价格取 D-1、D-2、D-3、D-7 四天的全部时段；每个外生变量取 D、D-1、D-7 三天，外加星期哑变量。'
        '闸门后才公布的因子只能放进 D-1 及更早的位置；闸门前可得的预测量（负荷、风光预测）才可以放进 D 日位置。本页“时点”标签对应的就是这条规则。</p>'
        f'<div class="dv-src">来源：{gh(*EPF, "epftoolbox/models/_lear.py")}（Apache-2.0）</div></div>')

GLAB = {'pre': ('闸门前可得', 'g-pre'), 'mix': ('部分可得', 'g-mix'), 'lag': ('只用历史值', 'g-lag')}

def derived_section(mark):
    cards = []
    for it in ITEMS:
        lab, cls = GLAB[it['gate']]
        eqs = ''.join(f'<div class="dv-eq">{mark(e, True)}</div>' for e in it['eq'])
        sym = ''.join(f'<tr><td class="dv-s">{mark(a, False)}</td><td>{b}</td></tr>' for a, b in it['sym'])
        srcs = '；'.join(it['src'])
        cards.append(
          f'<div class="dv-card" id="d-{it["id"]}"><div class="dv-head"><span class="dv-id">{it["id"]}</span><span class="dv-name">{it["name"]}</span>'
          f'<span class="chip {cls}">{lab}</span></div>'
          f'<div class="dv-gate">{it["gate_note"]}</div>{eqs}'
          f'<table class="dv-sym"><tbody>{sym}</tbody></table>'
          f'<div class="dv-row"><b>含义</b>{it["meaning"]}</div><div class="dv-row"><b>用法</b>{it["use"]}</div>'
          f'<div class="dv-row"><b>适用</b>{it["markets"]}</div>'
          f'<div class="dv-row dv-meta"><b>来源</b>{srcs}</div><div class="dv-row dv-meta"><b>核对</b>{it["check"]}</div></div>')
    return ('<section class="ref" id="derived"><h2 id="sec-derived">派生因子候选：开源项目里的做法</h2>'
            '<p class="ov-lead">以下 6 项不在报告原有的 72 个因子里，而是把已有的公开数据再加工一步。它们取自 GitHub 上正在维护的开源项目，公式均按仓库代码逐行核对，链接固定到核对时的提交版本。'
            '这些项目大多是个人作品，阈值与参数是作者的经验标定，不是官方标准；未声明许可证的仓库只引用其方法，不复制代码。</p>'
            + LAGS + '<div class="dv-grid">' + ''.join(cards) + '</div></section>')

DV_CSS = '''
.dv-recipe{background:var(--surface-muted);border:1px solid var(--border);border-radius:10px;padding:10px 14px;margin:12px 0 16px;font-size:13px;line-height:1.7}
.dv-recipe p{margin:4px 0}.dv-recipe-h{font-weight:700}
.dv-src,.dv-meta{font-size:12px;color:var(--text-sub)}
.dv-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(440px,1fr));gap:14px}
.dv-card{border:1px solid var(--border);border-radius:12px;padding:14px 16px;background:var(--surface);font-size:13px;line-height:1.7;min-width:0}
.dv-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px}
.dv-id{font-weight:700;color:var(--accent);background:var(--accent-bg,var(--surface-muted));border-radius:6px;padding:1px 7px;font-size:12.5px}
.dv-name{font-weight:700;font-size:14.5px}
.dv-gate{font-size:12px;color:var(--text-sub);margin-bottom:4px}
.dv-eq{overflow-x:auto;padding:4px 0}
.markdown-body table.dv-sym{display:table;width:100%;border-collapse:collapse;margin:4px 0 6px;font-size:12.5px}
.markdown-body .dv-sym tbody{display:table-row-group}.markdown-body .dv-sym tr{display:table-row;background:none!important;border:none}
.markdown-body .dv-sym td{display:table-cell;border:none;border-top:1px solid var(--border);padding:3px 6px;vertical-align:top}
.dv-sym td.dv-s{white-space:nowrap;width:1%}
.dv-row{margin-top:4px}.dv-row b{display:inline-block;min-width:36px;margin-right:6px;color:var(--text-sub);font-weight:600}
.dv-row a{color:var(--accent);word-break:break-all}
@media (max-width:760px){.dv-grid{grid-template-columns:1fr}}
'''
