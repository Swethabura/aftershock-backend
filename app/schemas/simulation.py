from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict, model_validator


class SimulationRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: str
    timestep_interval_minutes: int
    started_at: datetime
    completed_at: datetime | None


class SimulationZoneStateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    zone_id: int
    current_water_depth_mm: float
    last_timestep_index: int
    updated_at: datetime


class SimulationDetailResponse(SimulationRunResponse):
    model_config = ConfigDict(from_attributes=True)

    total_timesteps: int
    zone_states: list[SimulationZoneStateResponse]


class RainfallTimestepRequest(BaseModel):
    rainfall_by_zone: dict[str, float]

    @model_validator(mode="after")
    def validate_rainfall(self):
        if any(value < 0 for value in self.rainfall_by_zone.values()):
            raise ValueError("Rainfall cannot be negative")

        return self


class SimulationCreateRequest(BaseModel):
    timestep_interval_minutes: int = Field(default=15, gt=0)