from typing import Any

import structlog
from aspyadapters.adapters.http_client import AspyHttpClient
from aspyplugs.registry import register_plugin

from aspynotifications.config.destination_config import SlackChannelDestinationConfig
from aspynotifications.entities.delivery_result import DeliveryResult
from aspynotifications.entities.destination import Destination
from aspynotifications.entities.notification_provider import (
    NotificationProvider,
    SlackProvider,
)
from aspynotifications.ports.notification_provider_sender import (
    INotificationProviderSender,
)

logger = structlog.get_logger(__name__)


@register_plugin("notification_sender", "SLACK")
class SlackNotificationSender(INotificationProviderSender):
    """Slack Incoming Webhook delivery adapter."""

    def __init__(self, http_client: AspyHttpClient) -> None:
        self._http = http_client

    async def send(
        self,
        provider: NotificationProvider,
        destination: Destination,
        message: Any,
    ) -> DeliveryResult:
        provider_config = provider.provider
        if not isinstance(provider_config, SlackProvider):
            raise TypeError("SlackNotificationSender requires a SlackProvider")

        dest_config = destination.config
        if not isinstance(dest_config, SlackChannelDestinationConfig):
            raise TypeError(
                "SlackNotificationSender requires a SlackChannelDestinationConfig"
            )

        webhook_url = dest_config.webhook_url
        if not webhook_url:
            raise ValueError(
                "No Slack webhook_url configured on destination or provider"
            )

        response = await self._http.post(
            webhook_url,
            headers={
                "Content-Type": "application/json",
                "User-Agent": provider_config.config.user_agent,
            },
            payload=message,
        )

        logger.debug(
            "slack_message_accepted",
            provider_name=provider.name,
            status_code=response.status_code,
        )
        return DeliveryResult(
            status="accepted",
            provider_name=provider.name,
            provider_type=provider.provider.type,
            sender_name=self.__class__.__name__,
        )
