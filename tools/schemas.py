"""Shape of one row of the input CSV."""
import re
from datetime import date

from pydantic import BaseModel, ConfigDict, field_validator

from tools.pii import find_pii

COLUMNS = ("clip_id", "reference_text", "hypothesis_text", "period_week", "human_validated")


class Clip(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, frozen=True)

    clip_id: str
    reference_text: str
    hypothesis_text: str  # may be empty: the ASR model wrote nothing
    period_week: str
    human_validated: bool | None  # None = not reviewed yet

    @field_validator("clip_id", "reference_text")
    @classmethod
    def not_empty(cls, value: str) -> str:
        if not value:
            raise ValueError("valeur vide")
        return value

    @field_validator("clip_id", "reference_text", "hypothesis_text")
    @classmethod
    def no_personal_data(cls, value: str) -> str:
        found = find_pii(value)
        if found:
            raise ValueError(f"donnee personnelle possible ({found})")
        return value

    @field_validator("period_week")
    @classmethod
    def iso_week(cls, value: str) -> str:
        match = re.fullmatch(r"([0-9]{4})-W([0-9]{2})", value)
        if not match:
            raise ValueError("format attendu : 2026-W52")
        try:
            date.fromisocalendar(int(match[1]), int(match[2]), 1)
        except ValueError:
            raise ValueError("cette semaine n'existe pas") from None
        return value

    @field_validator("human_validated", mode="before")
    @classmethod
    def true_false_or_empty(cls, value: object) -> bool | None:
        allowed = {"true": True, "false": False, "": None}
        key = str(value).strip().lower()
        if key not in allowed:
            raise ValueError("valeurs acceptees : true, false ou vide")
        return allowed[key]
