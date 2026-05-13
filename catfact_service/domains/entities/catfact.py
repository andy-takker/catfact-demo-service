from dataclasses import dataclass


@dataclass(frozen=True, slots=True, kw_only=True)
class CatFact:
    fact: str
    length: int
