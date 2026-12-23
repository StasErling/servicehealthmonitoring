from typing import Literal
from pydantic import BaseModel, Field, SecretStr


class Result(BaseModel):
    check_id: str
    status: Literal["OK", "FAIL", "ERROR"]
    message: str = Field(max_length=4096)
    executed_at: float = Field(gt=0, le=4102444800)


class Report(BaseModel):
    machine_id: str
    token: SecretStr
    timestamp: float = Field(gt=0, le=4102444800)
    results: list[Result] = Field(min_length=1, max_length=500)


class Interval(BaseModel):
    check_interval_sec: Literal[15, 20, 30, 60]