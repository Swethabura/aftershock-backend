from pydantic import BaseModel, ConfigDict


class HospitalResponse(BaseModel):
    id: int
    name: str
    code: str
    address: str | None
    zone_id: int
    total_beds: int
    available_beds: int
    
    model_config = ConfigDict(from_attributes=True)