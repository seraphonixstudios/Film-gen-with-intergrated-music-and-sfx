
# Template Library for Film Generator
# Pre-built templates for common video types

TEMPLATES = {
    'Product Showcase': {
        'name': 'Product Showcase',
        'description': 'Highlight a product with professional shots',
        'category': 'Commercial',
        'scenes': [
            {'scene_number': 1, 'description': 'Wide establishing shot of product in beautiful setting', 'duration': 3, 'style': 'Cinematic'},
            {'scene_number': 2, 'description': 'Close-up detail shots showing product features', 'duration': 4, 'style': 'Cinematic'},
            {'scene_number': 3, 'description': 'Product in use, showing benefits', 'duration': 5, 'style': 'Cinematic'},
            {'scene_number': 4, 'description': 'Hero shot with branding', 'duration': 3, 'style': 'Cinematic'}
        ],
        'music': 'upbeat corporate',
        'sfx': 'subtle ambient',
        'thumbnail': 'Box'
    },
    'Music Video': {
        'name': 'Music Video',
        'description': 'Dynamic visuals synchronized to music',
        'category': 'Entertainment',
        'scenes': [
            {'scene_number': 1, 'description': 'Artist performing with dramatic lighting', 'duration': 5, 'style': 'Cinematic'},
            {'scene_number': 2, 'description': 'Abstract visual effects and colors', 'duration': 5, 'style': 'Vaporwave'},
            {'scene_number': 3, 'description': 'Crowd and atmosphere shots', 'duration': 5, 'style': 'Cinematic'}
        ],
        'music': 'custom',
        'sfx': 'electronic',
        'thumbnail': 'Note'
    },
    'Nature Documentary': {
        'name': 'Nature Documentary',
        'description': 'Beautiful nature cinematography',
        'category': 'Documentary',
        'scenes': [
            {'scene_number': 1, 'description': 'Wide landscape establishing shot', 'duration': 5, 'style': 'Documentary'},
            {'scene_number': 2, 'description': 'Wildlife close-up behavior', 'duration': 6, 'style': 'Documentary'},
            {'scene_number': 3, 'description': 'Environmental details and textures', 'duration': 4, 'style': 'Documentary'}
        ],
        'music': 'ambient nature',
        'sfx': 'nature ambient',
        'thumbnail': 'Lion'
    },
    'Travel Vlog': {
        'name': 'Travel Vlog',
        'description': 'Adventure and exploration content',
        'category': 'Vlog',
        'scenes': [
            {'scene_number': 1, 'description': 'Arrival at destination, establishing shots', 'duration': 3, 'style': 'Cinematic'},
            {'scene_number': 2, 'description': 'Local culture and people', 'duration': 4, 'style': 'Documentary'},
            {'scene_number': 3, 'description': 'Activities and experiences', 'duration': 5, 'style': 'Cinematic'}
        ],
        'music': 'upbeat travel',
        'sfx': 'urban ambient',
        'thumbnail': 'Plane'
    },
    'Horror Short': {
        'name': 'Horror Short',
        'description': 'Spooky and atmospheric horror film',
        'category': 'Narrative',
        'scenes': [
            {'scene_number': 1, 'description': 'Dark establishing shot, building tension', 'duration': 4, 'style': 'Horror'},
            {'scene_number': 2, 'description': 'First sign of danger, quick cuts', 'duration': 3, 'style': 'Horror'},
            {'scene_number': 3, 'description': 'Climax confrontation', 'duration': 4, 'style': 'Horror'},
            {'scene_number': 4, 'description': 'Final scare and ending', 'duration': 3, 'style': 'Horror'}
        ],
        'music': 'tense ambient',
        'sfx': 'horror',
        'thumbnail': 'Ghost'
    },
    'Romantic Story': {
        'name': 'Romantic Story',
        'description': 'Love story with emotional depth',
        'category': 'Narrative',
        'scenes': [
            {'scene_number': 1, 'description': 'Couple meeting, soft focus', 'duration': 4, 'style': 'Romantic'},
            {'scene_number': 2, 'description': 'Building relationship montage', 'duration': 6, 'style': 'Romantic'},
            {'scene_number': 3, 'description': 'Emotional climax, sunset scene', 'duration': 4, 'style': 'Romantic'}
        ],
        'music': 'romantic piano',
        'sfx': 'gentle nature',
        'thumbnail': 'Heart'
    },
    'Sci-Fi Trailer': {
        'name': 'Sci-Fi Trailer',
        'description': 'Epic science fiction preview',
        'category': 'Trailer',
        'scenes': [
            {'scene_number': 1, 'description': 'Space establishing shot, vast scale', 'duration': 3, 'style': 'Sci-Fi'},
            {'scene_number': 2, 'description': 'Futuristic city or technology', 'duration': 3, 'style': 'Sci-Fi'},
            {'scene_number': 3, 'description': 'Action sequence or conflict', 'duration': 4, 'style': 'Sci-Fi'},
            {'scene_number': 4, 'description': 'Epic final shot with title', 'duration': 4, 'style': 'Sci-Fi'}
        ],
        'music': 'epic orchestral',
        'sfx': 'futuristic',
        'thumbnail': 'Rocket'
    },
    'Minimalist': {
        'name': 'Minimalist',
        'description': 'Clean and simple visual style',
        'category': 'Art',
        'scenes': [
            {'scene_number': 1, 'description': 'Simple geometric composition', 'duration': 5, 'style': 'Cinematic'},
            {'scene_number': 2, 'description': 'Slow movement and transformation', 'duration': 5, 'style': 'Cinematic'},
            {'scene_number': 3, 'description': 'Final composition resolution', 'duration': 5, 'style': 'Cinematic'}
        ],
        'music': 'minimal ambient',
        'sfx': 'subtle',
        'thumbnail': 'Square'
    }
}


def get_template_by_name(name):
    return TEMPLATES.get(name, None)


def get_template_names():
    return list(TEMPLATES.keys())


def get_templates_by_category(category):
    return [t for t in TEMPLATES.values() if t['category'] == category]


def get_template_categories():
    return list(set(t['category'] for t in TEMPLATES.values()))
