import json

import pandas as pd

from core.services.llm import request
from infrastructure.normalize import infra_normalize_doc
from schemas.nomenclature import NomenclutureSchema


NOMENCLATURE_DF = pd.read_excel("core/docs/nomenclature.xlsx")
NOMENCLATURE_CSV = NOMENCLATURE_DF.to_csv(index=False)


async def infra_nomenclature_doc(
    doc: bytes,
    model: str,
):

    nomenclature_result = []

    parse_result = await infra_normalize_doc(doc, model)

    if parse_result:
        user_prompt = (
            f"Позиции для сопоставления (JSON):\n{json.dumps(parse_result, ensure_ascii=False)}\n\n"
            f"Справочник номенклатуры (CSV):\n{NOMENCLATURE_CSV}"
        )

        nomenclature_result = await request(
            user_prompt, "nomenclature", model, schema=NomenclutureSchema
        )

    return nomenclature_result
