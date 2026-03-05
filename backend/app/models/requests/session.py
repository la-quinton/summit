from pydantic import BaseModel, field_validator

from app.techniques import techniques_registry


class SessionCreateRequest(BaseModel):
    duration: int
    techniques: list[str]

    @field_validator("techniques")
    @classmethod
    def techniques_must_exist(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("At least one technique must be selected")
        for technique in v:
            if technique not in techniques_registry:
                valid = ", ".join(techniques_registry.keys())
                raise ValueError(f"Unknown technique '{technique}'. Valid options: {valid}")
        return v
