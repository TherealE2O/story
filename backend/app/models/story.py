from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Literal
from datetime import datetime
from enum import Enum


class ConceptInputType(str, Enum):
    TEXT = "text"
    AUDIO = "audio"
    IMAGE = "image"


class ConceptInput(BaseModel):
    type: ConceptInputType
    content: str
    description: Optional[str] = None


class QuestionStatus(str, Enum):
    PENDING = "pending"
    ANSWERED = "answered"
    SKIPPED = "skipped"
    PRUNED = "pruned"


class Question(BaseModel):
    id: str
    text: str
    parent_id: Optional[str] = None
    entity_type: Optional[str] = None
    entity_name: Optional[str] = None
    status: QuestionStatus = QuestionStatus.PENDING
    order: int


class Answer(BaseModel):
    question_id: str
    text: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Character(BaseModel):
    name: str
    background: Optional[str] = None
    motivations: Optional[str] = None
    relationships: Dict[str, str] = Field(default_factory=dict)
    physical_description: Optional[str] = None
    personality: Optional[str] = None
    relevance: Optional[str] = None


class Setting(BaseModel):
    name: str
    description: Optional[str] = None
    atmosphere: Optional[str] = None
    rules: Optional[str] = None
    relevance: Optional[str] = None


class PlotOutline(BaseModel):
    summary: str
    major_events: List[str] = Field(default_factory=list)
    arcs: List[Dict[str, str]] = Field(default_factory=list)


class SourceOfTruth(BaseModel):
    plot_outline: PlotOutline
    characters: Dict[str, Character] = Field(default_factory=dict)
    settings: Dict[str, Setting] = Field(default_factory=dict)
    world_rules: Optional[str] = None
    themes: List[str] = Field(default_factory=list)


class ChapterEvent(BaseModel):
    order: int
    description: str


class CommandType(str, Enum):
    EXACT = "exact"
    IMPROVE = "improve"
    CLARIFY = "clarify"


class RefinementCommand(BaseModel):
    content: str
    command: CommandType


class ChapterDraft(BaseModel):
    chapter_number: int
    events: List[ChapterEvent]
    draft_text: str = ""
    refinements: List[RefinementCommand] = Field(default_factory=list)
    is_complete: bool = False


class ProjectPhase(str, Enum):
    WORLDBUILDING = "worldbuilding"
    DRAFTING = "drafting"


class AIResponse(BaseModel):
    text: str
    audio: Optional[str] = None  # Base64-encoded audio
    needs_clarification: bool = False
    question: Optional[str] = None


class StoryProject(BaseModel):
    id: str
    title: Optional[str] = None
    concept: Optional[ConceptInput] = None
    phase: ProjectPhase = ProjectPhase.WORLDBUILDING
    questions: List[Question] = Field(default_factory=list)
    answers: List[Answer] = Field(default_factory=list)
    source_of_truth: Optional[SourceOfTruth] = None
    chapters: List[ChapterDraft] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    tts_enabled: bool = True  # Enable/disable TTS per project
