"""
Entity Resolution Engine
Multi-factor person/owner matching engine for Karnataka land records.
Evaluates name similarity, parent name, location context, survey plot context, and evidence breakdown.
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from apps.api.app.resolution.phonetics import PhoneticEngine


class TargetPersonInput(BaseModel):
    ancestor_name: str = Field(..., description="Target ancestor name (English or Kannada)")
    father_or_husband_name: Optional[str] = Field(default=None, description="Father or Husband name")
    district_name: Optional[str] = Field(default=None, description="Target District name/code")
    taluk_name: Optional[str] = Field(default=None, description="Target Taluk name/code")
    village_name: Optional[str] = Field(default=None, description="Target Village name/code")
    survey_number: Optional[str] = Field(default=None, description="Target Survey Number")


class RecordCandidateInput(BaseModel):
    record_id: str = Field(..., description="Government record ID")
    record_type: str = Field(..., description="BHOOMI_RTC_OWNER, KAVERI_DEED_PARTY, NADAKACHERI_MEMBER, MUTATION_RECORD")
    owner_name_en: str = Field(..., description="Owner name in English")
    owner_name_kn: Optional[str] = Field(default=None, description="Owner name in Kannada")
    father_or_husband_name: Optional[str] = Field(default=None, description="Father/Husband name from record")
    district_name: Optional[str] = Field(default=None)
    taluk_name: Optional[str] = Field(default=None)
    village_name: Optional[str] = Field(default=None)
    survey_number: Optional[str] = Field(default=None)
    reference_doc: str = Field(default="Government Record")


class MatchCandidate(BaseModel):
    record_id: str
    record_type: str
    owner_name: str
    reference_doc: str
    overall_score: float = Field(..., description="Composite weighted match score (0.0 to 100.0)")
    confidence: str = Field(..., description="HIGH, MEDIUM, LOW, AMBIGUOUS")
    name_score: float = Field(...)
    parent_score: float = Field(...)
    location_score: float = Field(...)
    survey_score: float = Field(...)
    positive_evidence: List[str] = Field(default_factory=list)
    negative_evidence: List[str] = Field(default_factory=list)
    missing_evidence: List[str] = Field(default_factory=list)
    explanation: str = Field(...)


class ResolutionResult(BaseModel):
    target_person: TargetPersonInput
    total_candidates_evaluated: int
    matched_candidates: List[MatchCandidate]
    ambiguity_flag: bool = Field(default=False, description="True if multiple high/medium candidates exist requiring manual user selection")
    summary: str = Field(...)


class EntityResolutionEngine:

    @staticmethod
    def match_person_against_records(
        target: TargetPersonInput,
        candidates: List[RecordCandidateInput]
    ) -> ResolutionResult:
        """
        Executes multi-factor entity resolution comparing target input against government candidates.
        CONSERVATIVE DISAMBIGUATION: Returns ALL candidates above threshold. Flags ambiguity when scores are close.
        """
        if not candidates:
            return ResolutionResult(
                target_person=target,
                total_candidates_evaluated=0,
                matched_candidates=[],
                ambiguity_flag=False,
                summary="No candidate records evaluated."
            )

        evaluated_matches: List[MatchCandidate] = []

        for cand in candidates:
            match_item = EntityResolutionEngine._evaluate_single_candidate(target, cand)
            if match_item.overall_score >= 35.0:  # Minimum threshold for inclusion
                evaluated_matches.append(match_item)

        # Sort matches by score descending
        evaluated_matches.sort(key=lambda m: m.overall_score, reverse=True)

        # Check for Ambiguity (Multiple candidates within 10 points of top candidate)
        ambiguity = False
        if len(evaluated_matches) >= 2:
            top_score = evaluated_matches[0].overall_score
            second_score = evaluated_matches[1].overall_score
            if (top_score - second_score) <= 10.0 and top_score >= 60.0:
                ambiguity = True
                # Mark top candidates as AMBIGUOUS
                for m in evaluated_matches:
                    if (top_score - m.overall_score) <= 10.0:
                        m.confidence = "AMBIGUOUS"
                        m.explanation += " (Multiple similar candidate matches exist; manual verification required)."

        summary_text = (
            f"Evaluated {len(candidates)} records. Found {len(evaluated_matches)} candidate matches. "
            f"{'WARNING: Ambiguous candidate matches detected.' if ambiguity else 'Primary match identified.'}"
        )

        return ResolutionResult(
            target_person=target,
            total_candidates_evaluated=len(candidates),
            matched_candidates=evaluated_matches,
            ambiguity_flag=ambiguity,
            summary=summary_text
        )

    @staticmethod
    def _evaluate_single_candidate(
        target: TargetPersonInput,
        cand: RecordCandidateInput
    ) -> MatchCandidate:

        positive: List[str] = []
        negative: List[str] = []
        missing: List[str] = []

        # 1. Name Similarity (Weight: 45%)
        name_cand_str = cand.owner_name_en or cand.owner_name_kn or ""
        name_score = PhoneticEngine.calculate_name_similarity(target.ancestor_name, name_cand_str)

        if name_score >= 85.0:
            positive.append(f"High phonetic name match '{name_cand_str}' ({name_score}%)")
        elif name_score >= 60.0:
            positive.append(f"Moderate name match '{name_cand_str}' ({name_score}%)")
        else:
            negative.append(f"Low name similarity with '{name_cand_str}' ({name_score}%)")

        # 2. Parent / Husband Name Match (Weight: 25%)
        parent_score = 0.0
        if target.father_or_husband_name and cand.father_or_husband_name:
            parent_score = PhoneticEngine.calculate_name_similarity(
                target.father_or_husband_name,
                cand.father_or_husband_name
            )
            if parent_score >= 75.0:
                positive.append(f"Matching parent/husband name '{cand.father_or_husband_name}' ({parent_score}%)")
            else:
                negative.append(f"Parent name mismatch: Target '{target.father_or_husband_name}' vs Record '{cand.father_or_husband_name}'")
        else:
            missing.append("Parent/Husband name unavailable for comparison")
            parent_score = 50.0  # Neutral baseline when parent name missing

        # 3. Location Match (Weight: 20%)
        location_score = 0.0
        loc_matches = 0
        loc_checks = 0

        if target.village_name and cand.village_name:
            loc_checks += 1
            if target.village_name.lower().strip() == cand.village_name.lower().strip():
                loc_matches += 1
                positive.append(f"Matching village '{cand.village_name}'")
            else:
                negative.append(f"Location mismatch: Target village '{target.village_name}' vs Record '{cand.village_name}'")

        if target.taluk_name and cand.taluk_name:
            loc_checks += 1
            if target.taluk_name.lower().strip() == cand.taluk_name.lower().strip():
                loc_matches += 1
                positive.append(f"Matching taluk '{cand.taluk_name}'")

        if loc_checks > 0:
            location_score = (loc_matches / loc_checks) * 100.0
        else:
            missing.append("Location context unavailable for comparison")
            location_score = 50.0

        # 4. Survey Plot Context Match (Weight: 10%)
        survey_score = 0.0
        if target.survey_number and cand.survey_number:
            if target.survey_number.strip() == cand.survey_number.strip():
                survey_score = 100.0
                positive.append(f"Matching survey plot '{cand.survey_number}'")
            else:
                negative.append(f"Survey plot mismatch: Target '{target.survey_number}' vs Record '{cand.survey_number}'")
                survey_score = 0.0
        else:
            missing.append("Survey plot context unavailable")
            survey_score = 50.0

        # Composite Weighted Overall Score
        overall_score = (
            (name_score * 0.45) +
            (parent_score * 0.25) +
            (location_score * 0.20) +
            (survey_score * 0.10)
        )
        overall_score = round(min(100.0, max(0.0, overall_score)), 1)

        # Categorize Confidence
        if overall_score >= 80.0 and len(negative) == 0:
            confidence = "HIGH"
        elif overall_score >= 65.0:
            confidence = "MEDIUM"
        elif overall_score >= 45.0:
            confidence = "LOW"
        else:
            confidence = "LOW"

        # Generate Transparent Explanation
        explanation = EntityResolutionEngine._generate_explanation(positive, negative, overall_score)

        return MatchCandidate(
            record_id=cand.record_id,
            record_type=cand.record_type,
            owner_name=name_cand_str,
            reference_doc=cand.reference_doc,
            overall_score=overall_score,
            confidence=confidence,
            name_score=name_score,
            parent_score=parent_score,
            location_score=location_score,
            survey_score=survey_score,
            positive_evidence=positive,
            negative_evidence=negative,
            missing_evidence=missing,
            explanation=explanation
        )

    @staticmethod
    def _generate_explanation(positive: List[str], negative: List[str], score: float) -> str:
        if positive and not negative:
            return f"High confidence match ({score}%): " + ", ".join(positive[:3]) + "."
        elif positive and negative:
            return f"Moderate match ({score}%): " + ", ".join(positive[:2]) + f", but {negative[0]}."
        elif negative:
            return f"Low confidence match ({score}%): " + ", ".join(negative[:2]) + "; manual verification required."
        return f"Match evaluated with score {score}%."
