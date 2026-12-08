#!/usr/bin/env bash
# research-skills 설치 — 프로젝트 하나에 skill 을 연결한다.
#   ./install.sh /path/to/project            링크 — 저장소를 업데이트하면 같이 따라온다
#   ./install.sh /path/to/project --copy     복사 — 저장소와 분리해 프로젝트별로 고칠 때
#
# 설정 파일 .research-skills.yml
#   프로젝트 폴더나 그 위 어딘가에 이미 있으면 → 그대로 쓴다
#   없으면 → 프로젝트의 상위 폴더에 공통 설정으로 하나 만든다
#            예: /home/user/project/projectA → /home/user/project/.research-skills.yml
#   스크립트는 위로 올라가며 찾은 설정을 모두 읽고, 가까운 파일이 이긴다
#   → 프로젝트별로 다르게 할 키만 projectA/.research-skills.yml 에 따로 적으면 된다
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJ="${1:-}"; MODE="${2:---link}"
[ -n "$PROJ" ] || { echo "사용법: ./install.sh /path/to/project [--copy]"; exit 1; }
[ -d "$PROJ" ] || { echo "폴더가 없다: $PROJ"; exit 1; }
PROJ="$(cd "$PROJ" && pwd)"

DEST="$PROJ/.claude/skills"
mkdir -p "$DEST"
for SKILL in "$REPO"/skills/*/; do
  NAME="$(basename "$SKILL")"
  TARGET="$DEST/$NAME"
  if [ -e "$TARGET" ] || [ -L "$TARGET" ]; then
    echo "건너뜀 — 이미 있음: $TARGET"; continue
  fi
  if [ "$MODE" = "--copy" ]; then cp -r "$SKILL" "$TARGET"; else ln -s "$SKILL" "$TARGET"; fi
  echo "설치: $TARGET  $MODE"
done

# 설정 파일 — 프로젝트부터 위로 올라가며 찾는다
FOUND=""; D="$PROJ"
while :; do
  if [ -f "$D/.research-skills.yml" ]; then FOUND="$D/.research-skills.yml"; break; fi
  [ "$D" = "/" ] && break
  D="$(dirname "$D")"
done
if [ -n "$FOUND" ]; then
  echo "설정 유지: $FOUND"
else
  CFG="$(dirname "$PROJ")/.research-skills.yml"
  cp "$REPO/templates/research-skills.example.yml" "$CFG"
  echo "공통 설정 생성: $CFG  — 값을 연구에 맞게 고친다"
fi
echo
echo "확인:  cd $PROJ && python .claude/skills/daily-research-wrapup/scripts/rwrap.py path"
