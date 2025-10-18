from fastapi import APIRouter, HTTPException
from typing import List
from app.models.story import Question, Answer, QuestionStatus, SourceOfTruth, AIResponse
from app.database.projects import project_db
from app.services.worldbuilding_service import WorldBuildingService
from app.services.gemini_service import GeminiService
from datetime import datetime
from pydantic import BaseModel

router = APIRouter(prefix="/api/worldbuilding", tags=["worldbuilding"])


class GenerateQuestionsRequest(BaseModel):
    concept: str
    count: int = 50


class AnswerRequest(BaseModel):
    question_id: str
    answer_text: str


class PruneEntityRequest(BaseModel):
    entity_name: str


@router.post("/{project_id}/questions", response_model=AIResponse)
async def generate_questions(project_id: str, request: GenerateQuestionsRequest):
    """Generate initial worldbuilding questions with optional TTS."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    service = WorldBuildingService()
    questions = await service.generate_initial_questions(request.concept, request.count)
    
    project.questions.extend(questions)
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    # Get first question for response
    first_question = questions[0].text if questions else "Questions generated successfully."
    
    # Generate audio if TTS is enabled
    audio = None
    if project.tts_enabled:
        gemini = GeminiService()
        audio = await gemini.text_to_speech(first_question)
    
    return AIResponse(
        text=first_question,
        audio=audio
    )


@router.post("/{project_id}/answer", response_model=AIResponse)
async def submit_answer(project_id: str, request: AnswerRequest):
    """Submit an answer and generate follow-up questions if needed with TTS."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Find the question
    question = next((q for q in project.questions if q.id == request.question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    # Create answer
    answer = Answer(
        question_id=request.question_id,
        text=request.answer_text
    )
    project.answers.append(answer)
    
    # Mark question as answered
    question.status = QuestionStatus.ANSWERED
    
    # Process answer for new entities
    service = WorldBuildingService()
    new_questions = await service.process_answer(answer, question, project.questions)
    
    if new_questions:
        project.questions.extend(new_questions)
    
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    # Generate response text
    if new_questions:
        response_text = f"I found {len(new_questions)} new entities to explore. {new_questions[0].text}"
    else:
        # Get next pending question
        next_q = next((q for q in project.questions if q.status == QuestionStatus.PENDING), None)
        if next_q:
            response_text = next_q.text
        else:
            response_text = "All questions answered! Ready to generate your Source of Truth document?"
    
    # Generate audio if TTS is enabled
    audio = None
    if project.tts_enabled:
        gemini = GeminiService()
        audio = await gemini.text_to_speech(response_text)
    
    return AIResponse(
        text=response_text,
        audio=audio
    )


@router.post("/{project_id}/skip/{question_id}")
async def skip_question(project_id: str, question_id: str):
    """Skip a question."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    question = next((q for q in project.questions if q.id == question_id), None)
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    
    question.status = QuestionStatus.SKIPPED
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return {"message": "Question skipped"}


@router.post("/{project_id}/prune", response_model=dict)
async def prune_entity(project_id: str, request: PruneEntityRequest):
    """Prune all questions related to an entity."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    service = WorldBuildingService()
    pruned = await service.prune_entity_questions(request.entity_name, project.questions)
    
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return {
        "message": f"Pruned {len(pruned)} questions for entity '{request.entity_name}'",
        "pruned_count": len(pruned)
    }


@router.post("/{project_id}/generate-source-of-truth", response_model=SourceOfTruth)
async def generate_source_of_truth(project_id: str):
    """Generate the Source of Truth document from Q&A session."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    if not project.concept:
        raise HTTPException(status_code=400, detail="Project must have a concept")
    
    service = WorldBuildingService()
    source_of_truth = await service.generate_source_of_truth(
        project_id=project.id,
        concept=project.concept.content,
        questions=project.questions,
        answers=project.answers
    )
    
    project.source_of_truth = source_of_truth
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return source_of_truth


@router.get("/{project_id}/questions", response_model=List[Question])
async def get_questions(project_id: str, status: QuestionStatus = None):
    """Get questions for a project, optionally filtered by status."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    questions = project.questions
    if status:
        questions = [q for q in questions if q.status == status]
    
    return questions
