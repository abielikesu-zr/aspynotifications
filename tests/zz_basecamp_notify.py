"""Send a Basecamp test event through the notifications facade."""

import asyncio
from pathlib import Path
from uuid import uuid4

from aspyconfig import get_config
from aspyconfig.utils.os_utils import get_os_username
from aspyevents_dtos.cloud_event_dto import CloudEventDTO, EventDataDTO
from aspylogger.services.logging_setup import bootstrap_logging
from aspynotifications import (
    get_destinations_service,
    get_notification_facade,
    get_notification_policy_service,
)
from aspynotifications_dtos.exceptions import ResourceAlreadyExistsError
from aspynotifications_dtos.notifications_dtos import (
    CreateNotificationPolicyRequest,
    CreateTemplateRequest,
)
from aspynotifications_dtos.notify_event_request import CreateNotifyRequest

MONOCONFIG = Path(__file__).resolve().parents[1] / "monoconfig"
PACKAGE_NAME = "aspynotifications"
DESTINATION = "basecamp-test-destination"
PROVIDER = "basecamp-test-provider"
TEMPLATE = "basecamp-test-template"
EVENT_TYPE = "poc.basecamp.notification"
POLICY = "basecamp-poc-notification-policy"


async def main() -> None:
    bootstrap_logging(verbose=0)
    config = get_config()
    username = get_os_username()
    config.register_common_config(
        cli_config=None,
        app_defaults=None,
        user_config_paths=[str(MONOCONFIG / "default" / PACKAGE_NAME)],
        local_config_paths=[str(MONOCONFIG / username / PACKAGE_NAME)] if username else [],
    )
    config.load()

    facade = get_notification_facade()
    destination = await get_destinations_service().get_destination_by_name(DESTINATION)
    if destination is None:
        raise SystemExit(f"Create the test destination first: {DESTINATION}")
    if (destination.type, destination.provider, destination.template) != (
        "basecamp_campfire",
        PROVIDER,
        TEMPLATE,
    ):
        raise SystemExit(f"Unexpected configuration for test destination: {DESTINATION}")

    template_request = CreateTemplateRequest.model_validate(
        {
            "name": TEMPLATE,
            "basecamp": {"content": {"inline": "{{ event.message }}"}},
        }
    )
    try:
        await facade.create_template(template_request)
    except ResourceAlreadyExistsError:
        pass

    policy_request = CreateNotificationPolicyRequest(
        name=POLICY,
        subject=EVENT_TYPE,
        destinations=[DESTINATION],
    )
    try:
        await facade.create_notification_policy(policy_request)
    except ResourceAlreadyExistsError:
        pass

    request = CreateNotifyRequest(
        event=CloudEventDTO(
            id=str(uuid4()),
            source="urn:aspynotifications:basecamp-poc",
            type=EVENT_TYPE,
            subject=f"test/{DESTINATION}",
            data=EventDataDTO(event={"message": "Hello from AspyNotifications."}),
        )
    )
    policies = await get_notification_policy_service().find_matching_policies(
        request.event.model_dump(exclude_none=True)
    )
    if {name for policy in policies for name in policy.destinations} != {DESTINATION}:
        raise SystemExit(f"The test event must route only to {DESTINATION}.")

    result = await facade.notify(request)
    print(f"Notification result: {result}")


if __name__ == "__main__":
    asyncio.run(main())
