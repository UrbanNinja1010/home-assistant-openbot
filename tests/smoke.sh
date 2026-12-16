#!/usr/bin/env bash
set -euo pipefail
version=$(sed -n 's/^FROM .*://p' openbot/Dockerfile)
if docker container inspect ha-openbot-test >/dev/null 2>&1; then echo "Test container name in use"; exit 1; fi
if docker network inspect openbot-ci >/dev/null 2>&1; then exit 1; fi
work=$(mktemp -d)
profile="$work/profile.json"
volume="openbot-ci-$$"
cleanup() {
  docker logs ha-openbot-test 2>&1 | tail -60 || true
  docker rm -fv ha-openbot-test || true
  docker network rm openbot-ci || true
  docker volume rm "$volume" "$volume-restore" || true
  rm -f "$profile" "$work/state.tar"
  rmdir "$work" || true
}
trap cleanup EXIT
curl -fsSL "https://raw.githubusercontent.com/openbot-hub/openbot/v$version/docker/seccomp.json" > "$profile"
python3 tests/ingress_test.py
python3 tests/check.py "$profile"
docker build -t ha-openbot-test openbot
case "$(uname -m)" in
  x86_64) arch=amd64 ;;
  aarch64) arch=arm64 ;;
  *) echo "Unsupported test architecture"; exit 1 ;;
esac
test "$(docker image inspect -f '{{.Architecture}}' ha-openbot-test)" = "$arch"
test "$(docker inspect -f '{{index .Config.Labels "org.opencontainers.image.version"}}' ha-openbot-test)" = "$version"
docker network create --subnet=172.30.32.0/24 openbot-ci
start_server() {
  docker run -v "$1:/data" --network openbot-ci --ip 172.30.32.3 -d --name ha-openbot-test --security-opt "seccomp=$profile" --shm-size 1g ha-openbot-test
}
start_server "$volume"
for i in 1 2 3; do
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
  docker run --rm --network openbot-ci --ip 172.30.32.2 --entrypoint python3 ha-openbot-test -c '
from urllib.request import urlopen
import json
base="http://172.30.32.3:8099/"
assert b"Sign in to OpenBot" in urlopen(base,timeout=5).read()
data=json.load(urlopen(base+"status",timeout=5))
assert data["state"]=="login" and data["version"] and data["uptime"]>=0
'
  if docker exec ha-openbot-test curl -fsS --max-time 3 http://127.0.0.1:8099/; then exit 1; fi
  if [[ $i == 1 ]]; then
    docker exec -u 1000 ha-openbot-test touch /data/.smoke
    docker restart -t 60 ha-openbot-test
  else
    docker exec -u 1000 ha-openbot-test test -f /data/.smoke
  fi
  if [[ $i == 2 ]]; then
    docker stop -t 60 ha-openbot-test
    test "$(docker inspect -f '{{.State.ExitCode}}' ha-openbot-test)" = 0
    docker rm ha-openbot-test
    docker run --rm -v "$volume:/data:ro" --entrypoint tar ha-openbot-test -C /data -cf - . > "$work/state.tar"
    docker run -i --rm -v "$volume-restore:/data" --entrypoint tar ha-openbot-test -C /data -xf - < "$work/state.tar"
    start_server "$volume-restore"
  fi
done
docker stop -t 60 ha-openbot-test
test "$(docker inspect -f '{{.State.ExitCode}}' ha-openbot-test)" = 0
