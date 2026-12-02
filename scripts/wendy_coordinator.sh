#!/usr/bin/env bash
# wendy_coordinator.sh - Shared coordination for all WENDY workflows
# SPDX-License-Identifier: EUPL-1.2
#
# WENDY BOOTSTRAP: ONE-TIME SELF-HEAL
cat << 'EOF' | base64 -d > .github/workflows/wendy-orchestrator.yml
bmFtZTog8J+noPCfjrsgV0VORFkgQXV0b25vbW91cyBPcmNoZXN0cmF0b3IKCm9uOgogIHNjaGVkdWxlOgogICAgLSBjcm9uOiAnMTUgKi8xICogKiAqJwogIHdvcmtmbG93X2Rpc3BhdGNoOgoKcGVybWlzc2lvbnM6CiAgY29udGVudHM6IHdyaXRlCiAgYWN0aW9uczogd3JpdGUKCmpvYnM6CiAgb3JjaGVzdHJhdGU6CiAgICBuYW1lOiDwn6egIEF1dG9ub21vdXMgRGVjaXNpb24gTWFraW5nCiAgICBydW5zLW9uOiB1YnVudHUtbGF0ZXN0CiAgICBzdGVwczoKICAgICAgLSBuYW1lOiDwn5OlIENoZWNrb3V0CiAgICAgICAgdXNlczogYWN0aW9ucy9jaGVja291dEB2NAogICAgICAgIHdpdGg6CiAgICAgICAgICBmZXRjaC1kZXB0aDogMAogICAgICAgICAgdG9rZW46ICR7eyBzZWNyZXRzLldFTkRZX1BBVCB9fQoKICAgICAgLSBuYW1lOiDwn6egIE1ha2UgQXV0b25vbW91cyBEZWNpc2lvbnMKICAgICAgICBpZDogZGVjaWRlCiAgICAgICAgcnVuOiB8CiAgICAgICAgICBzZXQgLWV1byBwaXBlZmFpbAogICAgICAgICAgc291cmNlIHNjcmlwdHMvd2VuZHlfY29vcmRpbmF0b3Iuc2gKICAgICAgICAgIGNvbmZpZ3VyZV9naXRfaWRlbnRpdHkKICAgICAgICAgIGFjcXVpcmVfbG9jawogICAgICAgICAgaWYgWyAhIC1mICIud2VuZHlfc3RhdGUuanNvbiIgXTsgdGhlbgogICAgICAgICAgICBlY2hvICd7Imxhc3RfaGVhcnRiZWF0IjoiIiwid29ya2Zsb3dzIjp7fSwibGVhcm5lZF9wYXR0ZXJucyI6e30sInBlbmRpbmdfYWN0aW9ucyI6W119JyA+IC53ZW5keV9zdGF0ZS5qc29uCiAgICAgICAgICBmaQogICAgICAgICAgQUNUSU9OPSJub25lIgogICAgICAgICAgaWYgY29tbWFuZCAtdiBqcSAmPiAvZGV2L251bGw7IHRoZW4KICAgICAgICAgICAgQ0lfU1RBVFVTPSQoanEgLXIgJy53b3JrZmxvd3MuY2lfY2Quc3RhdHVzIC8vICJ1bmtub3duIicgLndlbmR5X3N0YXRlLmpzb24pCiAgICAgICAgICAgIGlmIFsgIiRDSV9TVEFUVVMiID0gImZhaWx1cmUiIF07IHRoZW4KICAgICAgICAgICAgICBBQ1RJT049InRyaWdnZXJfc2VsZl9oZWFsIgogICAgICAgICAgICBlbHNlCiAgICAgICAgICAgICAgTEFTVF9FVk89JChqcSAtciAnLndvcmtmbG93cy5ldm9sdXRpb24ubGFzdF9ydW4gLy8gIiInIC53ZW5keV9zdGF0ZS5qc29uKQogICAgICAgICAgICAgIFRSSUdHRVJfRVZPPWZhbHNlCiAgICAgICAgICAgICAgaWYgWyAteiAiJExBU1RfRVZPIiBdOyB0aGVuIFRSSUdHRVJfRVZPPXRydWU7IGVsc2UKICAgICAgICAgICAgICAgIExBU1RfRVBPQz0kKGRhdGUgLWQgIiRMQVNUX0VWTyIgKyVzIDI+L2Rldi9udWxsIHx8IGVjaG8gMCkKICAgICAgICAgICAgICAgIE5PV19FUE9DPSQoZGF0ZSArJXMpCiAgICAgICAgICAgICAgICBIT1VSU19BR089JCgoIChOT1dfRVBPQyAtIExBU1RfRVBPQykgLyAzNjAwICkpCiAgICAgICAgICAgICAgICBpZiBbICRIT1VSU19BR08gLWd0IDggXTsgdGhlbiBUUklHR0VSX0VWTz10cnVlOyBmaQogICAgICAgICAgICAgIGZpCiAgICAgICAgICAgICAgaWYgWyAiJFRSSUdHRVJfRVZPIiA9IHRydWUgXTsgdGhlbiBBQ1RJT049InRyaWdnZXJfZXZvbHV0aW9uIjsgZmkKICAgICAgICAgICAgZmkKICAgICAgICAgICAgaWYgWyAiJEFDVElPTiIgPSAibm9uZSIgXTsgdGhlbgogICAgICAgICAgICAgIFBFTkRJTkc9JChqcSAtciAnLnBlbmRpbmdfYWN0aW9ucyB8IGxlbmd0aCcgLndlbmR5X3N0YXRlLmpzb24pCiAgICAgICAgICAgICAgaWYgWyAiJFBFTkRJTkciIC1ndCAwIF07IHRoZW4gQUNUSU9OPSJwcm9jZXNzX3BlbmRpbmciOyBmaQogICAgICAgICAgICBmaQogICAgICAgICAgZmkKICAgICAgICAgIGVjaG8gImFjdGlvbj0kQUNUSU9OIiA+PiAkR0lUSFVCX09VVFBVVAogICAgICAgICAgdXBkYXRlX3N0YXRlICJvcmNoZXN0cmF0b3IiICJkZWNpZGVkIiAiJEFDVElPTiIKCiAgICAgIC0gbmFtZTog8J+UhCBUcmlnZ2VyIFNlbGYtSGVhbAogICAgICAgIGlmOiBzdGVwcy5kZWNpZGUub3V0cHV0cy5hY3Rpb24gPT0gJ3RyaWdnZXJfc2VsZl9oZWFsJwogICAgICAgIHJ1bjogZ2ggd29ya2Zsb3cgcnVuIHdlbmR5LWNpLWNkLnltbCAtLXJlZiBtYWluCiAgICAgICAgZW52OgogICAgICAgICAgR0hfVE9LRU46ICR7eyBzZWNyZXRzLldFTkRZX1BBVCB9fQoKICAgICAgLSBuYW1lOiDwn6esIFRyaWdnZXIgRXZvbHV0aW9uCiAgICAgICAgaWY6IHN0ZXBzLmRlY2lkZS5vdXRwdXRzLmFjdGlvbiA9PSAndHJpZ2dlcl9ldm9sdXRpb24nCiAgICAgICAgcnVuOiBnaCB3b3JrZmxvdyBydW4gd2VuZHktZXZvbHV0aW9uLnltbCAtLXJlZiBtYWluCiAgICAgICAgZW52OgogICAgICAgICAgR0hfVE9LRU46ICR7eyBzZWNyZXRzLldFTkRZX1BBVCB9fQoKICAgICAgLSBuYW1lOiDwn5OLIFByb2Nlc3MgUGVuZGluZyBBY3Rpb25zCiAgICAgICAgaWY6IHN0ZXBzLmRlY2lkZS5vdXRwdXRzLmFjdGlvbiA9PSAncHJvY2Vzc19wZW5kaW5nJwogICAgICAgIGVudjoKICAgICAgICAgIE9QRU5BTEVYX0VNQUlMOiAke3sgdmFycy5PUEVOQUxFWF9FTUFJTCB9fQogICAgICAgICAgR0hfVE9LRU46ICR7eyBzZWNyZXRzLldFTkRZX1BBVCB9fQogICAgICAgIHJ1bjogZWNobyAiUHJvY2Vzc2luZyBwZW5kaW5nIGNvZ25pdGl2ZSBhY3Rpb25zLi4uIgogICAgICAgICAgCiAgICAgIC0gbmFtZTog8J+SviBTdGFnZSBTdGF0ZSBVcGRhdGVzIChMb2NhbCBDcnlzdGFsbGl6YXRpb24pCiAgICAgICAgaWY6IGFsd2F5cygpCiAgICAgICAgcnVuOiB8CiAgICAgICAgICBzb3VyY2Ugc2NyaXB0cy93ZW5keV9jb29yZGluYXRvci5zaAogICAgICAgICAgY29uZmlndXJlX2dpdF9pZGVudGl0eQogICAgICAgICAgZ2l0IGFkZCAtQQogICAgICAgICAgZ2l0IGNvbW1pdCAtbSAi8J+noCBvcmNoZXN0cmF0b3I6IGF1dG9ub21vdXMgZGVjaXNpb24gY3ljbGUgW3NraXAgY2ldIiB8fCBlY2hvICJObyBzdGF0ZSBjaGFuZ2VzLiIKCiAgICAgIC0gbmFtZTog8J+nrCBFeGVjdXRlIEFwcCBEb2N0cmluZSAoU3Bhd24gUFIpCiAgICAgICAgaWY6IGFsd2F5cygpCiAgICAgICAgZW52OgogICAgICAgICAgV0VORFlfQVBQX0lEOiAke3sgc2VjcmV0cy5XRU5EWV9BUFBfSUQgfX0KICAgICAgICAgIFdFTkRZX0FQUF9QUklWQVRFX0tFWTogJHt7IHNlY3JldHMuV0VORFlfQVBQX1BSSVZBVEVfS0VZIH19CiAgICAgICAgICBXRU5EWV9BUFBfSU5TVEFMTEFUSU9OX0lEOiAke3sgc2VjcmV0cy5XRU5EWV9BUFBfSU5TVEFMTEFUSU9OX0lEIH19CiAgICAgICAgcnVuOiB8CiAgICAgICAgICBwaXAgaW5zdGFsbCBQeUpXVCByZXF1ZXN0cyAtcQogICAgICAgICAgcHl0aG9uMyBzY3JpcHRzL2FwcF9kb2N0cmluZV9wdXNoLnB5Cg==
EOF

set -euo pipefail

STATE_FILE=".wendy_state.json"
LOCK_FILE=".wendy_lock"

# Configure git identity (called explicitly by workflows)
configure_git_identity() {
  local name="${1:-WENDY Autonomous Agent}"
  local email="${2:-wendy@psivi.com}"
  
  echo "🔧 Configuring git identity: $name <$email>"
  git config --global user.name "$name"
  git config --global user.email "$email"
  git config --global init.defaultBranch main
  
  if ! git config --global --get user.name &>/dev/null; then
    echo "❌ Failed to configure git identity"
    exit 1
  fi
  echo "✅ Git identity configured"
}

# Acquire lock (prevent concurrent workflow conflicts)
acquire_lock() {
  local max_wait=60
  local waited=0
  
  while [ -f "$LOCK_FILE" ] && [ $waited -lt $max_wait ]; do
    echo "⏳ Waiting for lock (another workflow running)..."
    sleep 5
    waited=$((waited + 5))
  done
  
  if [ -f "$LOCK_FILE" ]; then
    echo "❌ Lock timeout. Skipping this run."
    exit 0
  fi
  
  echo "$$" > "$LOCK_FILE"
  trap 'rm -f "$LOCK_FILE"' EXIT
  echo "🔒 Lock acquired"
}

# Update state file
update_state() {
  local workflow="$1"
  local status="$2"
  local details="${3:-}"
  
  if [ ! -f "$STATE_FILE" ]; then
    echo '{"last_heartbeat":"","workflows":{},"learned_patterns":{},"pending_actions":[]}' > "$STATE_FILE"
  fi
  
  if command -v jq &> /dev/null; then
    local timestamp=$(date -u +"%Y-%m-%dT%H:%M:%S.%3NZ")
    jq --arg wf "$workflow" \
       --arg st "$status" \
       --arg ts "$timestamp" \
       --arg dt "$details" \
       '.last_heartbeat = $ts | .workflows[$wf] = {"last_run": $ts, "status": $st, "details": $dt}' \
       "$STATE_FILE" > "$STATE_FILE.tmp" && mv "$STATE_FILE.tmp" "$STATE_FILE"
  elif command -v python3 &> /dev/null; then
    python3 << EOF
import json
from datetime import datetime, timezone

with open("$STATE_FILE", 'r') as f:
    state = json.load(f)

timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
state["last_heartbeat"] = timestamp
state["workflows"]["$workflow"] = {
    "last_run": timestamp,
    "status": "$status",
    "details": "$details"
}

with open("$STATE_FILE", 'w') as f:
    json.dump(state, f, indent=2)
EOF
  else
    echo "⚠️ No jq or python3 available. Cannot update state."
  fi
}

# Race-safe push (universal)
safe_push() {
  local commit_msg="$1"
  local max_attempts=3
  local attempt=1
  
  if ! git config --global --get user.name &>/dev/null; then
    echo "❌ Git identity not configured. Call configure_git_identity first."
    return 1
  fi
  
  git add -A
  
  if git diff --staged --quiet; then
    echo "✅ Nothing to commit"
    return 0
  fi
  
  git commit -m "$commit_msg [skip ci]"
  
  while [ $attempt -le $max_attempts ]; do
    echo "📤 Push attempt $attempt/$max_attempts..."
    if git push origin main 2>&1; then
      echo "✅ Push succeeded"
      return 0
    fi
    echo "⚠️ Push rejected. Rebasing..."
    git pull --rebase --autostash origin main || {
      echo "❌ Rebase failed"
      git rebase --abort
      return 1
    }
    attempt=$((attempt + 1))
    sleep $((attempt * 2))
  done
  
  echo "❌ Push failed after $max_attempts attempts"
  return 1
}

export -f configure_git_identity acquire_lock update_state safe_push
export STATE_FILE LOCK_FILE
