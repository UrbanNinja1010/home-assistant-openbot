#!/usr/bin/env bash
set -euo pipefail
[[ $1 =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
sed -i -E "s|openbot:[0-9.]+$|openbot:$1|;s|/v[0-9.]+/docker/|/v$1/docker/|" openbot/Dockerfile
sed -i "s/^version:.*/version: \"$1-1\"/" openbot/config.yaml
sed -i "1i## $1-1\n\nUpdate to [OpenBot $1](https://github.com/openbot-hub/openbot/releases/tag/v$1).\n" openbot/CHANGELOG.md
