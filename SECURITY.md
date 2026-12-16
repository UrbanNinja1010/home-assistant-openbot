# Security

Use an isolated test system and disposable account for initial validation. OpenBot agents share access to the data volume, provider credentials and outbound networking, including reachable LAN services. Keep unrelated credentials and Home Assistant tokens out of this app. No MCP endpoint is configured automatically.

Report vulnerabilities privately through GitHub security advisories if available. Otherwise open a public issue requesting a private contact channel without exploit details. Never attach credentials, pairing codes, full logs or backups.

Before first sign-in, restrict Home Assistant access to trusted users. Anyone with access to the setup page can claim an unlinked server. The helper accepts requests from Supervisor (172.30.32.2) only. It retains a single sign-in challenge in memory for up to ten minutes of validity and never logs request details. The OpenBot process handles account storage.
