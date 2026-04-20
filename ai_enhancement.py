# AI Enhancement Module for Film Generator
# Integrates with multi-provider AI for enhanced prompts

import sys
import os

# Add ai-providers to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'ai-providers'))

try:
    from ai_providers import get_ai_manager
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("AI providers not available. Install requirements from ai-providers/")


def check_ai_status():
    if not AI_AVAILABLE:
        return {"available": False, "message": "AI not installed"}
    
    try:
        manager = get_ai_manager()
        providers = manager.get_available_providers('chat')
        return {
            "available": len(providers) > 0,
            "providers": providers
        }
    except Exception as e:
        return {"available": False, "message": str(e)}


def enhance_prompt(prompt, style="cinematic"):
    if not AI_AVAILABLE:
        return prompt
    
    try:
        manager = get_ai_manager()
        providers = manager.get_available_providers('chat')
        
        if not providers:
            return prompt
        
        messages = [
            {
                "role": "system",
                "content": "You are a film director. Enhance prompts for AI video generation. Return only the enhanced prompt."
            },
            {
                "role": "user",
                "content": f"Enhance this {style} prompt: {prompt}"
            }
        ]
        
        result = manager.chat_completion(messages, max_tokens=200)
        enhanced = result.get('content', prompt).strip()
        return enhanced if enhanced else prompt
        
    except Exception as e:
        print(f"AI enhancement failed: {e}")
        return prompt


def generate_script(prompt, num_scenes=3):
    if not AI_AVAILABLE:
        return [{"scene": 1, "description": prompt}]
    
    try:
        manager = get_ai_manager()
        providers = manager.get_available_providers('chat')
        
        if not providers:
            return [{"scene": 1, "description": prompt}]
        
        messages = [
            {
                "role": "system",
                "content": f"Create a {num_scenes}-scene script. Return JSON array with scene, description, mood."
            },
            {
                "role": "user",
                "content": f"Script for: {prompt}"
            }
        ]
        
        result = manager.chat_completion(messages, max_tokens=600)
        return result.get('content', prompt)
        
    except Exception as e:
        print(f"Script generation failed: {e}")
        return [{"scene": 1, "description": prompt}]
