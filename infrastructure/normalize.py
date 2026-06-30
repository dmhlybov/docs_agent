import io
import json

import pandas as pd

from core.services.llm import request
from core.services.parse_docs import local_parse
from schemas.parse import ParseDocsSchema


async def infra_normalize_doc(
    doc: bytes,
    model: str,
):

    valid_json, invalid_json = None, None
    parse_result = []

    try:
        valid_json, invalid_json = local_parse(doc)
    except Exception:
        raw_df = pd.read_excel(io.BytesIO(doc), header=None, engine="openpyxl")
        csv_df = raw_df.to_csv(index=False, header=False)

        valid_json = await request(csv_df, "parse", model, schema=ParseDocsSchema)

    if not valid_json:
        raise ValueError("Невозможно распарсить документ")

    if invalid_json:
        user_prompt = json.dumps(invalid_json, ensure_ascii=False)
        tmp_json = await request(user_prompt, "parse", model, schema=ParseDocsSchema)
        parse_result = valid_json + tmp_json
    else:
        parse_result = valid_json

    return parse_result
