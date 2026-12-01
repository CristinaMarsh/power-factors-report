# v2 body revisions: fid -> list of (field, mode, payload, reason)
# mode 'replace_all': payload is the full new html; mode 'sub': payload is (old_substring, new_substring)
R = {
 'GB-3': [
  ('因子名称与发布时点', 'replace_all',
   '三组序列均源自免 Key 的 Elexon Insights Solution API。① <strong>REMIT 机组与跨海互联不可用容量（/remit）</strong>，覆盖核电、CCGT 与跨海电缆，变更后近实时发布<sup>157</sup>，'
   '<strong>早于 09:20 / 09:50 / 15:30 全部闸门</strong>；② <strong>失负荷概率与去额定裕度（LOLPDRM）</strong>，NESO 按日前及 8、4、2、1 小时剖面滚动发布。'
   '用 2024-01 至 2026-11 全量数据实测：<strong>EPEX 60 分钟拍卖（09:20）闸门前</strong>最后一批约 D-1 08:04 UTC 公布，只覆盖 D 日 SP1–10，'
   '晚高峰 SP35–39 仅 5 / 5,330 个时段有预测（N2EX 09:50 闸门多一批公布，覆盖相近，未单独测算）；'
   '<strong>EPEX 30 分钟拍卖（15:30）闸门前</strong>已覆盖 D 日全天，晚高峰覆盖 99.72%，与临近交割 DRM 相关系数 0.934，但系统性偏宽松约 1.9 GW；'
   '③ <strong>风电预测多版本修正（WINDFOR History）</strong>，NESO 每日发布 <strong>8 个版本（03:30、05:30、08:30、10:30、12:30、16:30、19:30、23:30）</strong><sup>160</sup>，'
   '在 09:20 闸门前可计算 08:30 版减去前夜 16:30/23:30 版的修正。REMIT 与风电修正在全部闸门前已公布；LOLPDRM 只对 15:30 半小时拍卖完整可用。',
   'LOLPDRM 闸门前覆盖按三年全量数据实测改写；原文“D-2 12:00 文件早于早盘”不能覆盖 D 日晚高峰。'),
  ('建议优先级', 'replace_all',
   '<strong>中</strong>；对 <strong>15:30 半小时拍卖为高</strong>。理由：英国日前成交集中在较早闭市的拍卖，而 09:20/09:50 早盘闸门前 LOLPDRM 不覆盖晚高峰，只能作滞后特征（如前一日晚高峰最小 DRM）；'
   'REMIT 与风电修正仍是早盘的有效增量。数据显示 DRM 与系统价全区间单调相关（中位数约 £51 升到 £125），但 RSVP 对系统价传导很弱（RSVP £2,088 的时段系统价仅 £180），'
   'LoLP/RSVP 宜作尾部风险指标。官方时钟已核，免 Key，许可宽松<sup>159</sup>。',
   '按两场拍卖分别定级；英国主要分析机构与 NESO 均把 LoLP/DRM 主要用作日内与尾部预警。'),
 ],
 'SG-1': [
  ('因子名称与发布时点', 'sub', ('M-1 月 Dated Brent 挂钩气价',
   '挂钩 Platts Dated Brent 的烃价（均价窗口为上一季度首日至该季第三个月 15 日，EMA 规程第 3.2.1.1 条）'),
   '均价窗口按 EMA 2023–2028 归属合约计算规程更正。'),
 ],
 'JP-5': [
  ('电价影响机制', 'sub', ('现货报价曲线出清点斜率（dP/dQ，即价格敏感度）直接刻画',
   'JEPX 公布的価格感応度（在实际报价上追加固定量卖单或买单后重新出清得到的虚拟系统价，可据此近似出清点附近的价格斜率）刻画'),
   '定义按 JEPX《価格感応度について》更正：官方指标是虚拟系统价，不是斜率本身。'),
 ],
 'SG-4': [
  ('因子名称与发布时点', 'sub_re', (r'新加坡市场监测委员会（MSCP）报告证实<strong>供应裕度（Supply Cushion）跌破 10</strong><span class="lost-note">.*?</span>1,035\.50/月）、',
   'EMC 数据订阅：'),
   '原文一段在早期转成图片时被截断（MSCP 供应裕度表述与 Package A 说明），所引 EMC 页面本次无法访问，不作猜补，删去残句。'),
 ],
}
