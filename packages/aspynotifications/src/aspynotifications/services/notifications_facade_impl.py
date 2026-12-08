from typing import Any

import structlog
from aspyevents_dtos.cloud_event_dto import CloudEventDTO
from aspynotifications_dtos.exceptions import ResourceAlreadyExistsError
from aspynotifications_dtos.notifications_dtos import (
    ActivateNotificationPolicyRequest,
    CreateDestinationRequest,
    CreateNotificationPolicyRequest,
    CreateTemplateRequest,
    DeactivateNotificationPolicyRequest,
    DestinationDTO,
    NotificationPolicyDTO,
    NotificationSubscriptionsDTO,
    TemplateDTO,
    UpdateDestinationRequest,
    UpdateNotificationPolicyByNameRequest,
    UpdateNotificationPolicyRequest,
    UpdateTemplateRequest,
)
from aspynotifications_dtos.notify_event_request import CreateNotifyRequest
from aspynotifications_dtos.providers_dtos import (
    CreateNotificationProviderRequest,
    NotificationProviderDTO,
    UpdateNotificationProviderRequest,
)
from aspypolicies.entities.aspy_policy import AspyPolicy
from pydantic import TypeAdapter

from aspynotifications.config.destination_config import DestinationConfig
from aspynotifications.config.notification_facade_config import NotificationFacadeConfig
from aspynotifications.entities.destination import Destination
from aspynotifications.entities.exceptions import (
    DestinationAlreadyExistsError,
    DestinationProviderTemplateAlreadyExistsError,
    NotificationPolicyAlreadyExistsError,
    NotificationProviderAlreadyExistsError,
    TemplateAlreadyExistsError,
)
from aspynotifications.entities.template import Template
from aspynotifications.services.destinations_service import DestinationsService
from aspynotifications.services.notification_provider_service import (
    NotificationProviderService,
)
from aspynotifications.services.notifications_facade import NotificationsFacade
from aspynotifications.services.notify_renderer import NotificationTemplateRenderer
from aspynotifications.services.policy_service import NotificationPolicyService
from aspynotifications.services.template_service import TemplateService

logger = structlog.get_logger(__name__)


class NotificationsFacadeImpl(NotificationsFacade):
    def __init__(
        self,
        template_service: TemplateService,
        destinations_service: DestinationsService,
        notification_provider_service: NotificationProviderService,
        notification_policy_service: NotificationPolicyService,
        notification_template_renderer: NotificationTemplateRenderer,
        config: dict[str, Any],
    ) -> None:
        self.config = NotificationFacadeConfig.model_validate(config)
        self._template_service = template_service
        self._destinations_service = destinations_service
        self._notification_provider_service = notification_provider_service
        self._notification_policy_service = notification_policy_service
        self._notification_template_renderer = notification_template_renderer

    async def notify(self, request: CreateNotifyRequest) -> str:
        logger.debug("Processing notification request")

        cloud_event = CloudEventDTO.model_validate(
            request.event.model_dump(exclude_none=True)
        )

        logger.debug(
            "CloudEvent validated",
            event_id=cloud_event.id,
            event_type=cloud_event.type,
            source=cloud_event.source,
            subject=cloud_event.subject,
        )

        event = cloud_event.model_dump(exclude_none=True)

        logger.debug(
            "Building notification policy context",
            event_id=cloud_event.id,
        )

        context = self._notification_policy_service.event_to_context(event)

        logger.debug(
            "Notification policy context built",
            event_id=cloud_event.id,
            context=context,
        )

        logger.debug(
            "Finding matching notification policies",
            event_id=cloud_event.id,
            event_type=cloud_event.type,
            subject=cloud_event.subject,
        )

        policies = await self._notification_policy_service.find_matching_policies(event)

        logger.debug(
            "Notification policies matched",
            event_id=cloud_event.id,
            policy_count=len(policies),
            policies=[policy.name for policy in policies],
        )

        destination_names: list[str] = []
        seen_destination_names: set[str] = set()

        for policy in policies:
            logger.debug(
                "Processing notification policy destinations",
                event_id=cloud_event.id,
                policy=policy.name,
                destinations=policy.destinations,
            )

            for destination_name in policy.destinations:
                if destination_name not in seen_destination_names:
                    seen_destination_names.add(destination_name)
                    destination_names.append(destination_name)

        logger.debug(
            "Notification destinations resolved from policies",
            event_id=cloud_event.id,
            destination_count=len(destination_names),
            destinations=destination_names,
        )

        for destination_name in destination_names:
            logger.debug(
                "Loading notification destination",
                event_id=cloud_event.id,
                destination=destination_name,
            )

            destination = await self._destinations_service.get_destination_by_name(
                destination_name
            )

            if destination is None:
                logger.error(
                    "Notification destination not found",
                    event_id=cloud_event.id,
                    destination=destination_name,
                )
                raise LookupError(f"Destination not found: {destination_name}")

            logger.debug(
                "Notification destination loaded",
                event_id=cloud_event.id,
                destination=destination.name,
                template=destination.template,
                provider=destination.provider,
            )

            logger.debug(
                "Loading notification template",
                event_id=cloud_event.id,
                template=destination.template,
            )

            template = await self._template_service.get_template_by_name(
                destination.template
            )

            if template is None:
                logger.error(
                    "Notification template not found",
                    event_id=cloud_event.id,
                    template=destination.template,
                )
                raise LookupError(f"Template not found: {destination.template}")

            logger.debug(
                "Notification template loaded",
                event_id=cloud_event.id,
                template=template.name,
            )

            logger.debug(
                "Loading notification provider",
                event_id=cloud_event.id,
                provider=destination.provider,
            )

            provider = await self._notification_provider_service.get_notification_provider_by_name(
                destination.provider
            )

            if provider is None:
                logger.error(
                    "Notification provider not found",
                    event_id=cloud_event.id,
                    provider=destination.provider,
                )
                raise LookupError(f"Provider not found: {destination.provider}")

            logger.debug(
                "Notification provider loaded",
                event_id=cloud_event.id,
                provider=provider.name,
                provider_type=provider.provider.type,
            )

            logger.debug(
                "Rendering notification",
                event_id=cloud_event.id,
                destination=destination.name,
                template=template.name,
                provider=provider.name,
            )

            message = self._notification_template_renderer.render(
                destination=destination,
                template=template,
                context=context,
            )

            logger.debug(
                "Notification rendered",
                event_id=cloud_event.id,
                destination=destination.name,
            )

            logger.debug(
                "Sending notification",
                event_id=cloud_event.id,
                destination=destination.name,
                provider=provider.name,
                provider_type=provider.provider.type,
            )

            await self._notification_provider_service.send(
                provider=provider,
                destination=destination,
                message=message,
            )

            logger.debug(
                "Notification sent",
                event_id=cloud_event.id,
                destination=destination.name,
                provider=provider.name,
            )

        logger.info(
            "Notification delivered",
            event_id=cloud_event.id,
            policy_count=len(policies),
            destination_count=len(destination_names),
        )

        return "ok"

    async def get_subscriptions(self) -> NotificationSubscriptionsDTO:
        subscriptions = await self._notification_policy_service.get_subscriptions()

        return NotificationSubscriptionsDTO(
            subscriptions=subscriptions,
        )

    async def create_notification_policy(
        self,
        request: CreateNotificationPolicyRequest,
    ) -> NotificationPolicyDTO:
        try:
            policy = await self._notification_policy_service.create_notification_policy(
                name=request.name,
                subject=request.subject,
                envelope_policies=[
                    AspyPolicy.model_validate(policy.model_dump())
                    for policy in request.envelope_policies
                ],
                destination_policies=[
                    AspyPolicy.model_validate(policy.model_dump())
                    for policy in request.destination_policies
                ],
                destinations=request.destinations,
            )
        except NotificationPolicyAlreadyExistsError as exc:
            raise ResourceAlreadyExistsError(str(exc)) from exc
        return NotificationPolicyDTO.model_validate(policy.model_dump())

    async def update_notification_policy(
        self,
        request: UpdateNotificationPolicyRequest,
    ) -> NotificationPolicyDTO:
        policy = await self._notification_policy_service.update_notification_policy(
            policy_id=request.id,
            subject=request.subject,
            envelope_policies=[
                AspyPolicy.model_validate(policy.model_dump())
                for policy in request.envelope_policies
            ],
            destination_policies=[
                AspyPolicy.model_validate(policy.model_dump())
                for policy in request.destination_policies
            ],
            destinations=request.destinations,
        )
        return NotificationPolicyDTO.model_validate(policy.model_dump())

    async def update_notification_policy_by_name(
        self,
        request: UpdateNotificationPolicyByNameRequest,
    ) -> NotificationPolicyDTO:
        existing_policy = (
            await self._notification_policy_service.get_notification_policy_by_name(
                request.name
            )
        )
        if existing_policy is None:
            raise LookupError(f"Notification policy not found: {request.name}")

        policy = await self._notification_policy_service.update_notification_policy(
            policy_id=existing_policy.id,
            subject=request.subject,
            envelope_policies=[
                AspyPolicy.model_validate(policy.model_dump())
                for policy in request.envelope_policies
            ],
            destination_policies=[
                AspyPolicy.model_validate(policy.model_dump())
                for policy in request.destination_policies
            ],
            destinations=request.destinations,
        )
        return NotificationPolicyDTO.model_validate(policy.model_dump())

    async def activate_notification_policy(
        self,
        request: ActivateNotificationPolicyRequest,
    ) -> NotificationPolicyDTO:
        policy = await self._notification_policy_service.activate_notification_policy(
            request.policy_id
        )
        return NotificationPolicyDTO.model_validate(policy.model_dump())

    async def deactivate_notification_policy(
        self,
        request: DeactivateNotificationPolicyRequest,
    ) -> NotificationPolicyDTO:
        policy = await self._notification_policy_service.deactivate_notification_policy(
            request.policy_id
        )
        return NotificationPolicyDTO.model_validate(policy.model_dump())

    async def create_template(self, request: CreateTemplateRequest) -> TemplateDTO:
        template = Template.model_validate(request.model_dump())
        try:
            created_template = await self._template_service.create_template(template)
        except TemplateAlreadyExistsError as exc:
            raise ResourceAlreadyExistsError(str(exc)) from exc
        return TemplateDTO.model_validate(created_template.model_dump())

    async def update_template(self, request: UpdateTemplateRequest) -> TemplateDTO:
        template = Template.model_validate(request.model_dump())
        updated_template = await self._template_service.update_template(template)
        return TemplateDTO.model_validate(updated_template.model_dump())

    async def create_destination(
        self,
        request: CreateDestinationRequest,
    ) -> DestinationDTO:
        config: DestinationConfig = TypeAdapter(DestinationConfig).validate_python(
            request.config.model_dump()
        )
        try:
            destination = await self._destinations_service.create_destination(
                name=request.name,
                provider=request.provider,
                template=request.template,
                config=config,
            )
        except (
            DestinationAlreadyExistsError,
            DestinationProviderTemplateAlreadyExistsError,
        ) as exc:
            raise ResourceAlreadyExistsError(str(exc)) from exc
        return DestinationDTO.model_validate(destination.model_dump())

    async def update_destination(
        self,
        request: UpdateDestinationRequest,
    ) -> DestinationDTO:
        existing_destination = await self._destinations_service.get_destination_by_id(
            request.id
        )
        if existing_destination is None:
            raise ValueError(f"Destination not found: {request.id}")

        destination_data = existing_destination.model_dump()
        destination_data.update(request.model_dump())
        destination_data["type"] = request.config.type
        destination = Destination.model_validate(destination_data)
        updated_destination = await self._destinations_service.update_destination(
            destination
        )
        return DestinationDTO.model_validate(updated_destination.model_dump())

    async def create_notification_provider(
        self,
        request: CreateNotificationProviderRequest,
    ) -> NotificationProviderDTO:
        try:
            provider = (
                await self._notification_provider_service.create_notification_provider(
                    name=request.name,
                    provider_type=request.provider.type,
                    config=request.provider.config.model_dump(),
                )
            )
        except NotificationProviderAlreadyExistsError as exc:
            raise ResourceAlreadyExistsError(str(exc)) from exc

        return NotificationProviderDTO.model_validate(provider.model_dump())

    async def update_notification_provider(
        self,
        request: UpdateNotificationProviderRequest,
    ) -> NotificationProviderDTO:
        provider = (
            await self._notification_provider_service.update_notification_provider(
                provider_id=request.id,
                provider_type=request.provider.type,
                config=request.provider.config.model_dump(),
            )
        )
        return NotificationProviderDTO.model_validate(provider.model_dump())
