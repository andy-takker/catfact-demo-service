from pydantic import BaseModel


class DailyFactResponse(BaseModel):
    fact: str
    length: int
    stale: bool
