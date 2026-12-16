from dataclasses import dataclass


@dataclass
class Tag:
    # ref_id: int
    name: str

@dataclass
class Ref:
    id: int
    title: str
    tags: list[Tag] | None
    description: str | None
    type: str | None
    author: str | None
    publisher: str | None
    url: str | None
    published_date: str | None
    saved_date: str | None
