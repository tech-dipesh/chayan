from pydantic import BaseModel, Field


class Chunk(BaseModel):
    page: int
    text: str = Field(min_length=1)
    kind: str | None = None
