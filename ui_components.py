
# UI Components Module
import gradio as gr


def create_header():
    with gr.Row():
        gr.Markdown("# Film Gen Pro")
        gr.Markdown("*Professional AI Film Generation Studio*")


def create_style_gallery():
    from style_presets import STYLE_PRESETS
    
    choices = []
    for name, preset in STYLE_PRESETS.items():
        choices.append(f"{preset['thumbnail']} {name}: {preset['description']}")
    
    return gr.Dropdown(
        choices=choices,
        label="Style Preset",
        value=choices[0] if choices else None
    )


def create_template_selector():
    from templates import TEMPLATES
    
    choices = []
    for name, template in TEMPLATES.items():
        choices.append(f"{template['thumbnail']} {name} ({template['category']})")
    
    return gr.Dropdown(
        choices=choices,
        label="Template",
        value=None
    )
