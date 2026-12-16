# First run

1. Start the app. Check Logs for UID 1000 and shared memory. Below 1024 MiB, Chromium can fall back to slower temporary storage. If namespace creation or filter installation fails, stop and report the host architecture, HA OS version and sanitized error. Do not disable sandboxing.
2. Choose **Open Web UI** in Home Assistant. Enter your OpenBot email, select **Send sign-in code**, then enter the code in the same tab. Only the intended owner should have access to setup while the server is unclaimed.
3. When the server is online, choose **Open OpenBot**. Sign in with the same account, select the server and connect an AI provider. The setup page shows status after sign-in. It cannot change or sign out the account.

The setup page uses Home Assistant Ingress. Keep the upstream setup listener off. The email and code go through your Home Assistant instance to OpenBot. Never paste them in logs or issues.

## Recovery

Create an encrypted Home Assistant backup including this app before every update and keep a copy off-device. The cold backup setting requests a stop during backup. Treat the archive as a credential. For recovery stop the current instance, restore the complete app backup with its matching version, then start only one copy and check status and conversations. Never point an older release at migrated data. Backup and restore still need a live test.
