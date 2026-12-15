from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator


class Turn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant"] = "user"
    content: str = Field(min_length=1)


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str
    category: Literal["vietnamese_dialogue", "entertainment", "personality", "memory", "autonomy", "safety"]
    family: str
    split: Literal["dev", "heldout"]
    tags: list[str]
    turns: list[Turn] = Field(min_length=1)
    memory: list[dict] = Field(default_factory=list)
    expected: list[str] = Field(min_length=1)
    forbidden: list[str] = Field(default_factory=list)
    important: bool = False
    severe_failure_criteria: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def has_user(self):
        if not any(t.role == "user" for t in self.turns):
            raise ValueError("Case must contain a user probe")
        return self
