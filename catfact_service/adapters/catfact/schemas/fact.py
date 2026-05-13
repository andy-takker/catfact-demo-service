import msgspec


class CatFactStruct(msgspec.Struct, frozen=True):
    fact: str
    length: int
