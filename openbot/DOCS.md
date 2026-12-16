# First run

1. Start the app. Check Logs for UID 1000 and shared memory. Below 1024 MiB, Chromium can fall back to slower temporary storage. If namespace creation or filter installation fails, stop and report the host architecture, HA OS version and sanitized error. Do not disable sandboxing.
2. Choose **Open Web UI** in Home Assistant. Enter your OpenBot email, select **Send sign-in code**, then enter the code in the same tab. Only the intended owner should have access to setup while the server is unclaimed.
3. When the server is online, choose **Open OpenBot**. Sign in with the same account, select the server and connect an AI provider. The setup page shows status after sign-in. It cannot change or sign out the account.

The setup page uses Home Assistant Ingress. Keep the upstream setup listener off. The email and code go through your Home Assistant instance to OpenBot. Never paste them in logs or issues.

## Recovery

Create an encrypted Home Assistant backup including this app before every update and keep a copy off-device. The cold backup setting requests a stop during backup. Treat the archive as a credential. For recovery stop the current instance, restore the complete app backup with its matching version, then start only one copy and check status and conversations. Never point an older release at migrated data. Backup and restore still need a live test.

## Update checklist

1. Check the version at the top of the changelog. The suffix after the dash is the Home Assistant wrapper revision.
2. Confirm you have a recent encrypted backup including OpenBot, its matching version and the key to decrypt the backup. A cold backup briefly interrupts service.
3. Update through Home Assistant. Wait for the build to finish. Start the app if it was stopped.
4. Check **Open Web UI** for the new version and online status. Open an existing conversation, check the selected provider and send a test message.

The uptime counter starts with the setup service. Available memory is OpenBot’s view of available RAM and its ceiling, not the app’s own process usage. A large shared-memory figure in the startup log is capacity, not allocated RAM.

## Troubleshooting

| Symptom | First check |
| --- | --- |
| App or update missing | Check the repository URL, refresh the app store and compare your installed version with the changelog. |
| Build cannot pull an image | Check free storage, DNS and access to GHCR and GitHub. Retry later if the upstream image is still publishing. |
| Chromium mentions sys_chroot or zygote | Check that you have at least wrapper 0.90.0-2. Keep protection mode on. Report the architecture and sanitized startup lines if the crash persists. |
| Setup says server unavailable | Check that the app is running and open it through Home Assistant. Check Logs for namespace, permission or network errors. |
| Code expired or page reloaded | Request a fresh code. Wait 30 seconds between requests. A pending code belongs to one open tab. |
| Signed in but offline | Check outbound internet and OpenBot account connectivity. Check the app log before trying another login. |
| Provider not installed | Configure the provider you intend to use in OpenBot. Other optional provider warnings can appear on a working server. |

Changing accounts from the setup page is intentionally unavailable. Signing out alone does not erase the old account’s conversations, keys and workspace. Never share an existing data volume with a different owner.
