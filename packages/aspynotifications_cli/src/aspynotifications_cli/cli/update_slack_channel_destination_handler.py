import json

import structlog
from aspylogger.services.logging_setup import configure_logging
from aspynotifications_dtos.notifications_dtos import (
    SlackChannelDestinationConfigDTO,
    UpdateDestinationRequest,
)
from aspynotifications_sdk import get_notifications_sdk

from aspynotifications_cli import load_aspynotifications_cli_config

logger = structlog.get_logger(__name__)


async def update_slack_channel_destination_handler(
    destination_id: str,
    provider: str,
    template: str,
    output_format: str,
    config_files: list[str] | None = None,
    webhook_url: str | None = None,
) -> None:
    log = logger.bind(function="update_slack_channel_destination_handler")

    load_aspynotifications_cli_config(config_files=config_files)
    configure_logging()
    result = await get_notifications_sdk().update_destination(
        UpdateDestinationRequest(
            id=destination_id,
            provider=provider,
            template=template,
            config=SlackChannelDestinationConfigDTO(webhook_url=webhook_url),
        )
    )
    data = result.model_dump(mode="json")
    log.info(
        "update_slack_channel_destination_handler",
        destination_id=destination_id,
    )
    if output_format == "json":
        print(json.dumps(data, indent=2))
    else:
        print(f"Updated Slack channel destination: {data['name']} ({data['id']})")
