FROM ghcr.io/openbot-hub/openbot:0.96.4
USER root
WORKDIR /opt/ha-openbot
RUN apt-get update && apt-get install -y --no-install-recommends python3-minimal libseccomp2 util-linux ca-certificates curl && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL https://raw.githubusercontent.com/openbot-hub/openbot/v0.96.4/docker/seccomp.json -o profile.json && echo "665289e6a1c41045f55166d0b01993c929f71df78e3a3b264f3252bb8e0b3d9e  profile.json" | sha256sum -c -
COPY start.py ingress.py index.html config.yaml ./
ENTRYPOINT ["/usr/bin/python3", "-I", "/opt/ha-openbot/start.py"]
