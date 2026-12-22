# 芯片引脚功能核对图

一个交互式单页工具：把芯片数据手册的引脚定义、复用功能、特殊引脚色标、需求分配方案可视化，辅助原理图建库与核对，并生成原理图库符号。

> **当前在线版 = v1.2「交互式 · 做库对照」版**（用户 2026-12-17 最终确认）。下方"核心能力"中标注 **[v2.x]** 的导入/编辑/自定义色标能力属于历史版本，当前在线版不含；全部 5 个版本保留在 `versions/`。完整交接见 [HANDOFF.md](HANDOFF.md)。

在线演示（QFN28）：https://py32t020-pin-check.app.workbuddy.host/?sharecode=MSZQWUHKDH

## 两个芯片的核对图

| 芯片 | 封装 | 在线链接 | 源码 | 交接文档 |
|---|---|---|---|---|
| PY32T020 (G1xU7) | QFN28 | https://py32t020-pin-check.app.workbuddy.host/?sharecode=MSZQWUHKDH | `src/` | [HANDOFF.md](HANDOFF.md) |
| **PY32T020F45U7-B (F4xU7-B)** | **QFN20** | https://py32t020f45u7-qfn20-check.app.workbuddy.host/?sharecode=VFDTG4BKAB | `src-qfn20/` | [QFN20 HANDOFF](docs-qfn20/PY32T020F45U7-B_QFN20_HANDOFF.md) |

> QFN20 版基于 **PY32T020-B 系列数据手册 V2.2**（图 3-10 QFN20 Pinout4）；V1.2 手册无 QFN20。该版无周边 GND 脚（VSS 为底部焊盘 EPAD）、无 PF5(TK_CMOD)。复核图片与手册提取文本在 `output-qfn20/`。

飞书同步文档（需求、迭代历史、推进过程）：https://rcn5ch61f4jf.feishu.cn/docx/YGXXdkPw4oAdALx4tNKcs86inEe

## 核心能力

- **封装引脚图**：QFN/SOP 等顶视图，28 脚全标出，点击看该脚全部复用功能；支持任意脚数（按四边均分排布）。
- **按类别筛选**：UART / Touch / I²C / SPI / PWM / ADC / 比较器 / 时钟等，高亮相关引脚。
- **特殊引脚行业色标**：VCC 红 / GND 绿 / RESET 黄 / SWCLK 橙 / SWD 蓝，默认常亮、可单独聚焦、可自定义颜色/名称/脚号。
- **推荐配对布线方案**：同组信号相邻排布，封装图上以同色流动虚线指示布线走向，已配置脚呼吸高亮。
- **引脚分配核对**：按需求选引脚，实时检测三类冲突（同脚重复、Touch 与数字功能同脚、占用 SWD/NRST）。
- **可编辑配置**：已配置清单支持逐项取消、全部取消、重置推荐方案。 **[v2.x]** "编辑配置"模式下可增删改需求与分组，改动实时同步到图。
- **数据导入 [v2.x]**：拖拽 PDF / JSON / CSV / TXT，或粘贴手册链接，自动抽取引脚表并生成全新内容；导入后**标题、数据来源、要点、封装、图例、表格、配置、色标全部替换为新数据**（v2.0b 修正版保证全量重建）。
- **导出**：引脚功能表 CSV、分配方案 CSV **[v2.x]**；配套脚本可生成 KiCad 符号与 Altium 引脚表。

## 目录结构

```
src/          QFN28 主界面 HTML（v1.2，单文件零依赖）
src-qfn20/    QFN20 主界面 HTML（PY32T020F45U7-B，单文件零依赖）
tools/        gen_symbol.py —— CSV/内置数据 → KiCad 符号 + Altium 引脚表 + 核对文档
output/       QFN28 示例生成物（符号、引脚表、核对文档）
output-qfn20/ QFN20 复核资料（手册提取文本、引脚图表头放大图）
docs/         QFN28 需求说明、迭代历史、推进过程
docs-qfn20/   QFN20 交接文档（HANDOFF）
versions/     全部 5 个 QFN28 历史版本 + 版本索引
```

## 快速开始

1. 直接用浏览器打开 `src/PY32T020_QFN28_引脚功能核对图.html`。
2. 内置工程为 PY32T020 QFN28；点“恢复内置 PY32T020 工程”可随时回到该基线。
3. 换芯片：
   - 最稳：在页面上点“导出工程 JSON”，按同样结构改数据后拖回页面；
   - 或拖入数据手册 PDF / 抽取文本，工具自动识别引脚行与复用功能；
   - 或拖入引脚 CSV（列：脚号,引脚,端口结构,全部可选功能）。
4. 做原理图库：用页面导出引脚表 CSV → `python tools/gen_symbol.py <csv>` 生成符号。

## 配套文档

- **[HANDOFF.md（交接总说明）](HANDOFF.md)**
- [版本索引与回溯指引](versions/版本索引.md)
- [需求说明](docs/需求说明.md)
- [迭代历史](docs/迭代历史.md)
- [推进过程](docs/推进过程.md)
