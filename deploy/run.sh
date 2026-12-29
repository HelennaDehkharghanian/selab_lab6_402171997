#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${IMAGE_ROOT:?}" "${POSTGRES_PASSWORD:?}" "${VERSION:?}"
if [[ ! -f "${DEPLOY_STATE:-.evidence}/healthy.json" && -n "${BASELINE:-}" && "$BASELINE" != "$VERSION" ]]; then
  python3 -u deploy/release.py "$BASELINE" --bootstrap
fi
python3 -u deploy/release.py "$VERSION"
