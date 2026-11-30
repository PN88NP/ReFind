from typing import Literal

from pydantic import BaseModel, ConfigDict


class PreferencesUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    theme: Literal["light", "dim", "dark", "system"] | None = None

    email_notifications: bool | None = None

    match_notifications: bool | None = None

    claim_notifications: bool | None = None

    message_notifications: bool | None = None
