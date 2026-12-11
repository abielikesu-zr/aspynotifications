# Local Notifications Bootstrap Test

Activate the repository's `.venv`. Use the local YAML files in `bootstrap/001-init` and `bootstrap/002` with dummy webhook URLs. The test configuration in `bootstrap/config` uses the FACADE adapter. Patch records, data, and logs are stored separately in `poc/data`.

## Run All Patches

```bash
cd /home/zrp0/Workspace/aspynotifications/poc/bootstrap
env NOTIFICATIONS_CONFIG_PATH="$PWD/config" \
  notifications-worker bootstrap --app-id aspynotifications_worker \
  --config-file "$PWD/config"
```

The bootstrap applies `001-init` and then `002`. It skips patches that have already been applied successfully in this PoC. Run from `poc/bootstrap` so the repository's usual `monoconfig/zrp0` settings do not override the PoC.

`--config-file` tells the worker where to load its configuration. `NOTIFICATIONS_CONFIG_PATH` passes the same directory to the `notify` commands inside the patches.

## Force Only Patch 002

```bash
cd /home/zrp0/Workspace/aspynotifications/poc/bootstrap
env NOTIFICATIONS_CONFIG_PATH="$PWD/config" \
  notifications-worker bootstrap --app-id aspynotifications_worker \
  --config-file "$PWD/config" \
  --patch-version 002 --force
```

`--patch-version 002` selects only that patch, and `--force` reruns it even if it already succeeded. On an empty store, run the full bootstrap first so the destinations that `002` updates exist.

Both commands write patch logs to `poc/data/patch-logs/`.

## asCloud Variables

Configure these properties on the `aspynotifications_worker` application in each environment. Use the corresponding webhook URL and enable masking for each property. The `example.invalid` values in the PoC YAML files are for local tests only.

### Case 1: `001-init`

Keep this property if it already exists. `001-slack-provider.yaml.j2` uses it to render the provider YAML.

| Variable | Value | Tag |
| --- | --- | --- |
| `g_app_bootstrap_slack_provider_webhook_url` | Webhook URL for `slack-provider` | `bootstrap` |

### Case 2: `002`

Add one property per destination. Each template renders the YAML for one update by name.

| Variable | Value | Tag |
| --- | --- | --- |
| `g_app_bootstrap_entity_slack_webhook_url` | Webhook URL for `entity-slack-destination` | `bootstrap` |
| `g_app_bootstrap_bot_installed_slack_webhook_url` | Webhook URL for `bot-installed-slack-destination` | `bootstrap` |
| `g_app_bootstrap_ingestion_started_slack_webhook_url` | Webhook URL for `ingestion-started-slack-destination` | `bootstrap` |
| `g_app_bootstrap_ingestion_completed_slack_webhook_url` | Webhook URL for `ingestion-completed-slack-destination` | `bootstrap` |
| `g_app_bootstrap_ingestion_failed_slack_webhook_url` | Webhook URL for `ingestion-failed-slack-destination` | `bootstrap` |
| `g_app_bootstrap_document_changed_slack_webhook_url` | Webhook URL for `document-changed-slack-destination` | `bootstrap` |
| `g_app_bootstrap_bot_response_cache_invalidated_slack_webhook_url` | Webhook URL for `bot-response-cache-invalidated-slack-destination` | `bootstrap` |
| `g_app_bootstrap_bot_response_cached_slack_webhook_url` | Webhook URL for `bot-response-cached-slack-destination` | `bootstrap` |
| `g_app_bootstrap_ci_slack_webhook_url` | Webhook URL for `ci-slack-destination` | `bootstrap` |
