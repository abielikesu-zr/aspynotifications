from typing import Any

import structlog
from aspyadapters.adapters.http_client import AspyHttpClient
from aspyplugs.registry import register_plugin

from aspynotifications.config.destination_config import (
    BasecampCampfireDestinationConfig,
)
from aspynotifications.entities.delivery_result import DeliveryResult
from aspynotifications.entities.destination import Destination
from aspynotifications.entities.notification_provider import (
    BasecampProvider,
    NotificationProvider,
)
from aspynotifications.ports.notification_provider_sender import (
    INotificationProviderSender,
)

logger = structlog.get_logger(__name__)


def _format_campfire_payload(message: Any) -> dict[str, str]:
    if isinstance(message, dict) and "content" in message:
        return {"content": str(message["content"])}
    if isinstance(message, str):
        return {"content": message}
    return {"content": str(message)}


@register_plugin("notification_sender", "BASECAMP")
@register_plugin("notification_sender", "BASECAMP")
class BasecampNotificationSender(INotificationProviderSender):
    """Basecamp Campfire Chatbot delivery adapter."""

    def __init__(self, http_client: AspyHttpClient) -> None:
        self._http = http_client

    async def send(
        self,
        provider: NotificationProvider,
        destination: Destination,
        message: Any,
    ) -> DeliveryResult:
        provider_config = provider.provider
        if not isinstance(provider_config, BasecampProvider):
            raise TypeError("BasecampNotificationSender requires a BasecampProvider")

        dest_config = destination.config
        if not isinstance(dest_config, BasecampCampfireDestinationConfig):
            raise TypeError(
                "BasecampNotificationSender requires a BasecampCampfireDestinationConfig"
            )

        response = await self._http.post(
            dest_config.lines_url,
            headers={
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": provider_config.config.user_agent,
            },
            payload=_format_campfire_payload(message),
        )

        logger.debug(
            "basecamp_message_accepted",
            provider_name=provider.name,
            status_code=response.status_code,
        )
        return DeliveryResult(
            status="accepted",
            provider_name=provider.name,
            provider_type=provider.provider.type,
            sender_name=self.__class__.__name__,
        )
