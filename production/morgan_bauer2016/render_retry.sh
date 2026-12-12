#!/usr/bin/env bash
# Render the approved 30 clips, run technical QC, and regenerate only source shots
# that fail objective per-shot QC. Retries are bounded to protect the API budget.
set -euo pipefail

PROJECT=production/morgan_bauer2016
BRANCH=arena/315d3a6a-desktop-tutorial
MAX_REPAIR_ROUNDS=3
repair_round=0

publish_project_changes() {
  git add -A -- "$PROJECT"
  if git diff --cached --quiet; then
    return 0
  fi
  git commit -m "morgan_bauer2016: automatic targeted repair / render stage"
  pushed=0
  for attempt in 1 2 3; do
    if git push origin "HEAD:refs/heads/$BRANCH"; then
      pushed=1
      break
    fi
    git fetch origin "$BRANCH"
    if ! git pull --rebase origin "$BRANCH"; then
      git rebase --abort || true
    fi
  done
  if [ "$pushed" != "1" ]; then
    echo "Could not publish Morgan Bauer production state after three attempts." >&2
    return 1
  fi
}

while true; do
  python3 "$PROJECT/build_audio_manifest.py"
  log_file="$RUNNER_TEMP/morgan_bauer2016-render-${repair_round}.log"
  set +e
  python3 -u "$PROJECT/generate.py" --render-only --publish 2>&1 | tee "$log_file"
  render_status=${PIPESTATUS[0]}
  set -e
  if [ "$render_status" -eq 0 ]; then
    break
  fi

  mkdir -p "$PROJECT/qa"
  cp "$log_file" "$PROJECT/qa/render-failure.log"
  if [ "$repair_round" -ge "$MAX_REPAIR_ROUNDS" ]; then
    echo "Automatic repair round limit reached ($MAX_REPAIR_ROUNDS). Preserving diagnostics; no failed render will be marked perfect." >&2
    publish_project_changes
    exit "$render_status"
  fi

  # This parses the source-QC report, changes only failed shots' seeds, and queues a
  # targeted clip request only for objectively repairable per-shot failures.
  python3 "$PROJECT/auto_continue.py"
  retry_payload="$(cat "$PROJECT/GEN_REQUEST")"
  retry_mode="$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("mode", ""))' <<< "$retry_payload")"
  pending_count="$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1])).get("pending",{})))' "$PROJECT/qa/auto-retry-state.json")"
  if [ "$retry_mode" != "clips" ] || [ "$pending_count" -eq 0 ]; then
    echo "QC failure is not a safe per-shot regeneration case; diagnostics retained for review." >&2
    publish_project_changes
    exit "$render_status"
  fi

  publish_project_changes
  python3 "$PROJECT/preflight.py"
  python3 "$PROJECT/generate.py" --validate --clips-only
  python3 -u "$PROJECT/generate.py" --clips-only --payload "$retry_payload" --publish
  python3 "$PROJECT/auto_continue.py"
  next_payload="$(cat "$PROJECT/GEN_REQUEST")"
  next_mode="$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("mode", ""))' <<< "$next_payload")"
  if [ "$next_mode" != "render" ]; then
    echo "Targeted clips did not reach a renderable state; stopping for review." >&2
    publish_project_changes
    exit 1
  fi
  publish_project_changes
  repair_round=$((repair_round + 1))
  echo "Targeted repair cycle $repair_round completed; rendering and re-running QC."
 done

# The render-only command already ran full technical QC and narration-fit gates.
# Now run ASR against the delivered master without feeding the script as a prompt.
python3 -m pip install "faster-whisper>=1.1,<2" "av>=12,<19" || \
  python3 -m pip install --break-system-packages "faster-whisper>=1.1,<2" "av>=12,<19"

film="交付/Morgan Bauer案_失踪七年，谁打破了沉默？_三分钟_带声音.mp4"
verbatim_work="work/morgan_bauer2016/verbatim"
verbatim_report="$RUNNER_TEMP/morgan_bauer2016-verbatim-check.json"
verbatim_log="$RUNNER_TEMP/morgan_bauer2016-verbatim.log"
rm -f "$verbatim_report"  # runner is persistent; never let an earlier film's report survive a failed ASR run
set +e
HF_ENDPOINT="${HF_ENDPOINT:-https://huggingface.co}" \
HF_HUB_DISABLE_XET="${HF_HUB_DISABLE_XET:-1}" \
python3 -u production/verbatim_check.py \
  --film "$film" \
  --project "$PROJECT" \
  --work "$verbatim_work" \
  --narration "$PROJECT/audio" \
  --model small \
  --max-cer 0.15 \
  --report "$verbatim_report" 2>&1 | tee "$verbatim_log"
verbatim_status=${PIPESTATUS[0]}
set -e

if [ -f "$verbatim_report" ]; then
  python3 - "$film" "$verbatim_report" <<'PY'
import hashlib, json, sys
from pathlib import Path
film, report = map(Path, sys.argv[1:])
digest = hashlib.sha256(film.read_bytes()).hexdigest()
actual = json.loads(report.read_text(encoding="utf-8")).get("film_sha256")
if actual != digest:
    raise SystemExit("Refusing to publish a verbatim report for a different master")
PY
  mkdir -p "$PROJECT/delivery"
  cp "$verbatim_report" "$PROJECT/delivery/verbatim-check.json"
fi
if [ "$verbatim_status" -ne 0 ]; then
  cp "$verbatim_log" "$PROJECT/qa/verbatim-run.log"
  echo "ASR/verbatim check did not pass; report/log retained. The MP4 remains available but needs review." >&2
  publish_project_changes
  exit "$verbatim_status"
fi
publish_project_changes
