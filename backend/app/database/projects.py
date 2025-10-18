from typing import Dict, Optional
from app.models.story import StoryProject
import json
import os


class ProjectDatabase:
    """Simple file-based storage for projects. In production, use a real database."""
    
    def __init__(self, storage_dir: str = "./projects"):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def _get_project_path(self, project_id: str) -> str:
        return os.path.join(self.storage_dir, f"{project_id}.json")
    
    async def save_project(self, project: StoryProject) -> StoryProject:
        """Save a project to disk."""
        path = self._get_project_path(project.id)
        with open(path, 'w') as f:
            json.dump(project.model_dump(mode='json'), f, indent=2, default=str)
        return project
    
    async def get_project(self, project_id: str) -> Optional[StoryProject]:
        """Load a project from disk."""
        path = self._get_project_path(project_id)
        if not os.path.exists(path):
            return None
        
        with open(path, 'r') as f:
            data = json.load(f)
        
        return StoryProject(**data)
    
    async def list_projects(self) -> list[StoryProject]:
        """List all projects."""
        projects = []
        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                project_id = filename[:-5]
                project = await self.get_project(project_id)
                if project:
                    projects.append(project)
        return projects
    
    async def delete_project(self, project_id: str) -> bool:
        """Delete a project."""
        path = self._get_project_path(project_id)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False


# Singleton instance
project_db = ProjectDatabase()
