from pydantic import BaseModel, Field


class AIFloodAnalysis(BaseModel):
    overall_situation: str = Field(min_length=20)

    key_findings: list[str] = Field(min_length=1)

    priority_zones: list[str] = Field(default_factory=list)

    data_limitations: list[str] = Field(min_length=1)