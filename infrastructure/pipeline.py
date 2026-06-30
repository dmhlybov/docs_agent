from core.services.request import create_item_crm
from infrastructure.nomenclature import infra_nomenclature_doc


CONFIDENCE_THRESHOLD = 0.9


async def infra_pipeline(doc: bytes, model: str):
    data = await infra_nomenclature_doc(doc, model)

    if not isinstance(data, list):
        raise ValueError("LLM вернул неверный формат данных")

    confidence = [
        item for item in data if item.get("confidence", 0) >= CONFIDENCE_THRESHOLD
    ]
    uncertainty = [
        item for item in data if item.get("confidence", 0) < CONFIDENCE_THRESHOLD
    ]

    if confidence:
        await create_item_crm(confidence)

    return {
        "created": confidence,
        "needs_review": uncertainty,
    }
