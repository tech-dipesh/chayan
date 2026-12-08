from pydantic import BaseModel, Field


class Search(BaseModel):
    query: str = Field(min_length=3, description="words to look for in the report, for example operating profit 2025")


class Table(BaseModel):
    page: int = Field(ge=1, description="pdf page number taken from a search result")


class Calc(BaseModel):
    expr: str = Field(min_length=1, description="arithmetic with numbers and + - * / ( ), for example (5 - 3) / 3 * 100")
