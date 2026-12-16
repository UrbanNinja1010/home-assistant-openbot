# OpenBot for Home Assistant

Experimental community app for a headless [OpenBot](https://github.com/openbot-hub/openbot) Remote server on Home Assistant OS. Targets Raspberry Pi 5 (64-bit) and x86-64. The app builds from a fixed upstream release. No model is bundled.

**Experimental.** Keep protection mode enabled. Use Home Assistant’s **Open Web UI** to sign in by email. After setup, use the OpenBot clients for conversations.

## Installation

[Add this repository to Home Assistant](https://my.home-assistant.io/redirect/supervisor_addon/?repository_url=https%3A%2F%2Fgithub.com%2FUrbanNinja1010%2Fhome-assistant-openbot), refresh the app store, then install **OpenBot (experimental)**. Alternatively copy just the openbot directory into /addons/openbot on an HA OS host and refresh the store. Start the app and check its log before signing in. See [setup and restore](openbot/DOCS.md).

## How it works

The launcher changes ownership of the /data mount point, drops to UID 1000, removes Supervisor token variables and loads a native-architecture filter derived from the checksum-verified upstream seccomp file. It omits secondary ABIs and capability-dependent rules except chroot, which Chromium uses inside its sandbox. No extra container capabilities are requested. It tests a user namespace before replacing itself with upstream tini. AppArmor stays enabled. No host paths, published ports or Home Assistant API access are requested. The setup service accepts only Supervisor connections on the internal network and calls the local OpenBot control socket. The remote client connects through OpenBot. Connecting an MCP server is a separate choice.

## Maintenance

GitHub Actions checks the latest stable release every six hours. Changes in upstream Dockerfile, Compose or seccomp stop the job for manual inspection. Otherwise both native runners build and smoke-test the candidate before a version and changelog PR. Enable “Allow GitHub Actions to create and approve pull requests” for automated PR creation. Review manually. If PR creation fails after push, open the PR from the existing updates branch.

Run bash tests/smoke.sh on a disposable Linux Docker host with Python 3, PyYAML, libseccomp and curl. Reserve the name ha-openbot-test, network openbot-ci and subnet 172.30.32.0/24 for the test. Never run this test on a Home Assistant host. It uses upstream Docker settings and checks startup, CLI status, persistence across restart and graceful shutdown. This does not reproduce Supervisor. Before release, test the actual HA OS installation on both architectures, including login, a remote conversation, restart, backup and restore, and record available memory and the shared memory log line.

The MIT license covers this wrapper only. OpenBot is separately licensed. Review [upstream terms](https://github.com/openbot-hub/openbot/blob/v0.90.0/LICENSE) before use.
