import json

import click
import yaml
from aspylogger.services.logging_setup import configure_logging
from aspynotifications import get_destinations_service, get_notification_facade
from aspynotifications.config.destination_config import SlackChannelDestinationConfig
from aspynotifications_dtos.notifications_dtos import (
    CreateDestinationRequest,
    SlackChannelDestinationConfigDTO,
    UpdateDestinationRequest,
)
from aspynotifications_sdk import get_notifications_sdk_config
from pydantic import ValidationError

from aspynotifications_cli import load_aspynotifications_cli_config


async def update_slack_channel_destination_by_name_handler(
    file_path: str,
    output_format: str,
    config_files: list[str] | None = None,
) -> None:
    load_aspynotifications_cli_config(config_files=config_files)
    configure_logging()

    adapter = get_notifications_sdk_config().notifications_sdk.notification_client.adapter
    if adapter.type != "FACADE":
        raise click.ClickException("This command requires the local FACADE adapter.")

    try:
        with open(file_path, encoding="utf-8") as file:
            request = CreateDestinationRequest.model_validate(yaml.safe_load(file))
    except (ValidationError, yaml.YAMLError):
        raise click.ClickException(
            f"Invalid Slack destination YAML: {file_path}"
        ) from None

    if (
        not isinstance(request.config, SlackChannelDestinationConfigDTO)
        or not request.config.webhook_url
    ):
        raise click.ClickException("A slack_channel config with webhook_url is required.")

    destination = await get_destinations_service().get_destination_by_name(request.name)
    if destination is None:
        raise click.ClickException(f"Slack destination not found: {request.name}")
    if not isinstance(destination.config, SlackChannelDestinationConfig):
        raise click.ClickException(f"Expected a Slack channel destination: {request.name}")

    result = await get_notification_facade().update_destination(
        UpdateDestinationRequest(
            id=destination.id,
            provider=request.provider,
            template=request.template,
            config=request.config,
        )
    )
    if output_format == "json":
        click.echo(json.dumps({"id": result.id, "name": result.name}, indent=2))
    else:
        click.echo(f"Updated Slack channel destination: {result.name} ({result.id})")
