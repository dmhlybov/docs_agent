from core.services.request import create_item_crm


async def create_crm(data: dict):
    await create_item_crm(data)
