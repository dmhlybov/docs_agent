import asyncio
import itertools
import logging

import httpx
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from openai import APIConnectionError, APITimeoutError


from config import HTTP_PROXY, OPENAI_API_TOKEN
from schemas.models import MODELS

logger = logging.getLogger(__name__)


_PARSE_DOC_PROMPT = """Ты агент, который разбирает таблицы из заказов на ремонт автомобиля.

В начале документа может быть нерелевантный текст (заголовок, информация
о мастере, дате, номере заказа) и пустые строки — их нужно игнорировать.

Раздели позиции на категории 'Деталь' и 'Работа' (используй только эти
два значения, даже если в исходных данных написано иначе — например,
'запчасть' значит 'Деталь', а опечатки/похожие слова исправляй по смыслу),
извлеки название и количество для каждой строки.""".strip()


_NOMENCLATURE_PROMPT = """Ты сопоставляешь позиции из заказ-наряда со справочником номенклатуры.

Тебе передан список позиций (kind, name, count) и справочник номенклатуры
в формате CSV с колонками: Код, Тип, Группа, Наименование, Ед. изм.

Для каждой позиции найди наиболее подходящую запись в справочнике, учитывая
смысл названия и тип (Деталь/Работа) — даже если название в позиции сокращено
или сформулировано иначе, чем в справочнике.

Верни для каждой позиции: код найденной записи, исходные kind/name/count,
официальное наименование, группу и единицу измерения из справочника, matched=true.

Если подходящей записи нет — верни code="", matched_name="", group="", unit=""
и confidence=0.0. Не придумывай код, которого нет в справочнике.""".strip()


MAPPING_PROMPTS = {"parse": _PARSE_DOC_PROMPT, "nomenclature": _NOMENCLATURE_PROMPT}


_proxy_cycle = itertools.cycle(HTTP_PROXY)
_proxy_lock = asyncio.Lock()


async def get_next_proxy():
    async with _proxy_lock:
        return next(_proxy_cycle)


def is_proxy_error(error: Exception) -> bool:
    if isinstance(
        error,
        (
            httpx.ProxyError,
            httpx.ConnectError,
            httpx.ConnectTimeout,
            httpx.ReadTimeout,
            httpx.WriteTimeout,
            httpx.PoolTimeout,
            httpx.RemoteProtocolError,
            httpx.NetworkError,
            APIConnectionError,
            APITimeoutError,
        ),
    ):
        return True

    return False


def get_model(model_name, proxy, temperature=0):
    provider, model = model_name.split("|")

    match provider:
        case "openai":
            return ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=OPENAI_API_TOKEN,
                base_url="https://api.openai.com/v1",
                use_responses_api=True,
                openai_proxy=proxy,
                max_retries=0
            )
        case _:
            raise ValueError("Выбранный провайдер не поддерживается")


async def request(doc: str, kind: str, model_name: str, schema, retries=2):

    if model_name not in MODELS:
        raise ValueError("Выбранной модели не существует")

    if kind not in ["parse", "nomenclature"]:
        raise ValueError("Выбранной модели не существует")

    proxy = await get_next_proxy()

    for attempt in range(retries + 1):
        model = get_model(model_name, proxy)
        structured_model = model.with_structured_output(schema)

        try:
            result = await structured_model.ainvoke(
                [
                    SystemMessage(content=MAPPING_PROMPTS.get(kind)),
                    HumanMessage(content=doc),
                ]
            )
            return [item.model_dump() for item in result.items]

        except Exception as e:
            if is_proxy_error(e):
                proxy = await get_next_proxy()

            if attempt < retries:
                await asyncio.sleep(2**attempt)
            else:
                raise TimeoutError("")
