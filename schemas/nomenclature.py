from typing import List

from pydantic import BaseModel

from schemas.parse import ParsedItem


class NomenclutureItem(ParsedItem):
    matched_name: str
    group: str
    code: str
    unit: str
    confidence: float


class NomenclutureSchema(BaseModel):
    items: List[NomenclutureItem]
