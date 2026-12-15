from dataclasses import dataclass


@dataclass
class Tag:
    # ref_id: int | None
    name: str

@dataclass
class Ref:
    id: int | None
    title: str
    tags: list[Tag] | None
    description: str | None
    type: str | None
    author: str | None
    publisher: str | None
    url: str | None
    published_date: str | None
    saved_date: str | None
