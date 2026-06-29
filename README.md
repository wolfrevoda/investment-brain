# 我的投资助手（Investment Assistant）

一个**低门槛起步、高上限可生长**的个人投资助手工程。
它不是一个功能写死的 App，而是一套跑在 AI harness 上的「知识库 + skills」工程：
当天就能用，之后随你不断写自己的 skill、编排多智能体，越做越深、越来越像你。

## 设计哲学

> 知识库和记录习惯是**不变的地基**；上面跑的能力（skills、agents）随你迭代。

- **Phase 0 快速搭建**：建好目录、模板，直接对话即用。（已完成）
- **Phase 1 自定义 skills**：把你的分析 SOP、复盘流程写成 skill，越来越贴合你。
- **Phase 2 multi-agent**：编排器调度多个专家 agent，深度适配。（旗舰 skill 已示范）

## 目录结构

```
investment-assistant/
├── ASSISTANT.md            # 助手"宪法"：人设、原则、调用规则（每次对话先读）
├── knowledge/              # 知识库地基
│   ├── methodology/        #   投资哲学、框架、读书笔记（含起步原则文件）
│   ├── companies/          #   个股研究档案（一股一档，由 skill 自动维护）
│   ├── journal/            #   交易日志（按日期）
│   └── review/             #   复盘 / 错题本
├── templates/              # 统一记录模板
│   ├── note.md             #   读书/研报笔记
│   ├── trade-journal.md    #   交易日志
│   ├── review.md           #   复盘
│   └── company-profile.md  #   个股研究档案
└── .workbuddy/skills/      # 你的自定义能力（生长点）
    ├── stock-deep-dive/    #   🚩 旗舰：个股深度分析（多智能体编排 + Python 估值）
    ├── decision-checklist/ #   出手前决策质询
    └── quarterly-review/   #   季度复盘 + 错题本归纳
```

## 怎么用（直接对话触发）

| 你说 | 触发的能力 | 它会做什么 |
|------|-----------|-----------|
| "深度分析 / 研究一下 XX 股票" | `stock-deep-dive` | 调度多头/空头/估值/风控四个专家视角，结合实时数据与你的库，产出研究报告并归档 |
| "我想买 / 准备出手 XX" | `decision-checklist` | 逐条质询你的逻辑、估值、风险、仓位、情绪，对抗冲动交易 |
| "复盘 / 季度总结" | `quarterly-review` | 汇总交易记录，找出你重复犯的系统性错误，把新认知回流到方法论 |

> 提示：在使用前，让助手先读 `ASSISTANT.md` 和 `knowledge/methodology/`，它就会按你的原则和约定工作。

## 三个核心原则（写在 ASSISTANT.md 里）

1. **绝不替你做决定** —— 只摆证据和分歧，买卖你拍板。
2. **强制对抗思考** —— 任何标的必给多空双视角，主动点出你的认知盲区和情绪偏差。
3. **一切基于证据、标注来源** —— 引用知识库注明出处，实时数据注明时点，推测必标"推测"。

## 旗舰 skill：多智能体是怎么跑的

```
你: 深度分析 XX
  └─ stock-deep-dive（研究总监）
       ├─→ 🐂 多头   构建最强买入逻辑
       ├─→ 🐻 空头   找最尖锐的证伪点
       ├─→ 📐 估值   调 valuation.py 算 PEG/DCF/安全边际/历史分位
       └─→ ⚖️ 风控   最坏情况 + 仓位预算
     汇总 → 核心分歧对照表 → 留给你的关键问题 → 存入 knowledge/companies/
```

估值脚本无第三方依赖，可独立运行：
```bash
python .workbuddy/skills/stock-deep-dive/scripts/valuation.py dcf \
  --fcf 100 --growth 12 --years 10 --terminal 3 --discount 10 --shares 50
```

## 如何继续长大（Phase 1 / 2）

- **加一个新分析能力** → 在 `.workbuddy/skills/` 新建一个文件夹 + `SKILL.md`，描述触发条件和流程即可。
- **加一个数据源** → 在助手环境里接入对应的金融数据连接器（MCP），skill 中直接调用。
- **加一个专家 agent** → 在 `stock-deep-dive` 里照着多头/空头的写法，增加新角色（如"行业专家""宏观视角"）。
- **让能力更硬** → 在 skill 的 `scripts/` 里加 Python 脚本做更复杂的建模、回测、数据抓取。

每次复盘后，记得让 `quarterly-review` 把新认知回流到 `methodology/` —— 这条回流，是整个系统越用越聪明的关键。

---

_这是一个活工程。它的上限取决于你往里沉淀多少自己的思考。_
