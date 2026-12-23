from pydantic import BaseModel, ConfigDict


class RoadResponse(BaseModel):
    id: int
    name: str
    code: str
    start_zone_id: int
    end_zone_id: int
    road_type: str
    is_operational: bool

    model_config = ConfigDict(from_attributes=True)
