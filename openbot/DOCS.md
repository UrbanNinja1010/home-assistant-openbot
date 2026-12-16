# First run

1. Start the app. Check Logs for UID 1000 and shared memory. Below 1024 MiB, Chromium can fall back to slower temporary storage. If namespace creation or filter installation fails, stop and report the host architecture, HA OS version and sanitized error. Do not disable sandboxing.
2. From an existing authorized Docker host shell, identify the container with the first command below. Replace CONTAINER with that name. Run the login command interactively and type your email and one-time code only into OpenBot.
3. Open [OpenBot Remote](https://openbot.run/app) or the mobile app with the same account, select the server and connect a provider. Check status and send a test message. Restart the app and verify the same server and conversation return.

```sh
docker ps --format '{{.Names}}' | grep '_openbot$'
docker exec -it -u 1000:1000 -w /data -e HOME=/data -e USER=openbot CONTAINER openbot login
docker exec -u 1000:1000 -w /data -e HOME=/data -e USER=openbot CONTAINER openbot status
```

The login and status commands are separate Docker exec processes. The launcher's process-level syscall filter covers the main server and its descendants only. There is no Ingress UI. The built-in setup listener is intentionally off.

## Recovery

Create an encrypted Home Assistant backup including this app before every update and keep a copy off-device. The cold backup setting requests a stop during backup. Treat the archive as a credential. For recovery stop the current instance, restore the complete app backup with its matching version, then start only one copy and check status and conversations. Never point an older release at migrated data. Backup and restore still need a live test.
