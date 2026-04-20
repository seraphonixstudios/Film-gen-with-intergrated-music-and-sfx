"""
Film Gen v3 - AI-Enhanced Film Generator
Integrated with multi-provider AI for enhanced prompts
"""

import os
import uuid
from pathlib import Path
from typing import Tuple, List, Optional
import gradio as gr
import torch
from diffusers import StableDiffusionPipeline, StableVideoDiffusionPipeline
from diffusers.utils import load_image
from audiocraft.models import MusicGen, AudioGen
from audiocraft.data.audio import audio_write
import moviepy.editor as mpe
from scipy.io import wavfile
import numpy as np
import tempfile

# AI Enhancement
try:
    from ai_enhancement import enhance_prompt, check_ai_status
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("AI enhancement not available")

class Config:
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    OUTPUT_DIR = Path("outputs")
    VIDEO_RESOLUTION = (1024, 576)
    NUM_FRAMES = 25
    FPS = 25
    VIDEO_DURATION = 10
    MUSIC_DURATION = 15
    SFX_DURATION = 8
    
    @classmethod
    def setup(cls):
        cls.OUTPUT_DIR.mkdir(exist_ok=True)

_models_cache = {}

def get_models():
    global _models_cache
    if _models_cache:
        return _models_cache
    
    print("Loading diffusion models...")
    image_pipe = StableDiffusionPipeline.from_pretrained(
        "runwayml/stable-diffusion-v1-5",
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        safety_checker=None
    )
    image_pipe.enable_attention_slicing()
    image_pipe = image_pipe.to(Config.DEVICE)
    
    video_pipe = StableVideoDiffusionPipeline.from_pretrained(
        "stabilityai/stable-video-diffusion-img2vid",
        torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
        variant="fp16"
    )
    video_pipe.enable_attention_slicing()
    video_pipe = video_pipe.to(Config.DEVICE)
    
    print("Loading audio models...")
    music_model = MusicGen.get_pretrained("large")
    music_model.set_generation_params(duration=Config.MUSIC_DURATION)
    
    sfx_model = AudioGen.get_pretrained("medium")
    sfx_model.set_generation_params(duration=Config.SFX_DURATION)
    
    _models_cache = {
        'image_pipe': image_pipe,
        'video_pipe': video_pipe,
        'music_model': music_model,
        'sfx_model': sfx_model
    }
    print("All models loaded!")
    return _models_cache


def extract_elements(prompt: str) -> Tuple[str, str, str, str, str]:
    prompt_lower = prompt.lower()
    
    styles = ['cinematic', 'anime', 'realistic', 'vaporwave', 'noir', 'fantasy', 'sci-fi', 'documentary']
    style = 'cinematic'
    for s in styles:
        if s in prompt_lower:
            style = s
            break
    
    moods = {
        'happy': ['happy', 'joyful', 'funny', 'bright', 'cheerful'],
        'sad': ['sad', 'melancholy', 'gloomy', 'dark', 'tearful'],
        'tense': ['tense', 'suspenseful', 'dramatic', 'intense', 'thrilling'],
        'calm': ['calm', 'peaceful', 'serene', 'relaxed', 'gentle'],
        'epic': ['epic', 'grand', 'majestic', 'powerful', 'heroic']
    }
    mood = 'epic'
    for m, kws in moods.items():
        if any(kw in prompt_lower for kw in kws):
            mood = m
            break
    
    music_styles = ['orchestral', 'ambient', 'electronic', 'piano', 'synthwave', 'ambient']
    music_style = 'orchestral'
    for ms in music_styles:
        if ms in prompt_lower:
            music_style = ms
            break
    
    sfx_styles = ['nature', 'urban', 'space', 'battle', 'futuristic', 'ambient']
    sfx_style = 'ambient'
    for ss in sfx_styles:
        if ss in prompt_lower:
            sfx_style = ss
            break
    
    keywords = [w.strip() for w in prompt_lower.replace(',', ' ').split() if len(w) > 3]
    
    return style, mood, music_style, sfx_style, ' '.join(keywords[:10])


def generate_image(prompt: str) -> Path:
    models = get_models()
    pipe = models['image_pipe']
    
    full_prompt = f"{prompt}, high quality, detailed, 8k, cinematic lighting"
    
    image = pipe(
        full_prompt,
        width=Config.VIDEO_RESOLUTION[1],
        height=Config.VIDEO_RESOLUTION[0],
        num_inference_steps=40,
        guidance_scale=7.5,
        generator=torch.Generator(device=Config.DEVICE).manual_seed(42)
    ).images[0]
    
    output_path = Config.OUTPUT_DIR / f"img_{uuid.uuid4().hex[:8]}.png"
    image.save(output_path)
    return output_path


def generate_video(prompt: str) -> Tuple[Path, int]:
    models = get_models()
    video_pipe = models['video_pipe']
    
    conditioning_path = generate_image(prompt)
    image = load_image(conditioning_path)
    
    frames = video_pipe(
        image,
        num_frames=Config.NUM_FRAMES,
        num_inference_steps=25,
        fps=Config.FPS,
        motion_bucket_id=127,
        guidance_scale=7.5
    ).frames[0]
    
    import PIL.Image
    import imageio
    
    temp_dir = Path(tempfile.mkdtemp())
    frame_paths = []
    
    for i, frame in enumerate(frames):
        if isinstance(frame, PIL.Image.Image):
            fp = temp_dir / f"frame_{i:03d}.png"
            frame.save(fp)
            frame_paths.append(fp)
    
    video_path = Config.OUTPUT_DIR / f"vid_{uuid.uuid4().hex[:8]}.mp4"
    writer = imageio.get_writer(str(video_path), fps=Config.FPS)
    
    for fp in frame_paths:
        writer.append_data(imageio.imread(fp))
    
    writer.close()
    
    for fp in frame_paths:
        fp.unlink()
    temp_dir.rmdir()
    
    return video_path, Config.NUM_FRAMES


def generate_music(prompt: str, mood: str, duration: int = 15) -> Path:
    models = get_models()
    music_model = models['music_model']
    
    full_prompt = f"{mood} film score, {prompt}, instrumental, no vocals, high quality"
    
    wav = music_model.generate([full_prompt])
    
    output_path = Config.OUTPUT_DIR / f"music_{uuid.uuid4().hex[:8]}.wav"
    audio_write(str(output_path.stem), wav[0].cpu(), music_model.sample_rate, strategy="loudness")
    
    return output_path


def generate_sfx(prompt: str, style: str, duration: int = 8) -> Path:
    models = get_models()
    sfx_model = models['sfx_model']
    
    full_prompt = f"{style} sound effects, {prompt}, cinematic, high quality"
    
    wav = sfx_model.generate([full_prompt])
    
    output_path = Config.OUTPUT_DIR / f"sfx_{uuid.uuid4().hex[:8]}.wav"
    audio_write(str(output_path.stem), wav[0].cpu(), sfx_model.sample_rate, strategy="loudness")
    
    return output_path


def mix_audio_and_video(video_path: Path, music_path: Path, sfx_path: Path, output_path: Path) -> Path:
    video = mpe.VideoFileClip(str(video_path))
    music = mpe.AudioFileClip(str(music_path))
    sfx = mpe.AudioFileClip(str(sfx_path))
    
    vid_duration = video.duration
    
    music = music.subclipped(0, vid_duration)
    sfx = sfx.subclipped(0, vid_duration)
    
    mixed = mpe.CompositeAudioClip([
        music.volumed_normalized(0.7),
        sfx.volumed_normalized(0.5)
    ])
    
    final = video.set_audio(mixed)
    
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    final.write_videofile(
        str(output_path),
        codec='libx264',
        audio_codec='aac',
        fps=Config.FPS,
        logger=None
    )
    
    for clip in [video, music, sfx, final]:
        clip.close()
    
    return output_path


def generate_film(
    prompt: str,
    duration: int = 10,
    use_ai_enhance: bool = True
) -> Tuple[Path, str]:
    Config.setup()
    
    # AI-enhance the prompt
    enhanced_prompt = prompt
    if use_ai_enhance and AI_AVAILABLE:
        try:
            status = check_ai_status()
            if status.get("available"):
                print("[AI] Enhancing prompt...")
                enhanced_prompt = enhance_prompt(prompt, "cinematic")
                print(f"[AI] Enhanced: {enhanced_prompt[:100]}...")
        except Exception as e:
            print(f"[AI] Enhancement failed: {e}")
    
    style, mood, music_style, sfx_style, keywords = extract_elements(enhanced_prompt)
    
    print(f"[1/4] Generating video for: {keywords[:30]}...")
    video_path, frames = generate_video(enhanced_prompt)
    print(f"    Video: {frames} frames, {Config.VIDEO_RESOLUTION}")
    
    print(f"[2/4] Generating {mood} music...")
    music_path = generate_music(enhanced_prompt, mood, duration)
    print(f"    Music: {music_path.name}")
    
    print(f"[3/4] Generating {sfx_style} SFX...")
    sfx_path = generate_sfx(enhanced_prompt, sfx_style, duration)
    print(f"    SFX: {sfx_path.name}")
    
    print(f"[4/4] Mixing audio-video...")
    output_path = Config.OUTPUT_DIR / f"film_{uuid.uuid4().hex[:8]}.mp4"
    final_path = mix_audio_and_video(video_path, music_path, sfx_path, output_path)
    print(f"    Final: {final_path.name}")
    
    for p in [video_path, music_path, sfx_path]:
        if p.exists():
            p.unlink()
    
    status = f"Generated: {frames} frames, {use_ai_enhance and AI_AVAILABLE and 'AI-enhanced' or 'standard'}, {duration}s"
    return final_path, status


def clear_cache():
    global _models_cache
    _models_cache = {}
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return "Cache cleared. Models will reload on next generation."


with gr.Blocks(title="AI Film Generator v3", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🎬 AI Film Generator v3")
    gr.Markdown("AI-enhanced video + music + SFX generation using multi-provider AI (Ollama, Groq, OpenAI)")
    
    # AI Status
    ai_status = check_ai_status() if AI_AVAILABLE else {"available": False}
    if ai_status.get("available"):
        gr.Markdown(f"🤖 **AI Enhancement: Available** ({', '.join(ai_status.get('providers', []))})")
    else:
        gr.Markdown("💡 **Tip:** Install Ollama for free local AI enhancement! https://ollama.com")
    
    with gr.Row():
        with gr.Column():
            prompt_input = gr.Textbox(
                label="Film Prompt",
                placeholder="Example: A futuristic cyberpunk city at night, neon lights, rain, cinematic, epic music, ambient city sounds",
                lines=3
            )
            
            duration_slider = gr.Slider(
                minimum=5, maximum=30, value=10, step=1,
                label="Duration (seconds)"
            )
            
            ai_enhance_checkbox = gr.Checkbox(
                label="Use AI to enhance prompt",
                value=AI_AVAILABLE and ai_status.get("available", False),
                interactive=AI_AVAILABLE and ai_status.get("available", False)
            )
            
            with gr.Row():
                gen_btn = gr.Button("Generate Film", variant="primary", scale=2)
                clear_btn = gr.Button("Clear Cache", variant="secondary")
            
            gr.Examples(
                examples=[
                    ["A peaceful forest with waterfall, nature documentary style, calm piano music, ambient nature sounds", 15, True],
                    ["Epic medieval battle scene, cinematic action, orchestral score, battle sounds", 10, True],
                    ["Romantic sunset on beach, warm colors, soft ambient music, ocean waves", 15, True],
                    ["Steampunk airship floating above mountains, detailed, cinematic, adventurous music", 12, True]
                ],
                inputs=[prompt_input, duration_slider, ai_enhance_checkbox]
            )
        
        with gr.Column():
            output_video = gr.Video(label="Generated Film")
            status_text = gr.Textbox(label="Status", lines=2)
    
    gen_btn.click(
        fn=generate_film,
        inputs=[prompt_input, duration_slider, ai_enhance_checkbox],
        outputs=[output_video, status_text]
    ).then(
        fn=lambda: "Generation complete! ✅",
        outputs=status_text
    )
    
    clear_btn.click(fn=clear_cache, outputs=status_text)

if __name__ == "__main__":
    demo.launch(share=False)