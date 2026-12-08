from pydantic import BaseModel, Field


class SymptomRequest(BaseModel):
    symptoms: list[str] = Field(default_factory=list)


class ConditionPrediction(BaseModel):
    condition: str
    confidence: float


class PredictResponse(BaseModel):
    conditions: list[ConditionPrediction]
    message: str | None = None
