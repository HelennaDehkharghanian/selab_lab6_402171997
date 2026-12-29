#!/bin/bash
set -euo pipefail
: "${GITHUB_SHA:?}" "${GITHUB_REPOSITORY:?}"
prefix=ghcr.io/${GITHUB_REPOSITORY,,}
docker load -i .evidence/images.tar
docker image inspect --format '{{.Id}}' "lab6-backend:$GITHUB_SHA" "lab6-nginx:$GITHUB_SHA" | diff -u .evidence/ids.txt -
for name in backend nginx; do
  for tag in "$GITHUB_SHA" latest; do
    image="$prefix-$name:$tag"
    docker tag "lab6-$name:$GITHUB_SHA" "$image"
    echo "Pushing $image"
    docker push "$image"
  done
done
