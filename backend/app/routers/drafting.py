from fastapi import APIRouter, HTTPException
from typing import List
from app.models.story import ChapterEvent, ChapterDraft, RefinementCommand, ProjectPhase, AIResponse
from app.database.projects import project_db
from app.services.drafting_service import DraftingService
from app.services.gemini_service import GeminiService
from datetime import datetime
from pydantic import BaseModel

router = APIRouter(prefix="/api/drafting", tags=["drafting"])


class CreateChapterRequest(BaseModel):
    chapter_number: int
    events: List[ChapterEvent]


class RefineRequest(BaseModel):
    chapter_number: int
    refinement: RefinementCommand


@router.post("/{project_id}/chapter", response_model=ChapterDraft)
async def create_chapter(project_id: str, request: CreateChapterRequest):
    """Create a new chapter with initial draft."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not project.source_of_truth:
        raise HTTPException(
            status_code=400, 
            detail="Must complete worldbuilding phase first"
        )
    
    # Switch to drafting phase if needed
    if project.phase != ProjectPhase.DRAFTING:
        project.phase = ProjectPhase.DRAFTING
    
    # Generate initial draft
    service = DraftingService()
    draft_text = await service.generate_initial_draft(
        project_id=project.id,
        chapter_number=request.chapter_number,
        events=request.events
    )
    
    chapter = ChapterDraft(
        chapter_number=request.chapter_number,
        events=request.events,
        draft_text=draft_text
    )
    
    # Check if chapter already exists
    existing_idx = next(
        (i for i, ch in enumerate(project.chapters) if ch.chapter_number == request.chapter_number),
        None
    )
    
    if existing_idx is not None:
        project.chapters[existing_idx] = chapter
    else:
        project.chapters.append(chapter)
    
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return chapter


@router.post("/{project_id}/refine", response_model=AIResponse)
async def refine_chapter(project_id: str, request: RefineRequest):
    """Refine a section of a chapter with TTS response."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Find the chapter
    chapter = next(
        (ch for ch in project.chapters if ch.chapter_number == request.chapter_number),
        None
    )
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    # Refine the section
    service = DraftingService()
    refined_text = await service.refine_draft_section(
        project_id=project.id,
        current_draft=chapter.draft_text,
        refinement=request.refinement
    )
    
    # Check if clarification is needed
    needs_clarification = refined_text.startswith("[CLARIFICATION_NEEDED]")
    
    if needs_clarification:
        question = refined_text.replace("[CLARIFICATION_NEEDED]", "").strip()
        
        # Generate audio for clarification question
        audio = None
        if project.tts_enabled:
            gemini = GeminiService()
            audio = await gemini.text_to_speech(question)
        
        return AIResponse(
            text=question,
            audio=audio,
            needs_clarification=True,
            question=question
        )
    
    # Add refinement to history
    chapter.refinements.append(request.refinement)
    
    # Update draft text
    chapter.draft_text += f"\n\n{refined_text}"
    
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    response_text = "Section refined. Check the editor for updates."
    
    # Generate audio
    audio = None
    if project.tts_enabled:
        gemini = GeminiService()
        audio = await gemini.text_to_speech(response_text)
    
    return AIResponse(
        text=response_text,
        audio=audio,
        needs_clarification=False
    )


@router.get("/{project_id}/chapter/{chapter_number}", response_model=ChapterDraft)
async def get_chapter(project_id: str, chapter_number: int):
    """Get a specific chapter."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    chapter = next(
        (ch for ch in project.chapters if ch.chapter_number == chapter_number),
        None
    )
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    return chapter


@router.get("/{project_id}/chapters", response_model=List[ChapterDraft])
async def list_chapters(project_id: str):
    """List all chapters for a project."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return sorted(project.chapters, key=lambda ch: ch.chapter_number)


@router.post("/{project_id}/chapter/{chapter_number}/complete")
async def mark_chapter_complete(project_id: str, chapter_number: int):
    """Mark a chapter as complete."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    chapter = next(
        (ch for ch in project.chapters if ch.chapter_number == chapter_number),
        None
    )
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    chapter.is_complete = True
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return {"message": "Chapter marked as complete"}


@router.post("/{project_id}/chapter/{chapter_number}/questions", response_model=List[str])
async def get_refinement_questions(project_id: str, chapter_number: int):
    """Get refinement questions for a chapter."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    chapter = next(
        (ch for ch in project.chapters if ch.chapter_number == chapter_number),
        None
    )
    if not chapter:
        raise HTTPException(status_code=404, detail="Chapter not found")
    
    service = DraftingService()
    questions = await service.generate_refinement_questions(
        project_id=project.id,
        draft=chapter.draft_text,
        events=chapter.events
    )
    
    return questions
