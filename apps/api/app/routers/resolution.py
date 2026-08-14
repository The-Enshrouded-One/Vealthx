"""
FastAPI Router for Entity Resolution & Multi-Factor Person Matching Engine
"""

from typing import List, Dict, Any
from fastapi import APIRouter, status
from pydantic import BaseModel, Field
from apps.api.app.resolution import (
    EntityResolutionEngine,
    PhoneticEngine,
    TargetPersonInput,
    RecordCandidateInput,
    ResolutionResult,
)

router = APIRouter(prefix="/api/v1/resolution", tags=["Entity Resolution & Person Matcher"])


class MatchRequest(BaseModel):
    target_person: TargetPersonInput
    candidates: List[RecordCandidateInput]


class TransliterateRequest(BaseModel):
    name_kannada: str = Field(..., description="Kannada Unicode name string e.g. 'ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ'")


@router.post("/match", response_model=ResolutionResult)
async def match_person_to_records(req: MatchRequest):
    """
    Executes multi-factor entity resolution comparing a target person against government candidate records.
    Evaluates name similarity, parent name, location context, and survey plot context.
    Returns composite score, evidence breakdown (positive/negative/missing), confidence category,
    and transparent explanation.
    CONSERVATIVE DISAMBIGUATION: Shows all candidates and flags AMBIGUOUS when top scores are close.
    """
    return EntityResolutionEngine.match_person_against_records(
        target=req.target_person,
        candidates=req.candidates
    )


@router.post("/phonetic-transliterate")
async def transliterate_and_normalize(req: TransliterateRequest):
    """
    Transliterate Kannada Unicode text into English Romanization and generate phonetic code.
    """
    english_name = PhoneticEngine.transliterate_kannada_to_english(req.name_kannada)
    clean_name, honorifics = PhoneticEngine.normalize_name(req.name_kannada)
    phonetic_code = PhoneticEngine.compute_phonetic_code(clean_name)

    return {
        "kannada_original": req.name_kannada,
        "english_transliteration": english_name,
        "normalized_name": clean_name,
        "extracted_honorifics": honorifics,
        "phonetic_code": phonetic_code
    }
