from typing import List
from pydantic import BaseModel, ConfigDict
from backend.app.schemas.plants import PlantOut
from backend.app.schemas.families import TFFamilyOut
from backend.app.schemas.stress_conditions import StressConditionOut
from backend.app.schemas.papers import ResearchPaperOut
from backend.app.schemas.targets import TargetGeneOut
from backend.app.schemas.pathways import PathwayOut
from backend.app.schemas.transcription_factors import TFSummaryOut

class SearchResultOut(BaseModel):
    query: str
    total_matches: int
    transcription_factors: List[TFSummaryOut] = []
    plants: List[PlantOut] = []
    families: List[TFFamilyOut] = []
    stress_conditions: List[StressConditionOut] = []
    target_genes: List[TargetGeneOut] = []
    pathways: List[PathwayOut] = []
    research_papers: List[ResearchPaperOut] = []

    model_config = ConfigDict(from_attributes=True)
