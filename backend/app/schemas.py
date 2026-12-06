from datetime import date as calendar_date
from pydantic import BaseModel, Field, field_validator


class EntryCreate(BaseModel):
    date: str
    hours_worked: float = Field(
        gt=0,
        le=24,
        allow_inf_nan=False
    )
    hourly_rate: float = Field(
        gt=0,
        le=10000,
        allow_inf_nan=False
    )

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        try:
            parsed_date = calendar_date.fromisoformat(value)

            if parsed_date.isoformat() != value:
                raise ValueError

        except ValueError:
            raise ValueError(
                "Date must be a valid date in YYYY-MM-DD format"
            )

        return value


class EntryUpdate(BaseModel):
    hours_worked: float = Field(
        gt=0,
        le=24,
        allow_inf_nan=False
    )
    hourly_rate: float = Field(
        gt=0,
        le=10000,
        allow_inf_nan=False
    )


class AgentRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000
    )

    @field_validator("message", mode="before")
    @classmethod
    def validate_message(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value
