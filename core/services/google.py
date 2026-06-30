import io
import re

import httpx
import pandas as pd


def extract_sheet_id_and_gid(url: str) -> tuple[str, str | None]:
    sheet_id_match = re.search(r"/spreadsheets/d/([a-zA-Z0-9-_]+)", url)
    if not sheet_id_match:
        raise ValueError("Не удалось извлечь sheet_id из ссылки")
    sheet_id = sheet_id_match.group(1)

    gid_match = re.search(r"[#&]gid=(\d+)", url)
    gid = gid_match.group(1) if gid_match else None

    return sheet_id, gid


async def download_file(url: str):
    sheet_id, gid = extract_sheet_id_and_gid(url)

    export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
    if gid:
        export_url += f"&gid={gid}"

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(export_url, follow_redirects=True)

    content_type = response.headers.get("content-type", "")
    if "text/csv" not in content_type:
        raise ValueError(
            "Таблица недоступна по ссылке. Проверьте доступ: "
            "Все, у кого есть ссылка → Читатель."
        )

    response.raise_for_status()

    df = pd.read_csv(io.StringIO(response.text), header=None)

    doc_buffer = io.BytesIO()
    df.to_excel(doc_buffer, index=False, header=False, engine="openpyxl")
    doc_buffer.seek(0)
    return doc_buffer.read()
