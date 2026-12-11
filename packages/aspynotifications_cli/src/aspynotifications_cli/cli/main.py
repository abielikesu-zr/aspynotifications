import asyncio
from collections.abc import Callable, Coroutine
from pathlib import Path
from typing import Any, Literal

import click
from aspylogger.services.logging_setup import bootstrap_logging
from aspynotifications_sdk.errors import ConflictError

from aspynotifications_cli.cli.create_email_destination_handler import (
    create_email_destination_handler,
)
from aspynotifications_cli.cli.create_output_hole_destination_handler import (
    create_output_hole_destination_handler,
)
from aspynotifications_cli.cli.create_slack_channel_destination_handler import (
    create_slack_channel_destination_handler,
)
from aspynotifications_cli.cli.create_basecamp_campfire_destination_handler import (
    create_basecamp_campfire_destination_handler,
)
from aspynotifications_cli.cli.create_notification_policy_handler import (
    create_notification_policy_handler,
)
from aspynotifications_cli.cli.create_shole_provider_handler import (
    create_shole_provider_handler,
)
from aspynotifications_cli.cli.create_slack_provider_handler import (
    create_slack_provider_handler,
)
from aspynotifications_cli.cli.create_basecamp_provider_handler import (
    create_basecamp_provider_handler,
)
from aspynotifications_cli.cli.create_vscode_destination_handler import (
    create_vscode_destination_handler,
)
from aspynotifications_cli.cli.create_vscode_provider_handler import (
    create_vscode_provider_handler,
)
from aspynotifications_cli.cli.create_vscode_template_handler import (
    create_vscode_template_handler,
)
from aspynotifications_cli.cli.create_zeptomail_provider_handler import (
    create_zeptomail_provider_handler,
)
from aspynotifications_cli.cli.create_template_handler import create_template_handler
from aspynotifications_cli.cli.send_event_handler import send_event_handler
from aspynotifications_cli.cli.update_template_handler import update_template_handler
from aspynotifications_cli.cli.update_notification_policy_handler import (
    update_notification_policy_handler,
)
from aspynotifications_cli.cli.update_notification_policy_by_name_handler import (
    update_notification_policy_by_name_handler,
)
from aspynotifications_cli.cli.activate_notification_policy_handler import (
    activate_notification_policy_handler,
)
from aspynotifications_cli.cli.deactivate_notification_policy_handler import (
    deactivate_notification_policy_handler,
)
from aspynotifications_cli.cli.update_email_destination_handler import (
    update_email_destination_handler,
)
from aspynotifications_cli.cli.update_output_hole_destination_handler import (
    update_output_hole_destination_handler,
)
from aspynotifications_cli.cli.update_shole_provider_handler import (
    update_shole_provider_handler,
)
from aspynotifications_cli.cli.update_slack_provider_handler import (
    update_slack_provider_handler,
)
from aspynotifications_cli.cli.update_zeptomail_provider_handler import (
    update_zeptomail_provider_handler,
)
from aspynotifications_cli.cli.update_slack_channel_destination_by_name_handler import (
    update_slack_channel_destination_by_name_handler,
)
from aspynotifications_cli.cli.update_slack_channel_destination_handler import (
    update_slack_channel_destination_handler,
)
from aspynotifications_cli.cli.update_vscode_destination_handler import (
    update_vscode_destination_handler,
)
from aspynotifications_cli.cli.update_vscode_provider_handler import (
    update_vscode_provider_handler,
)
from aspynotifications_cli.cli.update_vscode_template_handler import (
    update_vscode_template_handler,
)


@click.group()
def cli() -> None:
    pass


def common_logging_options(func: Callable[..., Any]) -> Callable[..., Any]:
    func = click.option(
        "--output-format",
        type=click.Choice(["print", "json"]),
        default="print",
    )(func)
    func = click.option(
        "--log-format",
        type=click.Choice(["plain", "json"]),
        default="plain",
    )(func)
    func = click.option("-q", "--quiet", count=True)(func)
    func = click.option("-v", "--verbose", count=True)(func)
    return func


@click.command("send-event")
@click.option(
    "--from-file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def send_event(
    file_path: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(
        verbose=verbose,
        log_format=log_format,
        quiet=quiet,
    )

    asyncio.run(
        send_event_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


cli.add_command(send_event)


def _run_create(coro: Coroutine[Any, Any, None], skip_if_exists: bool) -> None:
    try:
        asyncio.run(coro)
    except ConflictError as exc:
        if not skip_if_exists:
            raise
        click.echo(f"Resource already exists; skipping: {exc}", err=True)


@click.command("create-slack-provider")
@click.option(
    "--from-file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_slack_provider(
    file_path: str,
    skip_if_exists: bool,
    config_file: tuple[Path, ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_slack_provider_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("create-basecamp-provider")
@click.option(
    "--from-file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_basecamp_provider(
    file_path: str,
    skip_if_exists: bool,
    config_file: tuple[Path, ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_basecamp_provider_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("create-vscode-provider")
@click.option("--name", required=True)
@click.option("--relay-url", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_vscode_provider(
    name: str,
    relay_url: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_vscode_provider_handler(
            name=name,
            relay_url=relay_url,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-vscode-template")
@click.option("--name", required=True)
@click.option("--title-inline", required=True)
@click.option("--message-inline", required=True)
@click.option(
    "--severity",
    type=click.Choice(["info", "warning", "error"]),
    default="info",
    show_default=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_vscode_template(
    name: str,
    title_inline: str,
    message_inline: str,
    severity: Literal["info", "warning", "error"],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_vscode_template_handler(
            name=name,
            title_inline=title_inline,
            message_inline=message_inline,
            severity=severity,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-zeptomail-provider")
@click.option("--name", required=True)
@click.option("--from-address", required=True)
@click.option("--from-name")
@click.option("--send-mail-token", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_zeptomail_provider(
    name: str,
    from_address: str,
    from_name: str | None,
    send_mail_token: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_zeptomail_provider_handler(
            name=name,
            from_address=from_address,
            from_name=from_name,
            send_mail_token=send_mail_token,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-shole-provider")
@click.option("--name", required=True)
@click.option("--level", default="WARN", show_default=True)
@click.option("--cows/--no-cows", default=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_shole_provider(
    name: str,
    level: str,
    cows: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_shole_provider_handler(
            name=name,
            level=level,
            cows=cows,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-slack-provider")
@click.option("--id", "provider_id", required=True)
@click.option("--webhook-url", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_slack_provider(
    provider_id: str,
    webhook_url: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_slack_provider_handler(
            provider_id=provider_id,
            webhook_url=webhook_url,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-vscode-provider")
@click.option("--id", "provider_id", required=True)
@click.option("--relay-url", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_vscode_provider(
    provider_id: str,
    relay_url: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_vscode_provider_handler(
            provider_id=provider_id,
            relay_url=relay_url,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-vscode-template")
@click.option("--name", required=True)
@click.option("--title-inline", required=True)
@click.option("--message-inline", required=True)
@click.option(
    "--severity",
    type=click.Choice(["info", "warning", "error"]),
    default="info",
    show_default=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_vscode_template(
    name: str,
    title_inline: str,
    message_inline: str,
    severity: Literal["info", "warning", "error"],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_vscode_template_handler(
            name=name,
            title_inline=title_inline,
            message_inline=message_inline,
            severity=severity,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-zeptomail-provider")
@click.option("--id", "provider_id", required=True)
@click.option("--from-address", required=True)
@click.option("--from-name")
@click.option("--send-mail-token", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_zeptomail_provider(
    provider_id: str,
    from_address: str,
    from_name: str | None,
    send_mail_token: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_zeptomail_provider_handler(
            provider_id=provider_id,
            from_address=from_address,
            from_name=from_name,
            send_mail_token=send_mail_token,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-shole-provider")
@click.option("--id", "provider_id", required=True)
@click.option("--level", default="WARN", show_default=True)
@click.option("--cows/--no-cows", default=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_shole_provider(
    provider_id: str,
    level: str,
    cows: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_shole_provider_handler(
            provider_id=provider_id,
            level=level,
            cows=cows,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-template")
@click.option("--from-file", "file_path", type=click.Path(exists=True, dir_okay=False), required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_template(
    file_path: str,
    skip_if_exists: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_template_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("update-template")
@click.option("--name", required=True)
@click.option("--slack-blocks-inline", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_template(
    name: str,
    slack_blocks_inline: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_template_handler(
            name=name,
            slack_blocks_inline=slack_blocks_inline,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-email-destination")
@click.option("--name", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--to", multiple=True)
@click.option("--cc", multiple=True)
@click.option("--bcc", multiple=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_email_destination(
    name: str,
    provider: str,
    template: str,
    to: tuple[str, ...],
    cc: tuple[str, ...],
    bcc: tuple[str, ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_email_destination_handler(
            name=name,
            provider=provider,
            template=template,
            to=to,
            cc=cc,
            bcc=bcc,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-slack-channel-destination")
@click.option("--from-file", "file_path", type=click.Path(exists=True, dir_okay=False), required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_slack_channel_destination(
    file_path: str,
    skip_if_exists: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_slack_channel_destination_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("create-basecamp-campfire-destination")
@click.option("--from-file", "file_path", type=click.Path(exists=True, dir_okay=False), required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_basecamp_campfire_destination(
    file_path: str,
    skip_if_exists: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_basecamp_campfire_destination_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("create-vscode-destination")
@click.option("--name", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--recipient-user-id", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_vscode_destination(
    name: str,
    provider: str,
    template: str,
    recipient_user_id: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_vscode_destination_handler(
            name=name,
            provider=provider,
            template=template,
            recipient_user_id=recipient_user_id,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-output-hole-destination")
@click.option("--name", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def create_output_hole_destination(
    name: str,
    provider: str,
    template: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        create_output_hole_destination_handler(
            name=name,
            provider=provider,
            template=template,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-email-destination")
@click.option("--id", "destination_id", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--to", multiple=True)
@click.option("--cc", multiple=True)
@click.option("--bcc", multiple=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_email_destination(
    destination_id: str,
    provider: str,
    template: str,
    to: tuple[str, ...],
    cc: tuple[str, ...],
    bcc: tuple[str, ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_email_destination_handler(
            destination_id=destination_id,
            provider=provider,
            template=template,
            to=to,
            cc=cc,
            bcc=bcc,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-slack-channel-destination")
@click.option("--id", "destination_id", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--webhook-url", help="Slack incoming webhook URL.")
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_slack_channel_destination(
    destination_id: str,
    provider: str,
    template: str,
    webhook_url: str | None,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_slack_channel_destination_handler(
            destination_id=destination_id,
            provider=provider,
            template=template,
            webhook_url=webhook_url,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-slack-channel-destination-by-name")
@click.option(
    "--from-file",
    "file_path",
    type=click.Path(exists=True, dir_okay=False),
    required=True,
)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_slack_channel_destination_by_name(
    file_path: str,
    config_file: tuple[Path, ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_slack_channel_destination_by_name_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-vscode-destination")
@click.option("--id", "destination_id", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--recipient-user-id", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_vscode_destination(
    destination_id: str,
    provider: str,
    template: str,
    recipient_user_id: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_vscode_destination_handler(
            destination_id=destination_id,
            provider=provider,
            template=template,
            recipient_user_id=recipient_user_id,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-output-hole-destination")
@click.option("--id", "destination_id", required=True)
@click.option("--provider", required=True)
@click.option("--template", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_output_hole_destination(
    destination_id: str,
    provider: str,
    template: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_output_hole_destination_handler(
            destination_id=destination_id,
            provider=provider,
            template=template,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("create-policy")
@click.option("--from-file", "file_path", type=click.Path(exists=True, dir_okay=False), required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@click.option("--skip-if-exists", is_flag=True)
@common_logging_options
def create_policy(
    file_path: str,
    skip_if_exists: bool,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    _run_create(
        create_notification_policy_handler(
            file_path=file_path,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        ),
        skip_if_exists=skip_if_exists,
    )


@click.command("update-policy")
@click.option("--id", "policy_id", required=True)
@click.option("--subject", required=True)
@click.option("--destination", "destinations", multiple=True, required=True)
@click.option("--envelope-policy", type=(str, str, str), multiple=True)
@click.option("--negative-envelope-policy", type=(str, str, str), multiple=True)
@click.option("--destination-policy", type=(str, str, str), multiple=True)
@click.option("--negative-destination-policy", type=(str, str, str), multiple=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_policy(
    policy_id: str,
    subject: str,
    destinations: tuple[str, ...],
    envelope_policy: tuple[tuple[str, str, str], ...],
    negative_envelope_policy: tuple[tuple[str, str, str], ...],
    destination_policy: tuple[tuple[str, str, str], ...],
    negative_destination_policy: tuple[tuple[str, str, str], ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_notification_policy_handler(
            policy_id=policy_id,
            subject=subject,
            destinations=destinations,
            envelope_policy=envelope_policy,
            negative_envelope_policy=negative_envelope_policy,
            destination_policy=destination_policy,
            negative_destination_policy=negative_destination_policy,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("update-policy-by-name")
@click.option("--name", required=True)
@click.option("--subject", required=True)
@click.option("--destination", "destinations", multiple=True, required=True)
@click.option("--envelope-policy", type=(str, str, str), multiple=True)
@click.option("--negative-envelope-policy", type=(str, str, str), multiple=True)
@click.option("--destination-policy", type=(str, str, str), multiple=True)
@click.option("--negative-destination-policy", type=(str, str, str), multiple=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def update_policy_by_name(
    name: str,
    subject: str,
    destinations: tuple[str, ...],
    envelope_policy: tuple[tuple[str, str, str], ...],
    negative_envelope_policy: tuple[tuple[str, str, str], ...],
    destination_policy: tuple[tuple[str, str, str], ...],
    negative_destination_policy: tuple[tuple[str, str, str], ...],
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        update_notification_policy_by_name_handler(
            name=name,
            subject=subject,
            destinations=destinations,
            envelope_policy=envelope_policy,
            negative_envelope_policy=negative_envelope_policy,
            destination_policy=destination_policy,
            negative_destination_policy=negative_destination_policy,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("activate-policy")
@click.option("--id", "policy_id", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def activate_policy(
    policy_id: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        activate_notification_policy_handler(
            policy_id=policy_id,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


@click.command("deactivate-policy")
@click.option("--id", "policy_id", required=True)
@click.option("--config-file", "-c", type=click.Path(path_type=Path), multiple=True)
@common_logging_options
def deactivate_policy(
    policy_id: str,
    output_format: str,
    verbose: int,
    quiet: int,
    log_format: str,
    config_file: tuple[Path, ...],
) -> None:
    bootstrap_logging(verbose=verbose, log_format=log_format, quiet=quiet)
    asyncio.run(
        deactivate_notification_policy_handler(
            policy_id=policy_id,
            output_format=output_format,
            config_files=[str(path) for path in config_file] if config_file else None,
        )
    )


cli.add_command(create_slack_provider)
cli.add_command(create_basecamp_provider)
cli.add_command(create_vscode_provider)
cli.add_command(create_vscode_template)
cli.add_command(create_zeptomail_provider)
cli.add_command(create_shole_provider)
cli.add_command(update_slack_provider)
cli.add_command(update_vscode_provider)
cli.add_command(update_vscode_template)
cli.add_command(update_zeptomail_provider)
cli.add_command(update_shole_provider)
cli.add_command(create_template)
cli.add_command(update_template)
cli.add_command(create_email_destination)
cli.add_command(create_slack_channel_destination)
cli.add_command(create_basecamp_campfire_destination)
cli.add_command(create_vscode_destination)
cli.add_command(create_output_hole_destination)
cli.add_command(update_email_destination)
cli.add_command(update_slack_channel_destination)
cli.add_command(update_slack_channel_destination_by_name)
cli.add_command(update_vscode_destination)
cli.add_command(update_output_hole_destination)
cli.add_command(create_policy)
cli.add_command(update_policy)
cli.add_command(update_policy_by_name)
cli.add_command(activate_policy)
cli.add_command(deactivate_policy)


if __name__ == "__main__":
    cli()
