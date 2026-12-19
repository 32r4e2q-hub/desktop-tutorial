#!/usr/bin/env bash
# Render the approved source clips, run technical QC, and regenerate only objectively
# failed per-shot sources. Retries are bounded; subjective issues remain human review.
set -euo pipefail

PROJECT=production/banfield_2023
BRANCH=arena/315d3a6a-desktop-tutorial
MAX_REPAIR_ROUNDS=3
repair_round=0

publish_project_changes() {
  git add -A -- "$PROJECT"
  if git diff --cached --quiet; then return 0; fi
  git commit -m "banfield_2023: targeted repair / render stage"
  for attempt in 1 2 3; do
    if git push origin "HEAD:refs/heads/$BRANCH"; then return 0; fi
    git fetch origin "$BRANCH"
    if ! git pull --rebase origin "$BRANCH"; then git rebase --abort || true; fi
  done
  echo "Could not publish Banfield production state after three attempts." >&2
  return 1
}

while true; do
  python3 "$PROJECT/build_audio_manifest.py"
  log_file="${RUNNER_TEMP:-/tmp}/banfield_2023-render-${repair_round}.log"
  set +e
  python3 -u "$PROJECT/generate.py" --render-only --publish 2>&1 | tee "$log_file"
  render_status=${PIPESTATUS[0]}
  set -e
  if [ "$render_status" -eq 0 ]; then break; fi

  mkdir -p "$PROJECT/qa"
  cp "$log_file" "$PROJECT/qa/render-failure.log"
  if [ "$repair_round" -ge "$MAX_REPAIR_ROUNDS" ]; then
    echo "Automatic repair round limit reached ($MAX_REPAIR_ROUNDS); preserving diagnostics." >&2
    publish_project_changes
    exit "$render_status"
  fi

  python3 "$PROJECT/auto_continue.py"
  retry_payload="$(cat "$PROJECT/GEN_REQUEST" 2>/dev/null || true)"
  retry_mode="$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read() or "{}").get("mode", ""))' <<< "$retry_payload")"
  pending_count="$(python3 -c 'import json,sys; from pathlib import Path; p=Path(sys.argv[1]); print(len(json.loads(p.read_text()).get("pending",{})) if p.is_file() else 0)' "$PROJECT/qa/auto-retry-state.json")"
  if [ "$retry_mode" != "clips" ] || [ "$pending_count" -eq 0 ]; then
    echo "No safe per-shot repair was identified; diagnostics retained for human review." >&2
    publish_project_changes
    exit "$render_status"
  fi

  publish_project_changes
  python3 "$PROJECT/preflight.py"
  python3 "$PROJECT/generate.py" --validate --clips-only
  python3 -u "$PROJECT/generate.py" --clips-only --payload "$retry_payload" --publish
  python3 "$PROJECT/auto_continue.py"
  next_payload="$(cat "$PROJECT/GEN_REQUEST" 2>/dev/null || true)"
  next_mode="$(python3 -c 'import json,sys; print(json.loads(sys.stdin.read() or "{}").get("mode", ""))' <<< "$next_payload")"
  if [ "$next_mode" != "render" ]; then
    echo "Targeted repair did not reach a renderable state; stopping for review." >&2
    publish_project_changes
    exit 1
  fi
  publish_project_changes
  repair_round=$((repair_round + 1))
  echo "Targeted repair cycle $repair_round completed; re-rendering and re-running QC."
done

# Queue ASR/verbatim and visual QC only after a successful render. Their reports are
# triage signals, not proof of a flawless film; final semantic review remains manual.
python3 "$PROJECT/auto_continue.py"
publish_project_changes
