# Security

Use an isolated test system and disposable account for initial validation. OpenBot agents share access to the data volume, provider credentials and outbound networking, including reachable LAN services. Keep unrelated credentials and Home Assistant tokens out of this app. No MCP endpoint is configured automatically.

Report vulnerabilities privately through GitHub security advisories if available. Otherwise open a public issue requesting a private contact channel without exploit details. Never attach credentials, pairing codes, full logs or backups.

Before first sign-in, restrict Home Assistant access to trusted users. Anyone with access to the setup page can claim an unlinked server. The helper accepts requests from Supervisor (172.30.32.2) only. It retains a single sign-in challenge in memory for up to ten minutes of validity and never logs request details. The OpenBot process handles account storage.

## Runtime boundary

The launcher changes ownership of the /data mount point, drops to UID 1000, removes Supervisor token variables and loads a native-ABI subset of the pinned upstream seccomp policy. Rules gated by capabilities are omitted except the chroot syscall required inside Chromium’s sandbox. No extra container capabilities are requested. The filter covers the main process and descendants. Docker exec sessions are outside this process-level filter.

The setup page exposes connection state, app version, uptime and memory figures. It does not expose a general control API, email, provider keys, session tokens or logout. The upstream network setup listener stays off. Sign-in requires a custom request header and a short-lived challenge. Keep all users with access to the setup page trusted.

The upstream image uses a version tag, not a content digest. The seccomp file is checksum pinned. A passing test is evidence for the image pulled during that run, not a guarantee of byte-identical future builds.
