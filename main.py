import argparse
import os
from video_gen import generate_video
from music_gen import generate_music
from sfx_gen import generate_sfx
from integrator import integrate

def main():
    parser = argparse.ArgumentParser(description="Generate a film with video, music, and SFX")
    parser.add_argument("--prompt", type=str, required=True, help="Text prompt for the film")
    parser.add_argument("--output", type=str, default="film.mp4", help="Output video file")
    parser.add_argument("--music_prompt", type=str, default=None, help="Specific prompt for music")
    parser.add_argument("--sfx_prompt", type=str, default=None, help="Specific prompt for SFX")
    args = parser.parse_args()

    # Set prompts
    video_prompt = args.prompt
    music_prompt = args.music_prompt or f"background music for {args.prompt}"
    sfx_prompt = args.sfx_prompt or f"sound effects for {args.prompt}"

    print("Generating video...")
    video_frames = generate_video(video_prompt)

    print("Generating music...")
    music_file = generate_music(music_prompt)

    print("Generating SFX...")
    sfx_file = generate_sfx(sfx_prompt)

    print("Integrating...")
    integrate(video_frames, music_file, sfx_file, args.output)

    print(f"Film generated: {args.output}")

if __name__ == "__main__":
    main()