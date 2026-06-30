from typing import List

from pydantic import BaseModel

from schemas.nomenclature import NomenclutureItem


class PipelineSchema(BaseModel):
    created: List[NomenclutureItem]
    needs_review: List[NomenclutureItem]
