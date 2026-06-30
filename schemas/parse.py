from typing import List, Literal

from pydantic import BaseModel


class ParsedItem(BaseModel):
    kind: Literal["Деталь", "Работа"]
    name: str
    count: int


class ParseDocsSchema(BaseModel):
    items: List[ParsedItem]
