# Film Gen End-to-End - AI Film Generator

Complete AI film generation system with state-of-the-art models for video, music, and SFX.

## Features

- **Video Generation**: Stable Video Diffusion for high-quality 1024x576 videos (25 frames)
- **Music**: MusicGen Large (3.3B params) with mood/style detection
- **SFX**: AudioGen Medium (2B params) for film-grade sound effects
- **UI**: Gradio web interface with live preview & examples
- **Async Processing**: Non-blocking generation

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python app.py
```

Then open http://localhost:7860

## Example Prompts

- "A futuristic city with flying cars at night, cyberpunk style, electronic music, ambient city sounds"
- "A peaceful forest with a waterfall, realistic nature documentary style, calm piano music, nature sounds"
- "An epic battle scene in a fantasy world, cinematic action, orchestral score, battle sound effects"
- "A romantic sunset on the beach, warm glowing colors, soft ambient music, ocean waves sound"

## Config

Edit `Config` class in `app.py` for:
- Resolution: `VIDEO_RESOLUTION = (1024, 576)`
- Frames: `NUM_FRAMES = 25`
- Duration: `VIDEO_DURATION = 10`

## Architecture

Prompt → Style Extractor → [Video Gen + Music Gen + SFX Gen] → [Audio-Video Mix] → Output MP4