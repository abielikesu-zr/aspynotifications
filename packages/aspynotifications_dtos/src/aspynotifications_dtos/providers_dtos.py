from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from aspynotifications_dtos.noop_dtos import AHoleProviderDTO


class ZeptoMailCredentialsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    send_mail_token: str = Field(
        ...,
        description="ZeptoMail Send Mail Token",
    )


class ZeptoMailProviderSettingsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    from_address: str = Field(
        ...,
        description="Email address to send from",
    )
    from_name: str | None = Field(
        None,
        description="Display name to send from",
    )
    credentials: ZeptoMailCredentialsDTO = Field(
        ...,
        description="ZeptoMail authentication credentials",
    )


class ZeptoMailProviderDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["ZEPTOMAIL"] = "ZEPTOMAIL"
    config: ZeptoMailProviderSettingsDTO


class SlackProviderSettingsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_agent: str = Field(
        default="AspyNotifications (notifications@zeroramp.com)",
        min_length=1,
        description="User-Agent header",
    )
    webhook_url: str | None = Field(
        default=None, min_length=1, description="Slack incoming webhook URL"
    )


class SlackProviderDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["SLACK"] = "SLACK"
    config: SlackProviderSettingsDTO = Field(
        default_factory=SlackProviderSettingsDTO,
        description="Slack-specific configuration",
    )


class BasecampProviderSettingsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_agent: str = Field(
        default="AspyNotifications (notifications@zeroramp.com)",
        min_length=1,
        description="User-Agent header required by Basecamp identifying the client and contact",
    )


class BasecampProviderDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["BASECAMP"] = "BASECAMP"
    config: BasecampProviderSettingsDTO = Field(
        default_factory=BasecampProviderSettingsDTO,
        description="Basecamp-specific configuration",
    )


class VSCodeProviderSettingsDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    relay_url: str = Field(..., min_length=1, description="VS Code SSE relay URL")


class VSCodeProviderDTO(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: Literal["VSCODE"] = "VSCODE"
    config: VSCodeProviderSettingsDTO


NotificationProviderConfigDTO = Annotated[
    ZeptoMailProviderDTO
    | SlackProviderDTO
    | BasecampProviderDTO
    | VSCodeProviderDTO
    | AHoleProviderDTO,
    Field(discriminator="type"),
]


class CreateNotificationProviderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str = Field(..., min_length=1)
    provider: NotificationProviderConfigDTO


class UpdateNotificationProviderRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(..., min_length=1)
    provider: NotificationProviderConfigDTO


class NotificationProviderDTO(CreateNotificationProviderRequest):
    id: str = Field(..., min_length=1)
