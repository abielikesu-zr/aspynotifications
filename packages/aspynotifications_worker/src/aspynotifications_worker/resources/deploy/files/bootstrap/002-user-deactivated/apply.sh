#!/usr/bin/env bash
set -eu

notify create-policy \
  --from-file 001-user-deactivated-notification-policy.yaml \
  --output-format json \
  --skip-if-exists \
  --config-file "$NOTIFICATIONS_CONFIG_PATH"
