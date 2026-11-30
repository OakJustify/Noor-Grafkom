#!/usr/bin/env python3
"""
Simple script to start the exploration mode.
This creates a comprehensive exploration map designed for 15+ minutes of gameplay.
"""

import os
import sys
import pygame

# Set up dummy display for headless testing
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

# Add paths
sys.path.insert(0, "src")
sys.path.insert(0, ".")

def start_exploration():
    """Start the exploration mode"""
    print("Starting Exploration Mode...")
    print("=" * 50)
    
    # Initialize pygame
    pygame.init()
    pygame.display.set_mode((1280, 720))
    
    # Create a simple game instance
    class SimpleGame:
        def __init__(self):
            self.state = {
                "stage": 1,
                "seed": 42,
                "rng_seed": 42,
                "S": 100.0,
                "cap": 100.0,
                "clock_seconds": 0.0,
                "accessibility": {},
                "fragments_collected": []
            }
            self.scenes = SimpleScenes()
            self.audio = SimpleAudio()
    
    class SimpleScenes:
        def __init__(self):
            self.current_scene = None
        
        def replace(self, scene):
            self.current_scene = scene
            print(f"✓ Scene loaded: {scene.level_id}")
            print(f"✓ Map length: {scene.level['length_px']} pixels")
            print(f"✓ Platforms: {len(scene.level['platforms'])}")
            print(f"✓ Fragments: {len(scene.level['fragments'])}")
            print(f"✓ Monsters: {len(scene.level['monsters'])}")
            print(f"✓ Checkpoints: {len(scene.level['checkpoints'])}")
    
    class SimpleAudio:
        def cue(self, name):
            print(f"🔊 Audio cue: {name}")
        
        def load_stage(self, stage):
            print(f"🎵 Loading stage: {stage}")
    
    # Create game instance
    game = SimpleGame()
    
    # Import and create exploration scene
    from noor.scenes.gameplay import GameplayScene
    
    # Create exploration scene
    exploration_scene = GameplayScene(game, "exploration")
    
    print("\n🎮 Exploration Mode Started!")
    print("=" * 50)
    print("Map Features:")
    print(f"• Total Length: {exploration_scene.level['length_px']} pixels")
    print(f"• Platforms: {len(exploration_scene.level['platforms'])} platforms")
    print(f"• Fragments: {len(exploration_scene.level['fragments'])} collectibles")
    print(f"• Monsters: {len(exploration_scene.level['monsters'])} enemies")
    print(f"• Checkpoints: {len(exploration_scene.level['checkpoints'])} save points")
    print(f"• Props: {len(exploration_scene.level['props'])} decorative objects")
    print(f"• Exit Position: {exploration_scene.level['exits'][0]['x']} pixels")
    print(f"• Exit Destination: {exploration_scene.level['exits'][0]['to_level']}")
    
    print("\n🎯 Game Progression:")
    print("1. Start at spawn point (160, 600)")
    print("2. Explore the massive 25k pixel map")
    print("3. Collect fragments and defeat monsters")
    print("4. Use checkpoints to save progress")
    print("5. Reach the exit to trigger ending scene")
    
    print("\n🏗️ Platform Types:")
    platforms = exploration_scene.level['platforms']
    platform_types = {}
    for p in platforms:
        ptype = p.get('type', 'solid')
        platform_types[ptype] = platform_types.get(ptype, 0) + 1
    
    for ptype, count in platform_types.items():
        print(f"• {ptype}: {count} platforms")
    
    print("\n✨ Ready for 15+ minutes of exploration!")
    print("To play: Use the game engine to run the exploration_scene")
    
    return exploration_scene

if __name__ == "__main__":
    print("🚀 NOOR Exploration Mode Launcher")
    print("=" * 50)
    
    try:
        exploration_scene = start_exploration()
        print("\n🎉 Exploration mode successfully initialized!")
        print("The map is ready for extended gameplay sessions.")
    except Exception as e:
        print(f"❌ Error starting exploration mode: {e}")
        print("Make sure all required dependencies are installed.")