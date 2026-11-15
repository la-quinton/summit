from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.techniques import techniques_registry
from app.techniques.mental_strategies import MENTAL_STRATEGY_REGISTRY


class SessionCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    duration: int = Field(ge=10, le=300)
    techniques: list[str] = Field(min_length=1, max_length=25)

    @field_validator("techniques")
    @classmethod
    def techniques_must_exist(cls, values: list[str]) -> list[str]:
        valid = set(techniques_registry) | set(MENTAL_STRATEGY_REGISTRY)
        unknown = [value for value in values if value not in valid]
        if unknown:
            raise ValueError(f"Unknown technique(s): {', '.join(unknown)}")
        if len(values) != len(set(values)):
            raise ValueError("Techniques must not contain duplicates")
        return values
