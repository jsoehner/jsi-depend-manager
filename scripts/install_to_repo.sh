#!/usr/bin/env bash
# Onboard a local repository to JSI Depend Manager (.github/dependabot.yml + Dependabot Guard workflow).
set -euo pipefail

TARGET_DIR="${1:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[INFO] Detecting ecosystems in ${TARGET_DIR}..."
mkdir -p "${TARGET_DIR}/.github/workflows"

python3 "${SCRIPT_DIR}/detect_ecosystems.py" --local "${TARGET_DIR}" --format yaml \
  > "${TARGET_DIR}/.github/dependabot.yml"

echo "[INFO] Validating generated ${TARGET_DIR}/.github/dependabot.yml..."
python3 "${SCRIPT_DIR}/validate_dependabot_yml.py" --strict-warnings "${TARGET_DIR}/.github/dependabot.yml"

echo "[OK] Generated and validated ${TARGET_DIR}/.github/dependabot.yml."
