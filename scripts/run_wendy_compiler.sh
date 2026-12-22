#!/bin/bash
# scripts/run_wendy_local.sh
# Wrapper to ensure environment variables are strictly loaded before execution.

set -e

# Inject your local PAT here or export it in your .bashrc/.zshrc
export GITHUB_TOKEN="${GITHUB_TOKEN:-$(cat ~/.github_token 2>/dev/null)}"

if [ -z "$GITHUB_TOKEN" ]; then
    echo "[H_FAIL] Local execution requires GITHUB_TOKEN. Set it in your environment or ~/.github_token"
    exit 1
fi

python3 -m scripts.wendy_tsm_compiler
