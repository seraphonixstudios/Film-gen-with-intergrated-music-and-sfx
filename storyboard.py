
# Storyboard Module
from dataclasses import dataclass
from typing import List, Optional, Dict
from pathlib import Path
import json


@dataclass
class Scene:
    scene_number: int
    description: str
    duration: int
    style: str
    prompt: str = ""
    generated_video: Optional[str] = None
    status: str = "pending"


class StoryboardManager:
    def __init__(self):
        self.scenes: List[Scene] = []
    
    def add_scene(self, description: str, duration: int = 5, style: str = "Cinematic", prompt: str = ""):
        scene = Scene(
            scene_number=len(self.scenes) + 1,
            description=description,
            duration=duration,
            style=style,
            prompt=prompt
        )
        self.scenes.append(scene)
        return scene
    
    def remove_scene(self, scene_number: int):
        self.scenes = [s for s in self.scenes if s.scene_number != scene_number]
        self._renumber_scenes()
    
    def _renumber_scenes(self):
        for i, scene in enumerate(self.scenes):
            scene.scene_number = i + 1
    
    def get_storyboard(self) -> List[Dict]:
        return [
            {
                "number": s.scene_number,
                "description": s.description,
                "duration": s.duration,
                "style": s.style,
                "status": s.status
            }
            for s in self.scenes
        ]
    
    def get_total_duration(self) -> int:
        return sum(s.duration for s in self.scenes)
    
    def clear(self):
        self.scenes = []
    
    def from_template(self, template_data: dict):
        self.clear()
        for scene_data in template_data.get("scenes", []):
            self.add_scene(
                description=scene_data["description"],
                duration=scene_data.get("duration", 5),
                style=scene_data.get("style", "Cinematic")
            )
