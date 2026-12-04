# Incremental Day-Ahead Price Factors for 17 Power Markets · 17 个电力市场日前电价增量公开因子

An open, non-commercial reference on public data that can add information to day-ahead electricity price forecasting in 17 markets across Europe, the US and Asia-Pacific. Every publication time, formula and data source is checked against official documents; anything that could not be verified is marked and left blank.

一个公益性质的开放参考站点：整理欧洲、美国、亚洲 17 个电力市场里，可能对日前电价预测有增量信息的公开因子，并逐项核对发布时点、计算公式与数据来源；核对不到的标注“待核”并留空。

- English: https://cristinamarsh.github.io/power-factors-report/en.html
- 中文：https://cristinamarsh.github.io/power-factors-report/

Contents · 内容
- 72 factor cards: publication timing relative to gate closure, price mechanism, formula with symbol table, data sources and licences · 72 个因子卡片
- Market rules at a glance: gate closure, interval, price limits, carbon pricing · 市场机制速查表
- Data source directory: access type, cost, entry points, verified API examples · 数据源目录
- Derived factor candidates from open-source projects, pinned to checked commits · 开源项目派生因子候选

Build · 生成
- `tools/build_v2.py` renders the Chinese page (`index.html`); formulas are pre-rendered to MathML with KaTeX, no external dependencies at view time.
- `tools/i18n.py apply index.html en.html` produces the English page from the segment translations in `tools/i18n/`.
- Raw data are not stored in this repository. 原始数据不放在本仓库。

Corrections and additional sources are welcome via Issues. 欢迎通过 Issue 指出错误或补充来源。
