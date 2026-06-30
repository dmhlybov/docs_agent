import io
from typing import Optional

import pandas as pd
from rapidfuzz import process, fuzz

# Синонимы для заголовка таблицы
COLUMN_SYNONYMS = {
    "тип": "kind",
    "тип позиции": "kind",
    "категория": "kind",
    "вид": "kind",
    "вид позиции": "kind",
    "класс": "kind",
    "тип работ": "kind",
    "деталь/работа": "kind",
    "тип элемента": "kind",
    "азвание": "name",
    "наименование": "name",
    "название детали или работы": "name",
    "наименование детали или работы": "name",
    "наименование детали": "name",
    "наименование работы": "name",
    "описание": "name",
    "позиция": "name",
    "работа/деталь": "name",
    "содержание работ": "name",
    "наименование товара, работы, услуги": "name",
    "кол-во": "count",
    "количество": "count",
    "кол.": "count",
    "шт": "count",
    "штук": "count",
    "объем": "count",
    "объём": "count",
}

# Нормализованные столбцы
CANONICAL_COLUMNS = ["kind", "name", "count"]


# Синонимы для kindов работы
CATEGORY_SYNONYMS = {
    "деталь": "Деталь",
    "детали": "Деталь",
    "запчасть": "Деталь",
    "запчасти": "Деталь",
    "запасная часть": "Деталь",
    "запасные части": "Деталь",
    "зч": "Деталь",
    "элемент": "Деталь",
    "товар": "Деталь",
    "товары": "Деталь",
    "материал": "Деталь",
    "материалы": "Деталь",
    "комплектующее": "Деталь",
    "комплектующая": "Деталь",
    "комплектующие": "Деталь",
    "расходник": "Деталь",
    "расходники": "Деталь",
    "расходный материал": "Деталь",
    "запасные части и материалы": "Деталь",
    "работа": "Работа",
    "работы": "Работа",
    "услуга": "Работа",
    "услуги": "Работа",
    "труд": "Работа",
    "трудозатраты": "Работа",
    "ремонтные работы": "Работа",
    "работа/услуга": "Работа",
    "выполненные работы": "Работа",
    "монтаж": "Работа",
    "монтажные работы": "Работа",
    "слесарные работы": "Работа",
    "диагностика": "Работа",
}

# Нормализованные kindы работ
CANONICAL_CATEGORIES = ["Деталь", "Работа"]


def _normalize_value(
    value,
    synonyms: dict,
    canonical: list[str],
    threshold: int = 80,
) -> Optional[str]:

    key = str(value).strip().lower()

    if key in synonyms:
        return synonyms[key]

    match, score, _ = process.extractOne(key, canonical, scorer=fuzz.WRatio)
    if score >= threshold:
        return match

    return None


def parse(doc: bytes) -> pd.DataFrame:

    for i in range(10):
        try:
            df = pd.read_excel(io.BytesIO(doc), header=i)
        except Exception:
            continue

        unnamed_ratio = sum(str(c).startswith("Unnamed:") for c in df.columns)
        if not unnamed_ratio:
            break
    else:
        raise ValueError("Не удалось определить строку заголовка")

    if df.empty:
        raise ValueError("Не удалось распарсить документ/пустая таблица")

    return df


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map: dict = {}

    for col in df.columns:
        new_name = _normalize_value(col, COLUMN_SYNONYMS, CANONICAL_COLUMNS)
        rename_map[col] = new_name

    return df.rename(columns=rename_map)


def normalize_values(
    df: pd.DataFrame, column: str
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = df.copy()
    normalized = df[column].apply(
        lambda v: _normalize_value(v, CATEGORY_SYNONYMS, CANONICAL_CATEGORIES)
    )

    is_invalid = normalized.isna()

    valid_df = df[~is_invalid].reset_index(drop=True)
    valid_df[column] = normalized[~is_invalid].reset_index(drop=True)

    invalid_df = df[is_invalid].reset_index(drop=True)

    return valid_df, invalid_df


def local_parse(doc: bytes) -> tuple[list, list]:

    df = parse(doc)
    df = normalize_columns(df)
    valid_df, invalid_df = normalize_values(df, "kind")

    return valid_df.to_dict(orient="records"), invalid_df.to_dict(orient="records")
