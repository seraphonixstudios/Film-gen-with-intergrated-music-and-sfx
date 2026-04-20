import moviepy.editor as mpe
import os

def integrate(video_frames, music_file, sfx_file, output_file):
    # video_frames: list of PIL images
    # Assume each frame is 0.5s for 14 frames = 7s video
    fps = 2  # 14 frames / 7s
    duration_per_frame = 1 / fps

    clips = [mpe.ImageClip(frame).set_duration(duration_per_frame) for frame in video_frames]
    video = mpe.concatenate_videoclips(clips, method="compose")

    # Load audio
    music = mpe.AudioFileClip(music_file).set_duration(video.duration)
    sfx = mpe.AudioFileClip(sfx_file).set_duration(video.duration)

    # Mix audio (simple overlay)
    audio = mpe.CompositeAudioClip([music, sfx])

    # Set audio to video
    final = video.set_audio(audio)
    final.write_videofile(output_file, fps=fps, codec="libx264", audio_codec="aac")

    # Clean up temp files
    os.remove(music_file)
    os.remove(sfx_file)