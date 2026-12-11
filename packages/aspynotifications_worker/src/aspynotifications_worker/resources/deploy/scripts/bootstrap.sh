#!/bin/sh
set -eu

export NOTIFICATIONS_CONFIG_PATH="$PWD/config"

pip install --extra-index-url https://repo.ascloud.io/aspy/prod/simple/  aspynotifications_cli

chmod u+x "$PWD/bootstrap/001-init/apply.sh"
sed -i 's/\r$//' "$PWD/bootstrap/001-init/apply.sh"

chmod u+x "$PWD/bootstrap/002/apply.sh"
sed -i 's/\r$//' "$PWD/bootstrap/002/apply.sh"

notifications-worker bootstrap --app-id aspynotifications_worker

rm -rf bootstrap