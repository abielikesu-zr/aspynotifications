#!/usr/bin/env bash
set -eu

notify create-policy \
  --from-file 001-user-deactivated-notification-policy.yaml \
  --output-format json \
  --skip-if-exists \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 002-entity-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 003-bot-installed-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 004-ingestion-started-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 005-ingestion-completed-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 006-ingestion-failed-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 007-document-changed-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 008-bot-response-cache-invalidated-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 009-bot-response-cached-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify update-slack-channel-destination-by-name \
  --from-file 010-ci-slack-destination.yaml \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"

notify create-basecamp-provider \
  --from-file 011-basecamp-provider.yaml \
  --output-format json \
  --skip-if-exists \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"
