from pydantic import BaseModel, ConfigDict


class ShelterResponse(BaseModel):
    id: int
    name: str
    code: str
    address: str | None
    zone_id: int
    total_capacity: int
    occupied_capacity: int
    is_operational: bool

    model_config = ConfigDict(from_attributes=True)
