from diffusers import StableDiffusionPipeline, StableVideoDiffusionPipeline
import torch

def generate_video(prompt, num_frames=14):
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # Generate initial image
    image_pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")
    image_pipe.to(device)
    image = image_pipe(prompt).images[0]

    # Generate video from image
    video_pipe = StableVideoDiffusionPipeline.from_pretrained("stabilityai/stable-video-diffusion-img2vid")
    video_pipe.to(device)
    video = video_pipe(image, num_frames=num_frames, num_inference_steps=25).frames

    return video  # list of PIL images