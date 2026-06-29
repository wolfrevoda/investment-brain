#!/usr/bin/env bash
# sync.sh — 一键同步"投资大脑"：拉取最新 -> 提交本地改动 -> 推送。
# 让多设备/多 harness 之间的知识库与 skills 永远保持一致。
# 兼容：macOS / Linux / Windows Git Bash。
#
# 用法：
#   ./scripts/sync.sh                 # 自动生成提交信息
#   ./scripts/sync.sh "复盘：Q2 错题归纳"   # 自定义提交信息
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "[sync] 错误：当前不是 git 仓库。请先运行 git init 并配置远程。" >&2
  exit 1
fi

BRANCH="$(git rev-parse --abbrev-ref HEAD)"
echo "[sync] 分支: $BRANCH"

# 1) 先拉取，避免冲突（rebase 保持历史线性）
echo "[sync] 拉取远程最新..."
git pull --rebase --autostash origin "$BRANCH" || {
  echo "[sync] 拉取出现冲突，请手动解决后重试。" >&2; exit 1;
}

# 2) 暂存并提交本地改动
if [ -n "$(git status --porcelain)" ]; then
  git add -A
  MSG="${1:-sync: $(date '+%Y-%m-%d %H:%M') 知识库与skills更新}"
  git commit -m "$MSG"
  echo "[sync] 已提交: $MSG"
else
  echo "[sync] 无本地改动可提交。"
fi

# 3) 推送
if git remote get-url origin >/dev/null 2>&1; then
  git push origin "$BRANCH"
  echo "[sync] 已推送到 origin/$BRANCH。多端现已一致。"
else
  echo "[sync] 未配置远程 origin，跳过推送。配置后再运行即可。"
fi
