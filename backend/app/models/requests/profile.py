from pydantic import BaseModel, ConfigDict, Field


class ProfileUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    daily_goal_minutes: int = Field(ge=5, le=60)
    preferred_session_seconds: int = Field(default=60, ge=30, le=300)
    onboarding_completed: bool = True
