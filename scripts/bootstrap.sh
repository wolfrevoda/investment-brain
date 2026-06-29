#!/usr/bin/env bash
# bootstrap.sh — 在一个新的 harness / 新机器上接入"投资大脑"。
# 作用：把本仓库的 skills 软链接到目标 harness 的 skill 目录，实现"接入即用、改一处全局生效"。
# 兼容：macOS / Linux / Windows Git Bash。
#
# 用法：
#   ./scripts/bootstrap.sh workbuddy          # 链接到 ~/.workbuddy/skills
#   ./scripts/bootstrap.sh claude             # 链接到 ~/.claude/skills
#   ./scripts/bootstrap.sh /custom/skills/dir # 链接到自定义目录
set -euo pipefail

# 仓库根目录（脚本在 scripts/ 下，向上一级）
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_SRC="$REPO_ROOT/.workbuddy/skills"

TARGET="${1:-workbuddy}"
case "$TARGET" in
  workbuddy) DEST="$HOME/.workbuddy/skills" ;;
  claude)    DEST="$HOME/.claude/skills" ;;
  *)         DEST="$TARGET" ;;   # 直接当作自定义路径
esac

echo "[bootstrap] 仓库源 skills : $SKILLS_SRC"
echo "[bootstrap] 目标 skill 目录: $DEST"

if [ ! -d "$SKILLS_SRC" ]; then
  echo "[bootstrap] 错误：未找到 skills 源目录，请确认在仓库内运行。" >&2
  exit 1
fi

mkdir -p "$DEST"

# 为每个 skill 建立软链接（已存在则跳过，避免覆盖）
for skill_path in "$SKILLS_SRC"/*/; do
  [ -d "$skill_path" ] || continue
  name="$(basename "$skill_path")"
  link="$DEST/$name"
  if [ -L "$link" ] || [ -e "$link" ]; then
    echo "  - 跳过（已存在）: $name"
  else
    ln -s "$skill_path" "$link"
    echo "  - 已链接: $name -> $link"
  fi
done

echo "[bootstrap] 完成。知识库位于: $REPO_ROOT/knowledge"
echo "[bootstrap] 提示：让该 harness 把仓库根目录作为工作区打开，并先读 ASSISTANT.md。"
