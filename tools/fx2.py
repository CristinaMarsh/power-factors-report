# v2 formula content. Inline math: [[...]], display math: ⟪...⟫ (only inside 'eq' list items, which are always display)
# status: ok / part / todo  (calculated quantity)  ;  raw (no calculation)  ;  der (research-derived feature, defined in report text)

X = {}

def raw(note='', check=''):
    return {'status': 'raw', 'meaning': note, 'check': check}

# ---------------- Europe shared ----------------
X['E-S1'] = dict(status='part',
  meaning='RAM 是某条关键线路（CNEC）在扣除安全裕度和“基础潮流”之后，还能留给跨区交易的输电空间；RAM 越小，跨区价差越容易被拉开。',
  eq=['RAM_k^{bv}=F_{max,k}-FRM_k-F_{0,Core,k}+AMR_k',
      'RAM_k+F_{uaf,k}\\ge 0.7\\,F_{max,k}',
      '\\sum_z PTDF_{k,z}\\,NP_z\\le RAM_k',
      'p_A-p_B=\\sum_k \\mu_k\\,(PTDF_{k,A}-PTDF_{k,B})'],
  sym=[('RAM_k','线路 k 留给跨区交易的剩余可用裕度','MW'),
       ('F_{max,k}','线路 k 最大允许潮流','MW'),
       ('FRM_k','潮流可靠性裕度（预测误差缓冲）','MW'),
       ('F_{0,Core,k}','无 Core 内商业交换时的基础潮流','MW'),
       ('AMR_k','为满足 70% 最低裕度而做的上调','MW'),
       ('F_{uaf,k}','Core 区域外交换造成的潮流','MW'),
       ('PTDF_{k,z}','竞价区 z 净注入 1 MW 时流过线路 k 的比例','无量纲'),
       ('NP_z','竞价区 z 的净头寸（净出口）','MW'),
       ('\\mu_k','线路 k 约束的影子价格（D-1 13:30 才公布）','EUR/MWh')],
  use='闸门前可用 [[RAM_k/F_{max,k}]] 衡量关键断面紧张度；影子价格 [[\\mu_k]] 晚于闸门，只能做滞后特征。',
  check='前两式出自 ACER Decision 10/2026 附件 II（Core 日前容量计算方法第四次修订）第 17–19 条，另有 [[0.2F_{max}]] 绝对下限；第三式是潮流域的标准写法；第四式是 FBMC 优化的对偶关系，对应正文“价差等于影子价格按 PTDF 差值加权之和”，属理论推导，不是 Core 发布文件中的公式。AMR 的完整 max(·) 表达式未逐字复核，未列出。')

X['E-S2'] = dict(status='part',
  meaning='与 Core 相同的潮流域概念：线路剩余裕度限制北欧各分区之间的净头寸组合。',
  eq=['\\sum_z PTDF_{k,z}\\,NP_z\\le RAM_k'],
  sym=[('RAM_k','线路 k 剩余可用裕度','MW'),('PTDF_{k,z}','分区 z 对线路 k 的潮流分布因子','无量纲'),('NP_z','分区净头寸','MW')],
  use='同 E-S1，可构造 [[RAM_k/F_{max,k}]] 紧张度。',
  check='Nordic 方法中 RAM 的分解式与 Core 口径不同，本次未取得 Nordic RSC 方法文件原文，RAM 分解式待核。')

X['E-S3'] = raw('联合拍卖直接给出各国边际出清价和需求量，直接使用。')
X['E-S4'] = raw('aFRR/mFRR 容量价和 eSett 不平衡价是官方结算结果，直接使用。', 'eSett 不平衡价的计算规则未核对。')
X['E-S5'] = dict(status='der',
  meaning='库存和注采量直接取 AGSI+ 字段；日净注采量用库存差表示。',
  eq=['\\Delta S_t=S_t-S_{t-1}'],
  sym=[('S_t','第 t 个气日的储气库存量（gasInStorage）','TWh')],
  use='[[\\Delta S_t]] 为正表示净注气，为负表示净采气；冬季持续净采气且填充率偏低时，气价和电价上行压力加大。',
  check='填充率字段 full（%）为官方直接发布，分母口径未对 AGSI+ data-definition 页复核。')
X['E-S6'] = dict(status='der',
  meaning='日内 ID3 指数与日前价之差，反映交割前 3 小时市场对日前出清价的修正方向。',
  eq=['s_t=P^{ID3}_t-P^{DA}_t'],
  sym=[('P^{ID3}_t','时段 t 的 EPEX ID3 指数','EUR/MWh'),('P^{DA}_t','同一时段日前出清价','EUR/MWh')],
  use='只能用前几日的 [[s_t]] 做滞后动量特征。',
  check='ID1/ID3 指数本身的成交时间窗与加权方式未对 EPEX 官方页复核，指数定义待核。')

# ---------------- DE ----------------
X['DE-1'] = raw('THE 气价指数直接使用。', 'THE 指数的计算规则未核对。')
X['DE-2'] = raw('招标出清价和需求量直接使用。')
X['DE-3'] = dict(status='der',
  meaning='显式拍卖出清价反映市场对德瑞价差的预期；与次日实际价差比较可衡量预期偏差。',
  eq=['s_t=P^{CH}_t-P^{DE}_t'],
  sym=[('P^{CH}_t,\\;P^{DE}_t','瑞士、德国同一时段日前价','EUR/MWh')],
  use='出清价本身直接入模；[[s_t]] 只能滞后使用。')
X['DE-4'] = dict(status='todo',
  meaning='NRV Saldo 和再调度量直接使用；reBAP 是德国统一不平衡结算价。',
  check='reBAP 由 BNetzA 规定的多步骤公式计算（平衡能量成本、加价及上下限规则），本次未取得现行规定原文，公式暂空。')

# ---------------- FR ----------------
X['FR-1'] = raw('招标出清价与投标覆盖率直接使用。')
X['FR-2'] = raw('河道径流与水温直接使用。')
X['FR-3'] = raw('显式拍卖出清价与分配量直接使用。')
X['FR-4'] = dict(status='der',
  meaning='同一交割时段在 D-1 与 D-2 两版负荷预测之间的变化，即负荷预测被上修或下修了多少。',
  eq=['\\Delta L_t=\\hat L^{(D-1)}_t-\\hat L^{(D-2)}_t'],
  sym=[('\\hat L^{(D-k)}_t','D-k 日发布的、对时段 t 的负荷预测','MW')],
  use='[[\\Delta L_t>0]] 表示负荷上修，冬季更可能把边际机组推入气电或燃油区间。ISP/BEWAP 不平衡价直接滞后使用。',
  check='ISP/BEWAP 的 RTE 计算规则未核对。')

# ---------------- GB ----------------
X['GB-1'] = raw('NBP SAP 和 NTS 流量直接使用。', 'SAP 的成交加权口径未对 National Gas 定义复核。')
X['GB-2'] = dict(status='part',
  meaning='英国燃机每发 1 MWh 电需要承担的碳成本，由 UK ETS 配额价和 CPS 两部分相加。',
  eq=['c^{CO_2}_t=\\frac{EF_{gas}}{\\eta}\\,\\big(P^{UKA}_t+CPS\\big)'],
  sym=[('P^{UKA}_t','UK ETS 拍卖出清价','£/tCO2'),
       ('CPS','碳价支持税，维持至 2028 年 4 月取消','£18/tCO2'),
       ('EF_{gas}','天然气单位热量排放因子','tCO2/MWh 热值，研究设定'),
       ('\\eta','燃机发电效率','研究设定')],
  use='与 NBP 气价一起构成英国 CCGT 边际成本的代理变量。',
  check='CPS 取值与取消时间依据 HM Treasury 2026-04-16 声明；[[EF_{gas}]] 与 [[\\eta]] 正文未给出，不代填。')
X['GB-3'] = dict(status='ok',
  meaning='备用稀缺价 = 系统缺电的概率 × 每 MWh 缺电造成的社会损失。去额定裕度（DRM）越小，缺电概率（LoLP）越大，不平衡价的尾部风险越高，日前报价随之抬高。',
  eq=['RSVP_j=LoLP_j\\times VoLL_j',
      'DRM_j=Z_j-CR_j,\\qquad Z_j=\\sum_i CAP_{ij}\\,AV_i+\\sum_i W^{fcst}_{ij}',
      'CR_j=NDF_j+StationLoad_j+IC^{export}_j+LLR-STOR^{NBM}_j',
      'LoLP_j=\\Pr\\big(Z_j-CR_j<0\\big)'],
  sym=[('RSVP_j','结算期 j 的备用稀缺价','£/MWh'),
       ('LoLP_j','结算期 j 的失负荷概率','0–1'),
       ('VoLL_j','失负荷价值，2018-11-01 起','£6,000/MWh'),
       ('DRM_j','去额定裕度：可用发电减去容量需求','MW'),
       ('CAP_{ij}\\,AV_i','常规机组 i 的容量乘可用率','MW'),
       ('W^{fcst}_{ij}','风电机组预测出力','MW'),
       ('CR_j','容量需求：需求预测 + 厂用电 + 净出口 + 最大单一故障备用 − 非 BM STOR','MW'),
       ('LLR','最大单一故障备用（Largest Loss Reserve）','MW')],
  use='分两场拍卖使用。15:30 半小时拍卖：闸门前已有 D 日全天 DRM 剖面（晚高峰覆盖 99.72%，与临近交割 DRM 相关 0.934），可直接入模，但它系统性偏宽松约 1.9 GW，宜做偏差校正，或用相对排序而非绝对值，不宜据此直接推算 LoLP。09:20 早盘：晚高峰没有闸门前预测，只用滞后特征（如前一日同时段或晚高峰最小 DRM）。DRM 与系统价在全区间单调相关（中位数约 £51 升到 £125），低于 3 GW 尾部才跳到 £2,900；RSVP 对系统价传导很弱，宜当尾部风险指标。另可构造风电修正 [[\\Delta W_t=W_t^{08{:}30}-W_t^{16{:}30/23{:}30\\,(D-2)}]]。',
  check='闸门口径：NESO 说明 DRM 按日前、8、4、2、1 小时剖面发布；用 LOLPDRM 全量数据按两个闸门分别取最后一批核对覆盖率与偏差。NESO 曾在运营透明度论坛提到日前预测“often over pessimistic”，但 2024-01 至 2026-11 的数据显示 15:30 口径整体偏宽松，二者口径与时段不同，以本数据为准。数据复算：用交割前最后一次公布的 LoLP 乘 £6,000 复算官方 RSVP，50,269 个可比时段中 99.99% 绝对差小于 £0.01（仅 6 个时段差 ≥ £0.01，最大 £1.57），确认官方 RSVP 即取该时点的 LoLP。RSVP 定义见 BSC Section T3.13 与 Elexon 术语表，无 LoLP 时 RSVP = 0；VoLL 取值见 Ofgem P305 决定。DRM、CR 与 LoLP 见 Elexon LoLP 计算方法说明 §3.4、§5.2、§6.2（动态 LoLP 中常规机组按二项分布、风电按 Laplace 分布）。LLR 等常数（1,260 MW、0.68、0.55）出自 2015 年 V1.0，现行 V3.0（2024-10-01 生效）正文未能读取，常数不代填。')
X['GB-4'] = raw('显式拍卖出清价与分配量直接使用。')
X['GB-5'] = raw('EAC 出清结果、OPMR 与 DFS 直接使用。')

# ---------------- NL / BE ----------------
X['NL-1'] = raw('显式拍卖出清价与分配量直接使用。')
X['NL-2'] = raw('容量出清价与 Merit Order List 直接使用。')
X['NL-3'] = dict(status='part',
  meaning='EU ETS 价格低于法定最低价时，荷兰对发电排放补征差额税，税率不低于零。',
  eq=['\\tau_y=\\max\\big(0,\\;P^{min}_y-P^{ETS}_y\\big)'],
  sym=[('\\tau_y','第 y 年国家补充碳税率','EUR/tCO2'),
       ('P^{min}_y','第 y 年法定最低碳价','EUR/tCO2，见正文'),
       ('P^{ETS}_y','法规采用的 EU ETS 参考价','EUR/tCO2')],
  use='当前 EUA 远高于最低价，[[\\tau_y=0]]；该因子主要在 EUA 深跌情景下起作用。',
  check='机制依据《Wet minimum CO2-prijs elektriciteitsopwekking》；[[P^{ETS}_y]] 的具体定义（预期价或均价、取值窗口）未核对到现行条文。工业碳税的基准线规则未核对。')
X['BE-1'] = dict(status='der',
  meaning='D-1 11:00 版预测相对初版的修正量，以及由此算出的剩余负荷。',
  eq=['\\Delta \\hat X_t=\\hat X_t^{11{:}00}-\\hat X_t^{init}',
      '\\hat L^{res}_t=\\hat L_t-\\hat W_t-\\hat S_t'],
  sym=[('\\hat X_t','风电、光伏或负荷的预测值','MW'),('\\hat L_t,\\;\\hat W_t,\\;\\hat S_t','负荷、风电、光伏预测','MW')],
  use='剩余负荷越高，越需要火电边际出清。')
X['BE-2'] = raw('不可用容量直接使用。')
X['BE-3'] = raw('显式拍卖出清价与分配量直接使用。')
X['BE-4'] = raw('不平衡价、系统不平衡量与激活量直接滞后使用。', 'Elia 不平衡价的 alpha 加价规则未核对。')

# ---------------- ES / IT ----------------
X['ES-1'] = raw('MIBGAS 直接发布 PVB 价和 PVB–TTF 价差（按名称理解为 PVB 减 TTF，与正文“贴水为负”一致）。', '价差方向未对 MIBGAS 方法文件逐字复核。')
X['ES-2'] = dict(status='todo', meaning='停运容量直接使用。', check='正文“有效剩余负荷空间”没有给出计算口径，不代拟，公式暂空。')
X['ES-3'] = raw('库容与入库径流直接使用。')
X['ES-4'] = dict(status='der',
  meaning='OMIE 供给曲线在出清点附近的斜率：电量变动 1 MWh 会让价格变动多少。',
  eq=['\\beta_t\\approx\\frac{\\Delta P}{\\Delta Q}\\Big|_{Q^*_t}'],
  sym=[('Q^*_t','时段 t 的出清量','MWh'),('\\beta_t','出清点附近的离散斜率','EUR/MWh²')],
  use='斜率越陡，风光预测误差对价格的冲击越大；曲线次日才公布，只能滞后使用。',
  check='研究构造的指标，不是 OMIE 官方指标；aFRR、技术约束与 SRAD 数据直接使用。')
X['IT-1'] = raw('分区输电限额与约束直接使用。')
X['IT-2'] = raw('不可用容量与 MSD 数据直接使用。')
X['IT-3'] = raw('显式拍卖出清价与分配量直接使用。')
X['IT-4'] = dict(status='part',
  meaning='PSV 气价日度参考指数：17:15–17:30 窗口内相关合约成交价的平均。',
  eq=['IG_d=\\frac{1}{N}\\sum_{n=1}^{N}p_n'],
  sym=[('p_n','窗口内第 n 笔 Day-Ahead 或周末合约成交价','EUR/MWh'),('N','窗口内成交笔数','笔')],
  use='D-2 收盘的指数在 D-1 闸门前可用，阶梯对齐到小时。',
  check='按正文（来源 227）描述写出；算术平均还是成交量加权平均未对 GME 方法说明复核。')
X['IT-5'] = raw('雪水当量与水文站观测直接使用。')

# ---------------- Nordics ----------------
X['DK-1'] = raw('显式拍卖出清价与分配量直接使用。')
X['DK-2'] = raw('容量价、aFRR 价与气网平衡价直接使用。')
X['FI-1'] = raw('不可用容量直接使用。')
X['FI-2'] = dict(status='der',
  meaning='两种预测修正：相邻两日 12:00 日版之间的变化，以及闸门前滚动版相对当日日版的变化。',
  eq=['\\Delta^{(1)}_t=\\hat X^{D-1,12{:}00}_t-\\hat X^{D-2,12{:}00}_t',
      '\\Delta^{(2)}_t=\\hat X^{12{:}45}_t-\\hat X^{12{:}00}_t'],
  sym=[('\\hat X_t','风电或负荷预测','MW')],
  use='临近 13:00 EET 闸门的风电下修或负荷上修会推高净负荷。')
X['FI-3'] = raw('投标量、PICASSO 价、LFC 状态与水文数据直接使用。')
X['NO-1'] = raw('径流、水位、入库量与水文预报直接使用。')
X['NO-2'] = raw('停运信息与频率偏差直接使用。')
X['SE-1'] = raw('停运信息直接使用。')
X['SE-2'] = raw('容量价与 mFRR 价直接使用。')
X['SE-3'] = raw('日度径流直接使用。')

# ---------------- US ----------------
X['US-S1'] = dict(status='der',
  meaning='把 NRC 的机组出力百分比换算成在线核电容量。',
  eq=['N_t=\\sum_i \\frac{pct_{i,t}}{100}\\,Cap_i'],
  sym=[('pct_{i,t}','机组 i 当日出力百分比（NRC 报告）','%'),('Cap_i','机组 i 装机容量（NRC 报告不含，需外部机组表）','MW')],
  use='按 ISO 范围汇总后，与历史同期比较可识别检修与非计划停运。')
X['US-S2'] = raw('Henry Hub 现货价直接使用（注意周三批量发布的滞后）。')
X['CA-1'] = raw('PRC_FUEL 燃气价格指数直接使用。', 'CAISO 汇总多家指数的规则（Market Instruments BPM）未逐条核对。')
X['CA-2'] = dict(status='ok',
  meaning='CAISO 的节点电价由四部分组成，温室气体分量是其中独立的一项。',
  eq=['LMP_i=MEC+MCC_i+MCL_i+MGHG_i'],
  sym=[('MEC','边际能量成本（参考点，全网相同）','$/MWh'),
       ('MCC_i','节点 i 的边际阻塞成本','$/MWh'),
       ('MCL_i','节点 i 的边际网损成本','$/MWh'),
       ('MGHG_i','边际温室气体成本，即 LMP_GHG_PRC','$/MWh')],
  use='PRC_GHG_ALLOWANCE 闸门前可用；[[MGHG_i]] 的 DAM 值 13:00 PT 才公布，只能滞后使用。',
  check='CAISO 费率附录 C（2026-05-01 版）A.2–A.5。')
X['CA-3'] = raw('停运晨报与 OASIS 停运汇总直接使用。')
X['CA-4'] = raw('辅助服务需求、影子价格与不平衡备用需求直接使用。')
X['CA-5'] = dict(status='der',
  meaning='闸门前最新版预测相对上一版的修正量。',
  eq=['\\Delta \\hat X_t=\\hat X^{D-1\\,07{:}00}_t-\\hat X^{D-2\\,18{:}00}_t'],
  sym=[('\\hat X_t','负荷或风光预测（负荷用 D-2 18:00 版，风光用 OASIS D-1 07:00 版）','MW')],
  use='修正方向与幅度入模；水文、告警与储能报告直接使用。')
X['NY-1'] = dict(status='der',
  meaning='把 RGGI 配额价换算成燃机每 MWh 的碳成本。',
  eq=['c_t=P^{RGGI}\\cdot EF'],
  sym=[('P^{RGGI}','季度拍卖统一出清价','$/短吨 CO2'),('EF','机组排放强度','短吨 CO2/MWh，研究设定')],
  use='季度阶梯值，在任何闸门前已知。')
X['NY-2'] = dict(status='der',
  meaning='同一交割时段在相邻两天快照之间的预测变化，可连成一条修正轨迹。',
  eq=['\\Delta_k=\\hat L^{(D-k)}_t-\\hat L^{(D-k-1)}_t,\\quad k=2,\\dots,5'],
  sym=[('\\hat L^{(D-k)}_t','D-k 日 08:00 ET 发布的分区负荷预测','MW')],
  use='连续上修通常对应气温预报转冷或转热；检修计划直接使用。')
X['NY-3'] = raw('实时影子价、备用价、接口限额与径流直接使用。')
X['NY-4'] = dict(status='ok',
  meaning='火花价差 = 电价减去按标准热耗率折算的燃气成本，近似燃机每发 1 MWh 的毛利。',
  eq=['SS_d=P^{elec}_d-7.0\\times P^{gas}_d'],
  sym=[('P^{elec}_d','EIA 日价表中的电价','$/MWh'),('P^{gas}_d','同区域天然气现货价','$/MMBtu'),('7.0','EIA 采用的热耗率','MMBtu/MWh')],
  use='价差走高说明电价相对气价偏贵，燃机更积极发电；注意 EIA 日表的刷新时间对 05:00 ET 闸门的影响。',
  check='用 EIA 日价表复算一致（例：Northern CA 气价 3.41、电价 50.53，价差 26.65 $/MWh）；EIA 分析文章亦注明 spark spread 用 7,000 Btu/kWh。')
X['SPP-1'] = raw('ORDC 以公开的分段价格与 MW 断点给出，备用需求与边际价直接使用。')
X['SPP-2'] = raw('分燃料停运容量直接使用。')
X['SPP-3'] = dict(status='der',
  meaning='D-1 08:00 版预测相对 D-2 08:00 版的修正量。',
  eq=['\\Delta \\hat X_t=\\hat X^{D-1\\,08{:}00}_t-\\hat X^{D-2\\,08{:}00}_t'],
  sym=[('\\hat X_t','MTLF 负荷或中期风光预测','MW')],
  use='影子价格与虚拟投标只能滞后使用。')
X['SPP-4'] = raw('边际燃料占比、告警与水库数据直接使用。')

# ---------------- Asia ----------------
X['JP-1'] = dict(status='ok',
  meaning='连系线空容量 = 运用容量扣除预留裕度和已计划潮流后，剩下还能用于交易的容量。空容量越小，区域间越容易分断出价差。',
  eq=['ATC_t=TTC_t-\\text{Margin}_t-F^{plan}_t'],
  sym=[('ATC_t','空容量','MW'),('TTC_t','运用容量','MW'),('\\text{Margin}_t','マージン（预留裕度）','MW'),('F^{plan}_t','计划潮流','MW')],
  use='翌々日空容量在闸门前已知，可直接入模，也可用 [[ATC_t/TTC_t]] 衡量紧张度。',
  check='依据 OCCTO 运用容量检讨资料（关西四国间示例）；个别连系线还要取相关断面空容量中的较小值。')
X['JP-2'] = raw('周度 LNG 库存与月度 CIF 价直接使用。', 'CIF 价由 JPY/t 折算 USD/MMBtu 需要 LNG 热值常数，官方未给出，暂不折算。')
X['JP-3'] = raw('水坝库容、流入量与放流量直接使用。')
X['JP-4'] = dict(status='todo', meaning='必要量与约定价直接使用。', check='“不足率”的官方定义未在 EPRX 文件中核对到，公式暂空。')
X['JP-5'] = dict(status='ok',
  meaning='価格感応度不是斜率：它是在真实报价上再追加一笔固定量的卖单或买单、重新出清后得到的“假如多卖/多买这么多，价格会是多少”。',
  eq=['P^{sens}_t(\\pm\\Delta Q)=\\text{Clear}\\big(\\text{Bids}_t\\cup\\{\\pm\\Delta Q\\}\\big)',
      '\\beta_t\\approx\\frac{P^{sens}_t(+\\Delta Q)-P^{sys}_t}{\\Delta Q}'],
  sym=[('\\Delta Q','追加的固定电量（卖单报 0.01 円/kWh，买单报 999 円/kWh）','MWh，档位见 JEPX 文件第 3 节'),
       ('P^{sys}_t','实际系统价','円/kWh'),
       ('\\beta_t','由感应度近似得到的价格斜率（研究构造）','円/kWh/MWh')],
  use='[[\\beta_t]] 越大，供需偏差越容易引起跳价；均在出清后公布，只能滞后使用。',
  check='定义依据 JEPX《価格感応度について》。正文写作“dP/dQ”，与官方定义不同，见页首“待你决定”。')
X['MY-1'] = dict(status='ok',
  meaning='AFA 是每月随燃料成本浮动的电价附加费（正为加收，负为返还）：用下月预测燃料成本与基础成本的差，加上三个月前预测与实际的差额追溯，再除以售电量。',
  eq=['AFA_{m+1}=\\frac{FFAFA_{m+1}+TRUE_{m-3}+TRUCC_{m-3}+TRUOGC}{FQUS_{m+1}}',
      'FFAFA_{m+1}=\\Big(\\frac{UECF_{m+1}}{FQUS_{m+1}}-BEC\\Big)FQUS_{m+1}',
      'TRUE_{m-3}=\\Big[\\Big(\\frac{EC^{a}_{m-3}}{AQUS_{m-3}}-BEC\\Big)AQUS_{m-3}-AFAPST_{m-3}\\Big](1+ARR_{m-3})',
      'P^{coal}_{RM/mmBTU}=\\frac{P^{coal}_{USD/MT}\\times FX_{RM/USD}}{k}'],
  sym=[('FFAFA_{m+1}','下月预测成本相对基础成本的差额','RM'),
       ('UECF_{m+1}','下月更新的预测能量成本','RM'),
       ('BEC','监管期基础能量电价','sen/kWh'),
       ('FQUS,\\;AQUS','预测、实际合格售电量','kWh'),
       ('TRUE_{m-3}','三个月前能量成本的预测与实际差额追溯','RM'),
       ('TRUCC_{m-3}','三个月前容量成本差额追溯（式略，见第 7.15 条）','RM'),
       ('TRUOGC','其他发电成本项（违约罚金、燃料价调整等）','RM'),
       ('ARR','BNM 一个月同业拆借利率 + 1.5 个百分点，折成月率','%'),
       ('k','煤价热值折算常数，官方未明示，由成对官方数值反推','≈ 21.83 mmBTU/MT')],
  use='AFA 在生效月前 5 天公布，全月阶梯对齐。煤价（USD/MT 与汇率）和一、二档气价是更上游、更早可见的驱动。补贴后净值 [[AFA^{net}=AFA^{gross}-s^{KWIE}-s^{ECTUA}]]（例：2026-12 为 7.45 − 2.68 − 0.98 = 3.79 sen/kWh）。',
  check='AFA 各式出自能源委员会《Guidelines on Electricity Tariff Determination under IBR for Peninsular Malaysia 2025》（GP/ST/No.56/2025）第 7.12–7.18 条，经 PDF 文本抽取整理，下标建议对原文复核；AFA 以 sen/kWh 计（RM 换 sen 乘 100）。正 AFA 超过当月 Allowed Generation Tariff 10% 须部长批准，不是硬上限。[[k]] 由 97×4.307/19.14、143.93×4.0791/26.90、123.76×4.0834/23.16 反推，均为 21.82–21.83。二档气 [[P^{T2}=15\\%\\times\\text{Brent}+R+T]]（2025 年 13%，2026–2027 年 15%）、一档气 [[P^{T1}=MRP\\times(1+@)+T]] 来自 Single Buyer 页；@、R、T 的含义与 Brent 换算方式在官方页面以图片呈现，未能核对。')
X['MY-2'] = dict(status='der',
  meaning='17:00 上网的日前负荷预测相对周前预测的修正量。',
  eq=['\\Delta \\hat L_t=\\hat L^{D-1\\,17{:}00}_t-\\hat L^{week\\text{-}ahead}_t'],
  sym=[('\\hat L_t','30 分钟负荷预测','MW')],
  use='分燃料可用容量直接使用；煤电可用容量收缩时二档燃机会更早启动。')
X['MY-3'] = dict(status='todo',
  meaning='MRP 是季度官方气价，一档气价由 MRP 推出。',
  eq=['P^{T1}=MRP\\times(1+@)+T'],
  sym=[('MRP','马来西亚天然气参考价','RM/mmBTU'),('@,\\;T','官方页面以图片给出，含义未核对','待核')],
  use='MRP 精确发布日未证实，注意事后追溯重算带来的前视风险。',
  check='公式结构来自 Single Buyer 页；@ 与 T 的含义待核。')
X['SG-1'] = dict(status='part',
  meaning='归属合约价（BVP）是 EMA 按一台“标准”F 级燃机的长期边际成本核定的季度价格，等于资本、固定运维、可变运维、燃料、碳五项成本之和；它相当于新加坡燃机成本的官方锚点。',
  eq=['BVP_q=C^{cap}+C^{FOM}+C^{VOM}+C^{fuel}_q+C^{CO_2}_y',
      'C^{CO_2}_y=HR\\times EF\\times T^{CO_2}_y',
      'C^{FOM}=\\frac{FC}{Cap\\times 8760\\times UF}',
      'MASCI_{t+1}=MASCI_t\\,(1+MASCIR_{t+1}),\\qquad I^{OH}_{t+1}=MASCI_{t+1}/MASCI_B'],
  sym=[('HR','高热值热耗率：6,999.7 Btu/kWh × 1.055056 kJ/Btu','7.385 GJ/MWh'),
       ('EF','碳排放因子（高热值）','50.03 kg/GJ'),
       ('T^{CO_2}_y','当年碳税，每年 1 月 1 日更新','S$/tCO2e'),
       ('FC','年固定运行成本','S$22.232 m'),
       ('Cap','参考机组容量','419.883 MW'),
       ('UF','利用率','61.77%'),
       ('C^{VOM}','可变非燃料成本','7.340 S$/MWh'),
       ('C^{fuel}_q','燃料成本：烃价 + LNG 接收站费 + 管输费 + 损耗气 + 其他核准费用','S$/MWh'),
       ('MASCI','MAS 核心通胀指数；基期为 2020 年 3–5 月均值','指数'),
       ('MASCIR_{t+1}','MAS 在 t 年 12 月 1 日对 t+1 年预测区间的中值','%')],
  use='碳成本随碳税阶跃：S$5、25、45 时分别为 1.85、9.24、16.63 S$/MWh。BVP 至少在季度开始前 10 天公布，可作季度阶梯特征。',
  check='结构与各项出自 EMA《Procedures for Calculating the Components of the Vesting Contracts, 1 Jul 2023–30 Jun 2028》第 3.2 节和 WSP 2021–2022 参数复核报告（表 4.6、表 6.3，2021–2022 年五项依次为 34.15、9.79、7.34、58.11、1.85，合计 111.23 S$/MWh）。碳成本与固定运维已复算一致。土地租金按 JTC 工业 PPI 指数化（[[PPI_t/PPI_B]]，2020 年为基期）。燃料烃价挂钩 Platts Dated Brent，均价窗口是上一季度首日至该季第三个月 15 日，与正文“M-1 月”不一致，见页首“待你决定”。燃料合同（GSA）的斜率与常数未公开；资本回收项的折现公式与 WACC 未在所引文件中给出，这两项暂空。')
X['SG-2'] = raw('备用与调频价是 MCE 联合优化中对应约束的影子价格，直接使用。')
X['SG-3'] = raw('预调度电价、辅助服务价与光伏预测直接使用。')
X['SG-4'] = dict(status='todo',
  meaning='注册容量直接使用；TPC 是触发后的临时价格上限。',
  check='EMA 2023 年零售商监管咨询附件示例写作 [[TPC=2\\times LRMC^{spot\\,gas}]]，但 RC391（2026-06-23 生效）后的现行公式与参数未核对到 EMC/EMA 规则原文，不作为公式采用，暂空。')
