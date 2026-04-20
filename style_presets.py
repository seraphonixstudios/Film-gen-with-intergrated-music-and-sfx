"""
Style Presets for Film Generator
Pre-defined visual styles for quick selection
"""

STYLE_PRESETS = {
    "Cinematic": {
        "name": "Cinematic",
        "description": "Hollywood-style film look with dramatic lighting",
        "prompt_prefix": "cinematic film still, professional color grading, anamorphic lens,",
        "prompt_suffix": "dramatic lighting, shallow depth of field, film grain, 35mm",
        "mood": "epic",
        "music_style": "orchestral",
        "sfx_style": "ambient",
        "thumbnail": "🎬",
        "settings": {
            "guidance_scale": 7.5,
            "num_inference_steps": 40,
            "motion_bucket_id": 127
        }
    },
    "Noir": {
        "name": "Film Noir",
        "description": "Classic black and white noir with high contrast",
        "prompt_prefix": "film noir style, black and white, high contrast,",
        "prompt_suffix": "dramatic shadows, chiaroscuro lighting, 1940s aesthetic, grainy",
        "mood": "tense",
        "music_style": "jazz noir",
        "sfx_style": "urban",
        "thumbnail": "🌑",
        "settings": {
            "guidance_scale": 8.0,
            "num_inference_steps": 45,
            "motion_bucket_id": 100
        }
    },
    "Anime": {
        "name": "Anime",
        "description": "Japanese animation style with vibrant colors",
        "prompt_prefix": "anime style, Studio Ghibli inspired, vibrant colors,",
        "prompt_suffix": "clean lines, detailed background, soft lighting, whimsical",
        "mood": "happy",
        "music_style": "orchestral",
        "sfx_style": "nature",
        "thumbnail": "🌸",
        "settings": {
            "guidance_scale": 7.0,
            "num_inference_steps": 35,
            "motion_bucket_id": 150
        }
    },
    "Cyberpunk": {
        "name": "Cyberpunk",
        "description": "Neon-lit futuristic urban dystopia",
        "prompt_prefix": "cyberpunk style, neon lights, futuristic city,",
        "prompt_suffix": "rain reflections, holographic signs, dark atmosphere, sci-fi",
        "mood": "tense",
        "music_style": "electronic",
        "sfx_style": "futuristic",
        "thumbnail": "🌃",
        "settings": {
            "guidance_scale": 8.0,
            "num_inference_steps": 40,
            "motion_bucket_id": 150
        }
    },
    "Documentary": {
        "name": "Documentary",
        "description": "Naturalistic style for documentary films",
        "prompt_prefix": "documentary footage, natural lighting, realistic,",
        "prompt_suffix": "handheld camera feel, authentic, muted colors, observational",
        "mood": "calm",
        "music_style": "ambient",
        "sfx_style": "nature",
        "thumbnail": "🌍",
        "settings": {
            "guidance_scale": 6.5,
            "num_inference_steps": 35,
            "motion_bucket_id": 80
        }
    },
    "Fantasy": {
        "name": "Fantasy",
        "description": "Magical realms and mythical landscapes",
        "prompt_prefix": "fantasy art, magical atmosphere, ethereal lighting,",
        "prompt_suffix": "mystical creatures, enchanted forest, volumetric lighting, epic",
        "mood": "epic",
        "music_style": "orchestral",
        "sfx_style": "nature",
        "thumbnail": "🧙",
        "settings": {
            "guidance_scale": 8.5,
            "num_inference_steps": 50,
            "motion_bucket_id": 140
        }
    },
    "Sci-Fi": {
        "name": "Science Fiction",
        "description": "Futuristic space exploration and technology",
        "prompt_prefix": "sci-fi concept art, futuristic technology, space,",
        "prompt_suffix": "advanced civilization, sleek design, atmospheric lighting",
        "mood": "epic",
        "music_style": "electronic",
        "sfx_style": "futuristic",
        "thumbnail": "🚀",
        "settings": {
            "guidance_scale": 7.5,
            "num_inference_steps": 40,
            "motion_bucket_id": 130
        }
    },
    "Vaporwave": {
        "name": "Vaporwave",
        "description": "Retro-futuristic 80s aesthetic",
        "prompt_prefix": "vaporwave aesthetic, retro 80s, pastel colors,",
        "prompt_suffix": "palm trees, sunset, grid patterns, glitch art, nostalgic",
        "mood": "calm",
        "music_style": "synthwave",
        "sfx_style": "electronic",
        "thumbnail": "🌴",
        "settings": {
            "guidance_scale": 7.0,
            "num_inference_steps": 35,
            "motion_bucket_id": 100
        }
    },
    "Horror": {
        "name": "Horror",
        "description": "Dark and terrifying atmosphere",
        "prompt_prefix": "horror scene, dark atmosphere, terrifying,",
        "prompt_suffix": "low key lighting, shadows, ominous, cinematic horror",
        "mood": "tense",
        "music_style": "ambient",
        "sfx_style": "ambient",
        "thumbnail": "👻",
        "settings": {
            "guidance_scale": 8.5,
            "num_inference_steps": 45,
            "motion_bucket_id": 90
        }
    },
    "Romantic": {
        "name": "Romantic",
        "description": "Soft, dreamy, and emotional scenes",
        "prompt_prefix": "romantic scene, soft lighting, dreamy atmosphere,",
        "prompt_suffix": "golden hour, warm colors, intimate, emotional",
        "mood": "happy",
        "music_style": "piano",
        "sfx_style": "nature",
        "thumbnail": "💕",
        "settings": {
            "guidance_scale": 7.0,
            "num_inference_steps": 35,
            "motion_bucket_id": 110
        }
    }
}


def get_preset_by_name(name: str) -> dict:
    """Get a style preset by name"""
    return STYLE_PRESETS.get(name, STYLE_PRESETS["Cinematic"])


def get_preset_names() -> list:
    """Get list of all preset names"""
    return list(STYLE_PRESETS.keys())


def apply_preset(prompt: str, preset_name: str) -> str:
    """Apply a style preset to a prompt"""
    preset = get_preset_by_name(preset_name)
    full_prompt = f"{preset['prompt_prefix']} {prompt}, {preset['prompt_suffix']}"
    return full_prompt
