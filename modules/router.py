from typing import List

from fastapi import APIRouter, File, Query, UploadFile, status, HTTPException
from pydantic import HttpUrl

from core.services.google import download_file
from infrastructure.nomenclature import infra_nomenclature_doc
from infrastructure.normalize import infra_normalize_doc
from infrastructure.pipeline import infra_pipeline
from schemas.models import LiteralModels
from schemas.nomenclature import NomenclutureItem
from schemas.parse import ParsedItem
from schemas.pipeline import PipelineSchema


router = APIRouter()


@router.get("/health")
async def health():
    return {"status": "ok"}


@router.post("/normalize_doc/url", response_model=List[ParsedItem])
async def normalize_doc(
    url: HttpUrl = Query(), model: LiteralModels = "openai|gpt-5.4-mini"
):

    doc = await download_file(str(url))

    return await infra_normalize_doc(doc, model)


@router.post("/normalize_doc/doc", response_model=List[ParsedItem])
async def normalize_url(
    file: UploadFile = File(...), model: LiteralModels = "openai|gpt-5.4-mini"
):

    if not file.filename.endswith(".xlsx"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ожидается файл с расширением .xlsx",
        )

    doc = await file.read()
    return await infra_normalize_doc(doc, model)


@router.post("/get_nomenclature/url", response_model=List[NomenclutureItem])
async def get_nomenclature_url(
    url: HttpUrl = Query(), model: LiteralModels = "openai|gpt-5.4-mini"
):

    doc = await download_file(str(url))

    return await infra_nomenclature_doc(doc, model)


@router.post("/get_nomenclature/doc", response_model=List[NomenclutureItem])
async def get_nomenclature_doc(
    file: UploadFile = File(...), model: LiteralModels = "openai|gpt-5.4-mini"
):

    if not file.filename.endswith(".xlsx"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ожидается файл с расширением .xlsx",
        )

    doc = await file.read()
    return await infra_nomenclature_doc(doc, model)


@router.post("/pipeline/url", response_model=PipelineSchema)
async def pipeline_url(
    url: HttpUrl = Query(), model: LiteralModels = "openai|gpt-5.4-mini"
):
    doc = await download_file(str(url))
    return await infra_pipeline(doc, model)


@router.post("/pipeline/doc", response_model=PipelineSchema)
async def pipeline_doc(
    file: UploadFile = File(...), model: LiteralModels = "openai|gpt-5.4-mini"
):

    if not file.filename.endswith(".xlsx"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ожидается файл с расширением .xlsx",
        )

    doc = await file.read()
    return await infra_pipeline(doc, model)
