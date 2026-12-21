# Connect to Codex in the ChatGPT app

The Quotalogic plugin adds skills and connects Codex to your company’s data.

## Personal setup

### Install the Quotalogic plugin

1. Open the ChatGPT desktop app.
2. Select **Plugins** in the sidebar.
3. Click **Add**, then **Add marketplace**.
4. Enter `intergalactic-planb/plugins` in **Source**.
5. Leave **Git ref** and **Sparse paths** empty.
6. Click **Add marketplace**.
7. On the **Personal** tab, find **Quotalogic Plugins**.
8. Click **+** next to `quotalogic`.
9. On the page that opens, sign in with your Quotalogic account.
10. Check the company name and confirm access.
11. Wait for the “Quotalogic plugin installed” message.
12. Start a new conversation on the **Codex** tab and send “Show my catalogs”.
13. Check that Codex lists your company’s catalogs.

## Workspace setup

### For workspace admins

1. Open **Admin Console** and select your workspace.
2. Open **Plugins → Add → Import marketplace**.
3. Enter `https://github.com/intergalactic-planb/plugins` in **Source**.
4. Leave **Path** empty.
5. Enter `main` in **Branch, tag, or commit**.
6. Authorize access to the GitHub repository and complete the import.
7. In **Admin Console → Plugins**, open the **Quotalogic** card.
8. Under **Installation policy**, select **Available** so members can install the plugin from the workspace tab.

### For workspace members

#### Install the Quotalogic plugin

1. Open the ChatGPT desktop app.
2. Open the profile menu and select your organization’s workspace.
3. Open **Plugins** in the sidebar.
4. Select the tab with your organization’s name.
5. Open the **Quotalogic** card and click **Install**.
6. On the page that opens, sign in with your Quotalogic account.
7. Check the company name and confirm access.
8. Wait for the “Quotalogic plugin installed” message.
9. Start a new conversation on the **Codex** tab and send “Show my catalogs”.
10. Check that Codex lists your company’s catalogs.
