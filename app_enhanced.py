
# Film Gen Pro - Professional AI Film Generator
# Enhanced Gradio interface with professional video production features

import os
import sys
import json
import uuid
import shutil
from pathlib import Path
from typing import Tuple, List, Optional, Dict, Any
from datetime import datetime
from dataclasses import dataclass, asdict
import threading
import queue

import gradio as gr
import torch
from diffusers import StableDiffusionPipeline, StableVideoDiffusionPipeline
from diffusers.utils import load_image
from audiocraft.models import MusicGen, AudioGen
from audiocraft.data.audio import audio_write
import moviepy.editor as mpe
import numpy as np
import tempfile
import PIL.Image
import imageio

# Import enhanced modules
from style_presets import STYLE_PRESETS, get_preset_by_name, apply_preset
from templates import TEMPLATES, get_template_by_name, get_template_names
from project_manager import ProjectManager, Project, Scene
from export_handlers import ExportManager
from storyboard import StoryboardManager

# AI Enhancement
try:
    from ai_enhancement import enhance_prompt, check_ai_status, generate_script
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("AI enhancement not available")


class ModelCache:
    """Thread-safe model caching with lazy loading"""
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._cache = {}
        return cls._instance
    
    def get_model(self, model_name, loader_func):
        if model_name in self._cache:
            return self._cache[model_name]
        with cls._lock:
            if model_name not in self._cache:
                self._cache[model_name] = loader_func()
            return self._cache[model_name]
    
    def clear(self):
        with cls._lock:
            self._cache.clear()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()


class ProgressTracker:
    """Track generation progress with detailed status updates"""
    def __init__(self):
        self.current_step = 0
        self.total_steps = 0
        self.step_name = ""
        self.percentage = 0
        self.messages = []
    
    def start(self, total_steps):
        self.total_steps = total_steps
        self.current_step = 0
        self.messages = []
        self.update("Starting generation...", 0)
    
    def next_step(self, name):
        self.current_step += 1
        self.step_name = name
        self.percentage = int((self.current_step / self.total_steps) * 100)
        self.messages.append(f"[{self.current_step}/{self.total_steps}] {name}")
    
    def update(self, message, percentage):
        self.step_name = message
        self.percentage = percentage
    
    def get_status(self):
        return {
            "message": self.step_name,
            "percentage": self.percentage,
            "step": self.current_step,
            "total": self.total_steps,
            "history": self.messages
        }


class FilmGenerator:
    """Main film generation engine"""
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.output_dir = Path("outputs")
        self.output_dir.mkdir(exist_ok=True)
        self.model_cache = ModelCache()
        self.progress = ProgressTracker()
        self.project_manager = ProjectManager()
        self.export_manager = ExportManager()
        self.storyboard = StoryboardManager()
        self.generation_history = []
    
    def _load_image_pipeline(self):
        print("Loading image pipeline...")
        pipe = StableDiffusionPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            safety_checker=None
        )
        pipe.enable_attention_slicing()
        return pipe.to(self.device)
    
    def _load_video_pipeline(self):
        print("Loading video pipeline...")
        pipe = StableVideoDiffusionPipeline.from_pretrained(
            "stabilityai/stable-video-diffusion-img2vid",
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
            variant="fp16"
        )
        pipe.enable_attention_slicing()
        return pipe.to(self.device)
    
    def _load_music_model(self):
        print("Loading music model...")
        model = MusicGen.get_pretrained("large")
        model.set_generation_params(duration=15)
        return model
    
    def _load_sfx_model(self):
        print("Loading SFX model...")
        model = AudioGen.get_pretrained("medium")
        model.set_generation_params(duration=8)
        return model
    
    def extract_elements(self, prompt):
        prompt_lower = prompt.lower()
        
        styles = ["cinematic", "anime", "realistic", "vaporwave", "noir", "fantasy", "sci-fi", "documentary"]
        style = "cinematic"
        for s in styles:
            if s in prompt_lower:
                style = s
                break
        
        moods = {
            "happy": ["happy", "joyful", "funny", "bright", "cheerful"],
            "sad": ["sad", "melancholy", "gloomy", "dark", "tearful"],
            "tense": ["tense", "suspenseful", "dramatic", "intense", "thrilling"],
            "calm": ["calm", "peaceful", "serene", "relaxed", "gentle"],
            "epic": ["epic", "grand", "majestic", "powerful", "heroic"]
        }
        mood = "epic"
        for m, kws in moods.items():
            if any(kw in prompt_lower for kw in kws):
                mood = m
                break
        
        music_styles = ["orchestral", "ambient", "electronic", "piano", "synthwave"]
        music_style = "orchestral"
        for ms in music_styles:
            if ms in prompt_lower:
                music_style = ms
                break
        
        sfx_styles = ["nature", "urban", "space", "battle", "futuristic", "ambient"]
        sfx_style = "ambient"
        for ss in sfx_styles:
            if ss in prompt_lower:
                sfx_style = ss
                break
        
        return style, mood, music_style, sfx_style
    
    def generate_scene_preview(self, prompt, style_preset):
        try:
            image_pipe = self.model_cache.get_model("image", self._load_image_pipeline)
            
            if style_preset and style_preset != "None":
                full_prompt = apply_preset(prompt, style_preset)
            else:
                full_prompt = f"{prompt}, high quality, detailed, cinematic lighting"
            
            image = image_pipe(
                full_prompt,
                width=1024,
                height=576,
                num_inference_steps=25,
                guidance_scale=7.5
            ).images[0]
            
            preview_path = self.output_dir / f"preview_{uuid.uuid4().hex[:8]}.png"
            image.save(preview_path)
            return str(preview_path)
        except Exception as e:
            print(f"Preview generation error: {e}")
            return None
    
    def generate_video(self, prompt, num_frames=25):
        video_pipe = self.model_cache.get_model("video", self._load_video_pipeline)
        
        image_pipe = self.model_cache.get_model("image", self._load_image_pipeline)
        image = image_pipe(prompt, width=1024, height=576, num_inference_steps=20).images[0]
        
        frames = video_pipe(
            image,
            num_frames=num_frames,
            num_inference_steps=25,
            fps=25,
            motion_bucket_id=127,
            guidance_scale=7.5
        ).frames[0]
        
        temp_dir = Path(tempfile.mkdtemp())
        frame_paths = []
        
        for i, frame in enumerate(frames):
            if isinstance(frame, PIL.Image.Image):
                fp = temp_dir / f"frame_{i:03d}.png"
                frame.save(fp)
                frame_paths.append(fp)
        
        video_path = self.output_dir / f"vid_{uuid.uuid4().hex[:8]}.mp4"
        writer = imageio.get_writer(str(video_path), fps=25)
        
        for fp in frame_paths:
            writer.append_data(imageio.imread(fp))
        writer.close()
        
        for fp in frame_paths:
            fp.unlink()
        temp_dir.rmdir()
        
        return video_path
    
    def generate_music(self, prompt, mood, duration=15):
        music_model = self.model_cache.get_model("music", self._load_music_model)
        music_model.set_generation_params(duration=duration)
        
        full_prompt = f"{mood} film score, {prompt}, instrumental, no vocals"
        wav = music_model.generate([full_prompt])
        
        output_path = self.output_dir / f"music_{uuid.uuid4().hex[:8]}.wav"
        audio_write(str(output_path.stem), wav[0].cpu(), music_model.sample_rate, strategy="loudness")
        
        return output_path
    
    def generate_sfx(self, prompt, style, duration=8):
        sfx_model = self.model_cache.get_model("sfx", self._load_sfx_model)
        sfx_model.set_generation_params(duration=duration)
        
        full_prompt = f"{style} sound effects, {prompt}, cinematic"
        wav = sfx_model.generate([full_prompt])
        
        output_path = self.output_dir / f"sfx_{uuid.uuid4().hex[:8]}.wav"
        audio_write(str(output_path.stem), wav[0].cpu(), sfx_model.sample_rate, strategy="loudness")
        
        return output_path
    
    def mix_audio_video(self, video_path, music_path, sfx_path, output_path):
        video = mpe.VideoFileClip(str(video_path))
        music = mpe.AudioFileClip(str(music_path))
        sfx = mpe.AudioFileClip(str(sfx_path))
        
        vid_duration = video.duration
        music = music.subclipped(0, vid_duration)
        sfx = sfx.subclipped(0, vid_duration)
        
        mixed = mpe.CompositeAudioClip([
            music.volumex(0.7),
            sfx.volumex(0.5)
        ])
        
        final = video.set_audio(mixed)
        final.write_videofile(str(output_path), codec="libx264", audio_codec="aac", fps=25, logger=None)
        
        for clip in [video, music, sfx, final]:
            clip.close()
        
        return output_path
    
    def generate_single_film(self, prompt, duration=10, use_ai_enhance=True, style_preset="Cinematic"):
        self.progress.start(4)
        
        enhanced_prompt = prompt
        if use_ai_enhance and AI_AVAILABLE:
            try:
                enhanced_prompt = enhance_prompt(prompt, style_preset.lower())
            except Exception as e:
                print(f"AI enhancement failed: {e}")
        
        style, mood, music_style, sfx_style = self.extract_elements(enhanced_prompt)
        
        self.progress.next_step("Generating video frames...")
        video_path = self.generate_video(enhanced_prompt)
        
        self.progress.next_step("Composing background music...")
        music_path = self.generate_music(enhanced_prompt, mood, duration)
        
        self.progress.next_step("Creating sound effects...")
        sfx_path = self.generate_sfx(enhanced_prompt, sfx_style, duration)
        
        self.progress.next_step("Compositing final film...")
        output_path = self.output_dir / f"film_{uuid.uuid4().hex[:8]}.mp4"
        final_path = self.mix_audio_video(video_path, music_path, sfx_path, output_path)
        
        for p in [video_path, music_path, sfx_path]:
            if p.exists():
                p.unlink()
        
        self.progress.update("Generation complete!", 100)
        
        # Add to history
        self.generation_history.append({
            "date": datetime.now().isoformat(),
            "prompt": prompt,
            "duration": duration,
            "output": str(final_path)
        })
        
        return final_path


# Initialize generator
generator = FilmGenerator()


def create_interface():
    """Create the Gradio interface"""
    
    css = """
    .film-gen-pro { max-width: 1400px; margin: 0 auto; }
    .preview-gallery { display: flex; gap: 10px; flex-wrap: wrap; }
    .scene-card { border: 1px solid #ddd; padding: 10px; border-radius: 8px; }
    .progress-bar { height: 20px; background: #f0f0f0; border-radius: 10px; }
    """
    
    with gr.Blocks(css=css, title="Film Gen Pro", theme=gr.themes.Soft()) as app:
        
        # Header
        with gr.Row():
            with gr.Column():
                gr.Markdown("# Film Gen Pro")
                gr.Markdown("### Professional AI Film Generation Studio")
            with gr.Column():
                if AI_AVAILABLE:
                    ai_status = check_ai_status()
                    if ai_status.get("available"):
                        gr.Markdown(f"AI Enhancement: Available ({', '.join(ai_status.get('providers', []))})")
                    else:
                        gr.Markdown("AI Enhancement: Not available")
                else:
                    gr.Markdown("AI Enhancement: Not installed")
        
        # Main tabs
        with gr.Tabs():
            
            # Tab 1: Generate
            with gr.TabItem("Generate"):
                with gr.Row():
                    # Left panel - Controls
                    with gr.Column(scale=1):
                        gr.Markdown("### Storyboard")
                        
                        scene_list = gr.Dataframe(
                            headers=["#", "Description", "Duration", "Style"],
                            value=[],
                            label="Scenes",
                            interactive=False
                        )
                        
                        scene_desc = gr.Textbox(label="Scene Description", lines=2)
                        
                        with gr.Row():
                            scene_duration = gr.Slider(3, 30, value=5, step=1, label="Duration (s)")
                            scene_style = gr.Dropdown(
                                choices=list(STYLE_PRESETS.keys()),
                                value="Cinematic",
                                label="Style"
                            )
                        
                        with gr.Row():
                            add_scene_btn = gr.Button("Add Scene")
                            remove_scene_btn = gr.Button("Remove Last")
                            clear_scenes_btn = gr.Button("Clear All")
                        
                        gr.Markdown("---")
                        gr.Markdown("### Generation Settings")
                        
                        template_dropdown = gr.Dropdown(
                            choices=get_template_names(),
                            label="Load Template",
                            value=None
                        )
                        
                        style_preset_dropdown = gr.Dropdown(
                            choices=list(STYLE_PRESETS.keys()),
                            label="Style Preset",
                            value="Cinematic"
                        )
                        
                        use_ai_enhance = gr.Checkbox(
                            label="AI Prompt Enhancement",
                            value=AI_AVAILABLE
                        )
                        
                        with gr.Row():
                            generate_btn = gr.Button("Generate Film", variant="primary", size="lg")
                            preview_btn = gr.Button("Preview Scene", variant="secondary")
                        
                        clear_cache_btn = gr.Button("Clear Model Cache")
                    
                    # Right panel - Preview and Output
                    with gr.Column(scale=2):
                        with gr.Tabs():
                            with gr.TabItem("Preview"):
                                preview_image = gr.Image(label="Scene Preview", height=300)
                                preview_status = gr.Textbox(label="Preview Status", value="No preview generated")
                            
                            with gr.TabItem("Progress"):
                                progress_bar = gr.Slider(0, 100, value=0, label="Progress", interactive=False)
                                progress_text = gr.Textbox(label="Current Step", value="Ready")
                                progress_log = gr.Textbox(label="Generation Log", lines=10, interactive=False)
                            
                            with gr.TabItem("Output"):
                                output_video = gr.Video(label="Generated Film", height=400)
                                output_status = gr.Textbox(label="Status", value="No film generated yet")
            
            # Tab 2: Project Management
            with gr.TabItem("Project"):
                with gr.Row():
                    with gr.Column(scale=1):
                        gr.Markdown("### Project Management")
                        
                        project_name = gr.Textbox(label="Project Name")
                        project_desc = gr.Textbox(label="Description", lines=2)
                        
                        with gr.Row():
                            new_project_btn = gr.Button("New Project")
                            save_project_btn = gr.Button("Save Project")
                        
                        project_list = gr.Dataframe(
                            headers=["ID", "Name", "Created", "Status"],
                            value=generator.project_manager.list_projects(),
                            label="Saved Projects",
                            interactive=False
                        )
                        
                        with gr.Row():
                            load_project_btn = gr.Button("Load Selected")
                            delete_project_btn = gr.Button("Delete Selected")
                    
                    with gr.Column(scale=2):
                        gr.Markdown("### Project Preview")
                        project_preview = gr.JSON(label="Project Details")
            
            # Tab 3: History
            with gr.TabItem("History"):
                gr.Markdown("### Generation History")
                
                def get_history():
                    return [[h["date"], h["prompt"][:50] + "...", h["duration"], "Completed"] for h in generator.generation_history]
                
                history_df = gr.Dataframe(
                    headers=["Date", "Prompt", "Duration", "Status"],
                    value=get_history(),
                    label="Previous Generations",
                    interactive=False
                )
                
                refresh_history_btn = gr.Button("Refresh")
                refresh_history_btn.click(get_history, outputs=history_df)
            
            # Tab 4: Settings
            with gr.TabItem("Settings"):
                with gr.Row():
                    with gr.Column():
                        gr.Markdown("### Video Settings")
                        resolution_dropdown = gr.Dropdown(
                            choices=["1920x1080", "1280x720", "1024x576", "854x480"],
                            value="1024x576",
                            label="Resolution"
                        )
                        fps_slider = gr.Slider(15, 60, value=25, step=1, label="FPS")
                        num_frames_slider = gr.Slider(10, 50, value=25, step=1, label="Frames per Scene")
                    
                    with gr.Column():
                        gr.Markdown("### Audio Settings")
                        music_duration_slider = gr.Slider(5, 60, value=15, step=1, label="Music Duration (s)")
                        sfx_duration_slider = gr.Slider(5, 30, value=8, step=1, label="SFX Duration (s)")
                        music_volume = gr.Slider(0, 1, value=0.7, step=0.1, label="Music Volume")
                        sfx_volume = gr.Slider(0, 1, value=0.5, step=0.1, label="SFX Volume")
        
        # Event handlers
        def add_scene(desc, duration, style):
            generator.storyboard.add_scene(desc, duration, style)
            board = generator.storyboard.get_storyboard()
            return [[s["number"], s["description"], s["duration"], s["style"]] for s in board]
        
        def remove_last_scene():
            if generator.storyboard.scenes:
                generator.storyboard.scenes.pop()
            board = generator.storyboard.get_storyboard()
            return [[s["number"], s["description"], s["duration"], s["style"]] for s in board]
        
        def clear_scenes():
            generator.storyboard.clear()
            return []
        
        def load_template(template_name):
            template = get_template_by_name(template_name)
            if template:
                generator.storyboard.from_template(template)
                board = generator.storyboard.get_storyboard()
                return [[s["number"], s["description"], s["duration"], s["style"]] for s in board]
            return []
        
        def generate_preview(prompt, style):
            if not prompt:
                return None, "Please enter a prompt"
            preview_path = generator.generate_scene_preview(prompt, style)
            if preview_path:
                return preview_path, f"Preview generated successfully"
            return None, "Preview generation failed"
        
        def generate_film(prompt, use_ai, style):
            try:
                generator.progress.start(4)
                final_path = generator.generate_single_film(prompt, 10, use_ai, style)
                return str(final_path), "Generation complete!", 100, "Done"
            except Exception as e:
                return None, f"Error: {str(e)}", 0, "Failed"
        
        def clear_cache():
            generator.model_cache.clear()
            return "Cache cleared successfully"
        
        def create_new_project(name, desc):
            project = generator.project_manager.create_project(name, desc)
            projects = generator.project_manager.list_projects()
            return [[p["id"], p["name"], p["created_at"][:10], p["status"]] for p in projects]
        
        # Connect buttons
        add_scene_btn.click(
            add_scene,
            inputs=[scene_desc, scene_duration, scene_style],
            outputs=scene_list
        )
        remove_scene_btn.click(remove_last_scene, outputs=scene_list)
        clear_scenes_btn.click(clear_scenes, outputs=scene_list)
        template_dropdown.change(load_template, inputs=template_dropdown, outputs=scene_list)
        preview_btn.click(generate_preview, inputs=[scene_desc, style_preset_dropdown], outputs=[preview_image, preview_status])
        generate_btn.click(
            generate_film,
            inputs=[scene_desc, use_ai_enhance, style_preset_dropdown],
            outputs=[output_video, output_status, progress_bar, progress_text]
        )
        clear_cache_btn.click(clear_cache, outputs=output_status)
        new_project_btn.click(create_new_project, inputs=[project_name, project_desc], outputs=project_list)
        
        return app


if __name__ == "__main__":
    app = create_interface()
    app.launch(server_name="0.0.0.0", server_port=7860, share=False, debug=True)
