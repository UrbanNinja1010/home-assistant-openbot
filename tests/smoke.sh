#!/usr/bin/env bash
set -exuo pipefail
version=$(sed -n 's/^FROM .*://p' openbot/Dockerfile)
if docker container inspect ha-openbot-test >/dev/null 2>&1; then echo "Test container name in use"; exit 1; fi
profile=$(mktemp)
trap 'docker inspect -f '{{.State.ExitCode}}' ha-openbot-test || true; docker logs ha-openbot-test || true; docker rm -fv ha-openbot-test || true; rm -f "$profile"' EXIT
curl -fsSL "https://raw.githubusercontent.com/openbot-hub/openbot/v$version/docker/seccomp.json" > "$profile"
python3 tests/check.py "$profile"
docker build -t ha-openbot-test openbot
test "$(docker inspect -f '{{index .Config.Labels "org.opencontainers.image.version"}}' ha-openbot-test)" = "$version"
docker run -d --name ha-openbot-test --security-opt "seccomp=$profile" --shm-size 1g ha-openbot-test
for i in {1..2}; do
  status=""
  for attempt in {1..120}; do
    test "$(docker inspect -f '{{.State.Running}}' ha-openbot-test)" = true
    if docker exec -u 1000 ha-openbot-test test -S /run/openbot/control.sock; then
      status=$(docker exec -u 1000 -w /data -e HOME=/data ha-openbot-test openbot status)
      if grep -Fq "Account: signed out" <<<"$status"; then break; fi
    fi
    sleep 1
  done
  grep -Fxq "OpenBot $version" <<<"$status"
  grep -Fq "Account: signed out" <<<"$status"
  docker exec ha-openbot-test grep -Eq '^Uid:[[:space:]]+1000' /proc/1/status
  docker exec ha-openbot-test grep -Eq '^NoNewPrivs:[[:space:]]+1' /proc/1/status
  if [[ $i == 1 ]]; then
    docker exec -u 1000 ha-openbot-test touch /data/.smoke
    docker restart -t 60 ha-openbot-test
  else
    docker exec -u 1000 ha-openbot-test test -f /data/.smoke
  fi
done
docker stop -t 60 ha-openbot-test
test "$(docker inspect -f '{{.State.ExitCode}}' ha-openbot-test)" = 0
