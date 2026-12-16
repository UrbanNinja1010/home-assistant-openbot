<img src="openbot/icon.png" width="82" height="82" alt="">

# OpenBot for Home Assistant

[![App tests](https://github.com/UrbanNinja1010/home-assistant-openbot/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/UrbanNinja1010/home-assistant-openbot/actions/workflows/test.yml)
[![Upstream review](https://github.com/UrbanNinja1010/home-assistant-openbot/actions/workflows/update.yml/badge.svg?branch=main)](https://github.com/UrbanNinja1010/home-assistant-openbot/actions/workflows/update.yml)

Run an [OpenBot](https://github.com/openbot-hub/openbot) Remote server on your always-on Home Assistant OS machine. Sign in through Home Assistant, then use the OpenBot web, desktop or phone client while your computer is off.

**Experimental community app.** You need Home Assistant with Supervisor, an OpenBot account, internet access and an AI provider. The app does not bundle a model or automatically grant access to your smart home.

[![Add repository to Home Assistant](https://my.home-assistant.io/badges/supervisor_addon.svg)](https://my.home-assistant.io/redirect/supervisor_addon/?repository_url=https%3A%2F%2Fgithub.com%2FUrbanNinja1010%2Fhome-assistant-openbot)

## Install

1. Add the repository above. Alternatively, open **Settings → Apps → App store → ⋮ → Repositories** and paste `https://github.com/UrbanNinja1010/home-assistant-openbot`.
2. Install **OpenBot (experimental)**. The first build downloads the upstream image. Keep protection mode enabled and start the app.
3. Choose **Open Web UI**, enter your OpenBot email and verify the code in the same tab. Only trusted users should have access while the server is unclaimed.
4. When the server is online, open [OpenBot](https://openbot.run/app) with the same account. Select the server, connect a provider and send a test message.

The setup page shows connection status, app version, uptime and available memory. Use the OpenBot client for conversations. No port forwarding, SSH or separate Docker installation is required.

[Setup and troubleshooting](openbot/DOCS.md) · [Changelog](openbot/CHANGELOG.md) · [Security](SECURITY.md) · [Maintenance](MAINTAINING.md)

## Compatibility

| Platform | Evidence |
| --- | --- |
| AMD64 / x86-64 | Home Assistant OS installation and sign-in reported working on a Dell OptiPlex with 0.90.0-3. Native Docker CI covers subsequent builds. |
| AArch64 / ARM64 | Native Docker CI. Physical Home Assistant OS validation still needed. |
| Home Assistant Container or Core without Supervisor | Use [upstream Docker instructions](https://github.com/openbot-hub/openbot/blob/main/docs/docker.md) instead. |

Browser tests use a simulated email exchange. The recovery test uses a signed-out server and a disposable Docker volume. It does not certify Home Assistant backup restoration, live provider sessions or every agent feature.

## Updates

A scheduled workflow checks stable OpenBot releases every six hours. It compares upstream files and tests candidates on both architectures. A maintainer reviews each update before merging. An upstream release alone changes nothing on your host.

Home Assistant reads the repository’s main branch. For example, **0.90.0-4** means OpenBot **0.90.0** with wrapper revision **4**. Wrapper changes use the same Home Assistant update process.

Keep automatic installation off if you want to review migrations. Read the changelog and make an encrypted backup including this app first. If the update is missing, choose **Check for updates** in the app store. After updating, check the version in **Open Web UI** and confirm your conversations are accessible.

**Never run an older image against migrated data.** See [recovery instructions](openbot/DOCS.md#recovery).

## Trust and licensing

The app builds from a versioned upstream image. It runs OpenBot as UID 1000 with AppArmor enabled and a checksum-verified syscall policy. Ingress serves setup through Supervisor. No host paths, published ports, Docker socket or Home Assistant API access are requested. Agents can access their shared data and reachable network services. Cloud AI providers receive the inputs you send to them.

This independent wrapper is [MIT licensed](LICENSE). OpenBot has its own [PolyForm Noncommercial license](https://github.com/openbot-hub/openbot/blob/main/LICENSE). The wrapper license does not grant additional rights to OpenBot.
