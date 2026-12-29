#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
rev=${GITHUB_SHA:-$(git rev-parse HEAD)}
out=${OUT:-.evidence}
mkdir -p "$out"
build() {
  local service file
  for service in backend nginx; do
    file=Dockerfile
    if [[ $service == nginx ]]; then file=nginx/Dockerfile; fi
    docker buildx build --progress plain --load "$@" \
      --label "org.opencontainers.image.source=https://github.com/${GITHUB_REPOSITORY:-local/selab}" \
      --label "org.opencontainers.image.revision=$rev" \
      --build-arg "APP_VERSION=$rev" -t "lab6-$service:$rev" -f "$file" .
  done
}
stamp() { python3 -c 'import time; print(time.monotonic())'; }
start=$(stamp)
build --no-cache
middle=$(stamp)
build
end=$(stamp)
python3 - "$start" "$middle" "$end" <<'PY' | tee "$out/timing.txt"
import sys
a,b,c=map(float,sys.argv[1:])
cold,warm=b-a,c-b
print(f'No cache: {cold:.3f}s | Cache: {warm:.3f}s | Change: {(warm/cold-1)*100:+.2f}%')
PY
docker image inspect --format '{{.Id}}' "lab6-backend:$rev" "lab6-nginx:$rev" > "$out/ids.txt"
docker save -o "$out/images.tar" "lab6-backend:$rev" "lab6-nginx:$rev"
