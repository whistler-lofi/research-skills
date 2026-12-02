#!/usr/bin/env bash
# research-skills 설치 — 프로젝트 하나에 skill 을 연결한다.
#   ./install.sh /path/to/project            심링크 (저장소를 업데이트하면 같이 따라온다)
#   ./install.sh /path/to/project --copy     복사 (저장소와 분리해 프로젝트별로 고칠 때)
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ="${1:-}"; MODE="${2:---link}"
[ -n "$PROJ" ] || { echo "사용법: ./install.sh /path/to/project [--copy]"; exit 1; }
[ -d "$PROJ" ] || { echo "폴더가 없다: $PROJ"; exit 1; }

DEST="$PROJ/.claude/skills"
mkdir -p "$DEST"
for SKILL in "$REPO"/skills/*/; do
  NAME="$(basename "$SKILL")"
  TARGET="$DEST/$NAME"
  if [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
    echo "건너뜀 (이미 있음): $TARGET"; continue
  fi
  if [ "$MODE" = "--copy" ]; then cp -r "$SKILL" "$TARGET"; else ln -s "$SKILL" "$TARGET"; fi
  echo "설치: $TARGET  ($MODE)"
done

CFG="$PROJ/.research-skills.yml"
if [ ! -f "$CFG" ]; then
  cp "$REPO/skills/daily-research-wrapup/templates/config.example.yml" "$CFG"
  echo "설정 생성: $CFG  (값을 프로젝트에 맞게 고친다)"
else
  echo "설정 유지: $CFG"
fi
echo
echo "확인:  cd $PROJ && python .claude/skills/daily-research-wrapup/scripts/rwrap.py path"
