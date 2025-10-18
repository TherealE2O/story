from fastapi import APIRouter, HTTPException
from typing import List
from app.models.story import StoryProject, ConceptInput, ProjectPhase
from app.database.projects import project_db
import uuid
from datetime import datetime

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.post("/", response_model=StoryProject)
async def create_project():
    """Create a new story project."""
    project = StoryProject(
        id=str(uuid.uuid4()),
        phase=ProjectPhase.WORLDBUILDING
    )
    await project_db.save_project(project)
    return project


@router.get("/", response_model=List[StoryProject])
async def list_projects():
    """List all projects."""
    return await project_db.list_projects()


@router.get("/{project_id}", response_model=StoryProject)
async def get_project(project_id: str):
    """Get a specific project."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.put("/{project_id}", response_model=StoryProject)
async def update_project(project_id: str, project: StoryProject):
    """Update a project."""
    existing = await project_db.get_project(project_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    return project


@router.delete("/{project_id}")
async def delete_project(project_id: str):
    """Delete a project."""
    success = await project_db.delete_project(project_id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Also delete from vector database
    from app.services.vector_db_service import VectorDBService
    vector_db = VectorDBService()
    vector_db.delete_project(project_id)
    
    return {"message": "Project deleted successfully"}


@router.post("/{project_id}/concept", response_model=StoryProject)
async def set_concept(project_id: str, concept: ConceptInput):
    """Set the initial concept for a project."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # If image, generate description first
    if concept.type == "image":
        from app.services.gemini_service import GeminiService
        gemini = GeminiService()
        # In real implementation, handle image data properly
        concept.description = "Image description would go here"
    
    project.concept = concept
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return project


@router.post("/{project_id}/tts/toggle", response_model=StoryProject)
async def toggle_tts(project_id: str):
    """Toggle TTS on/off for a project."""
    project = await project_db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    project.tts_enabled = not project.tts_enabled
    project.updated_at = datetime.utcnow()
    await project_db.save_project(project)
    
    return project
