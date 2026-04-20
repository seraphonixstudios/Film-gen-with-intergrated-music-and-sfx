
# Project Management Module
# Save and load film generation projects

import json
import os
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, asdict, field
from typing import List, Dict, Optional, Any


@dataclass
class Scene:
    # Represents a single scene in a project
    scene_number: int
    description: str
    duration: int
    style: str
    prompt: str = ''
    generated_video: Optional[str] = None
    generated_music: Optional[str] = None
    generated_sfx: Optional[str] = None
    status: str = 'pending'  # pending, generating, completed, error


@dataclass
class Project:
    # Represents a complete film project
    id: str
    name: str
    description: str = ''
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    scenes: List[Scene] = field(default_factory=list)
    settings: Dict[str, Any] = field(default_factory=dict)
    final_video: Optional[str] = None
    status: str = 'draft'  # draft, in_progress, completed, archived
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'scenes': [asdict(s) for s in self.scenes],
            'settings': self.settings,
            'final_video': self.final_video,
            'status': self.status
        }
    
    @classmethod
    def from_dict(cls, data):
        scenes = [Scene(**s) for s in data.get('scenes', [])]
        return cls(
            id=data['id'],
            name=data['name'],
            description=data.get('description', ''),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat()),
            scenes=scenes,
            settings=data.get('settings', {}),
            final_video=data.get('final_video'),
            status=data.get('status', 'draft')
        )


class ProjectManager:
    # Manages saving and loading of film projects
    
    def __init__(self, projects_dir='projects'):
        self.projects_dir = Path(projects_dir)
        self.projects_dir.mkdir(exist_ok=True)
        self.current_project = None
    
    def create_project(self, name, description=''):
        # Create a new project
        import uuid
        project = Project(
            id=str(uuid.uuid4())[:8],
            name=name,
            description=description
        )
        self.current_project = project
        self.save_project(project)
        return project
    
    def save_project(self, project):
        # Save a project to disk
        project.updated_at = datetime.now().isoformat()
        file_path = self.projects_dir / f'{project.id}.json'
        with open(file_path, 'w') as f:
            json.dump(project.to_dict(), f, indent=2)
        return file_path
    
    def load_project(self, project_id):
        # Load a project from disk
        file_path = self.projects_dir / f'{project_id}.json'
        if file_path.exists():
            with open(file_path, 'r') as f:
                data = json.load(f)
            self.current_project = Project.from_dict(data)
            return self.current_project
        return None
    
    def list_projects(self):
        # List all saved projects
        projects = []
        for file_path in self.projects_dir.glob('*.json'):
            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)
                projects.append({
                    'id': data['id'],
                    'name': data['name'],
                    'description': data.get('description', ''),
                    'created_at': data.get('created_at', ''),
                    'status': data.get('status', 'draft')
                })
            except Exception as e:
                print(f'Error loading project {file_path}: {e}')
        return sorted(projects, key=lambda x: x['created_at'], reverse=True)
    
    def delete_project(self, project_id):
        # Delete a project
        file_path = self.projects_dir / f'{project_id}.json'
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def add_scene_to_project(self, project_id, scene):
        # Add a scene to a project
        project = self.load_project(project_id)
        if project:
            project.scenes.append(scene)
            self.save_project(project)
            return True
        return False
    
    def update_scene_status(self, project_id, scene_number, status):
        # Update the status of a scene
        project = self.load_project(project_id)
        if project:
            for scene in project.scenes:
                if scene.scene_number == scene_number:
                    scene.status = status
                    break
            self.save_project(project)
            return True
        return False
    
    def get_project_preview_data(self, project_id):
        # Get data for project preview
        project = self.load_project(project_id)
        if not project:
            return {}
        
        total_duration = sum(s.duration for s in project.scenes)
        completed_scenes = len([s for s in project.scenes if s.status == 'completed'])
        
        return {
            'id': project.id,
            'name': project.name,
            'description': project.description,
            'total_scenes': len(project.scenes),
            'completed_scenes': completed_scenes,
            'total_duration': total_duration,
            'status': project.status,
            'scenes': [asdict(s) for s in project.scenes]
        }
