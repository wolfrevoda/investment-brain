# PORTABILITY.md — 让知识库与 skills 跨 harness 复用

> 目标：知识沉淀在云端，成为独立于任何 harness 的「单一事实源（SSOT）」。
> 换 harness 时**零重新沉淀**——克隆 + 链接即用。

## 核心原则

> **云端存"知识与能力"，harness 只负责"执行"。**
> harness 是可插拔的临时终端，你的投资大脑（这个 git 仓库）才是永久资产。

---

## 三层架构（按投入从轻到重）

| 层 | 内容 | 状态 | 复用机制 |
|----|------|------|---------|
| **L1 Git 仓库** | knowledge/ + skills/ + 脚本 | ✅ 已落地 | 任何环境 `git clone/pull` 即得 |
| **L2 云端向量库** | embedding 持久化索引 | 进阶 | 连上即查，无需各自重建 |
| **L3 MCP 检索服务** | 统一查询接口 | 进阶 | harness 配一行地址即用 |

**95% 的价值在 L1。** L2/L3 等知识库变大（数百篇）后再上。

---

## 可移植性铁律（决定换 harness 痛不痛）

skill 要做到"哪都能跑"，必须遵守：

| 原则 | ✅ 该做 | ❌ 别做 |
|------|--------|--------|
| 逻辑用自然语言 | SKILL.md 写成纯 Markdown 的 SOP / 角色 / 流程 | 写死成某 harness 专属脚本 |
| 脚本零依赖 | Python 只用标准库，输入输出走命令行参数 + JSON | 依赖某 harness 注入的特殊环境 |
| 工具调用抽象化 | 写"调用金融数据工具获取行情"（描述意图） | 硬编码某 harness 独有的工具名 / API |
| 路径相对化 | 相对路径 + 约定目录结构 | 硬编码 `C:\Users\...` 绝对路径 |

> 本仓库的 `stock-deep-dive` 已符合：`valuation.py` 纯标准库、SKILL.md 是自然语言 SOP。这就是它能跨 harness 的原因。

### harness 专属胶水的隔离
若某能力确实依赖特定 harness 的工具（如某个独有 MCP），**不要混进核心 SOP**。在 SKILL.md 里用"调用金融数据工具"这类意图描述，把"具体用哪个工具 / 怎么配"写到下方各 harness 的接入说明里。核心逻辑保持干净，适配信息单独放。

---

## 各 harness 接入步骤

### 通用首步：克隆仓库
```bash
git clone <你的GitHub私有仓库地址> ~/investment-brain
cd ~/investment-brain
```

### WorkBuddy
```bash
# 软链接 skills 到 WorkBuddy 的 skill 目录
./scripts/bootstrap.sh workbuddy
# 然后把 ~/investment-brain 作为工作区打开，让助手先读 ASSISTANT.md
```

### Claude Code
```bash
./scripts/bootstrap.sh claude          # 链接到 ~/.claude/skills
# knowledge/ 作为项目上下文，ASSISTANT.md 作为系统约定
```

### 自建 Agent（LangChain / 自研等）
```python
# 1) 程序启动时 git pull 拉最新
# 2) 读取 knowledge/ 下 Markdown 作为检索语料
# 3) 把 .workbuddy/skills/*/SKILL.md 作为可调用能力的说明
# 4) 需要计算时 subprocess 调用 skills 内的 *.py（纯标准库，零依赖）
```

> **软链接优于复制**：复制会分叉出多份真源，软链接保证所有 harness 指向同一份，改一处全局生效。

---

## 日常工作流

```bash
# 开始工作前：拉最新
./scripts/sync.sh
# ……记笔记 / 分析 / 复盘……
# 结束时：提交并推送（多端立即一致）
./scripts/sync.sh "复盘：Q2 错题归纳"
```

---

## L2 / L3 进阶路线（按需启用）

### L2 云端向量库
1. 选托管向量库：Qdrant Cloud / Pinecone / Supabase pgvector。
2. 写 `scripts/reindex.py`：遍历 knowledge/ → 切块 → embedding → upsert 到云端。
3. 内容更新后跑增量 reindex；索引存云端，任何 harness 共享。

### L3 MCP 检索服务
1. 写一个轻量 MCP server，暴露 `search_my_knowledge(query)` 工具，内部查 L2 向量库。
2. 部署到云（任意可长期运行的服务）。
3. 任何支持 MCP 的 harness（WorkBuddy 亦支持）在配置里填服务地址即可调用——换 harness 只改一行配置。

---

## 安全须知

- 投资数据敏感：**务必用私有仓库**。
- 密钥/Token 绝不入库（已在 `.gitignore` 排除 `.env`、`*.key` 等）。
- 向量库 / MCP 服务的访问凭证走环境变量，不写进仓库。
