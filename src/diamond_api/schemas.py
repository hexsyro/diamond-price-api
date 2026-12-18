"""Pydantic request and response models with field validation."""
from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Literal, Self


class DiamondFeatures(BaseModel):
    model_config= ConfigDict(extra='forbid')
    carat: float=Field(gt=0, le=6)
    cut: Literal["Fair", "Good", "VeryGood", "Premium", "Ideal"]
    color: Literal["D","E","F","G","H","I","J"]
    clarity: Literal["I1","SI2","SI1","VS2","VS1","VVS2","VVS1","IF"]
    depth: float=Field(gt=40, le=85)
    table: float=Field(gt=40, le=100)
    x: float=Field(gt=0)
    y: float=Field(gt=0)
    z: float=Field(gt=0)
    
    @model_validator(mode='after')
    def check_consistency(self) -> Self:
        # depth% should roughly equal (z / y) * 100  (y = width, z = depth)
        computed_depth = (self.z / self.y) * 100
        if abs(computed_depth - self.depth) > 5:   # 5 percentage-point tolerance
            raise ValueError(
                f"depth={self.depth}% inconsistent with z/y "
                f"({computed_depth:.1f}%); expected within 5%"
            )

        return self

class PredictionRequest(BaseModel):
    records: list[DiamondFeatures] = Field(min_length=1, max_length=100)

class PredictionResponse(BaseModel):
    request_id: str
    model_version: str
    predictions: list[float]
