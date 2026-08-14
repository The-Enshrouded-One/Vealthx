"""
Entity Resolution Package Exporter
"""

from apps.api.app.resolution.phonetics import PhoneticEngine, KARNATAKA_HONORIFICS
from apps.api.app.resolution.engine import (
    EntityResolutionEngine,
    TargetPersonInput,
    RecordCandidateInput,
    MatchCandidate,
    ResolutionResult,
)

__all__ = [
    "PhoneticEngine",
    "KARNATAKA_HONORIFICS",
    "EntityResolutionEngine",
    "TargetPersonInput",
    "RecordCandidateInput",
    "MatchCandidate",
    "ResolutionResult",
]
