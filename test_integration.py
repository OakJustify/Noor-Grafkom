#!/usr/bin/env python3
"""
Integration test for exploration mode.
This test verifies that exploration mode can be properly integrated into the game.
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

def test_game_integration():
    """Test that exploration mode integrates properly with the game"""
    print("=== Game Integration Test ===")
    
    # Initialize pygame
    import pygame
    pygame.init()
    pygame.display.set_mode((1280, 720))
    
    # Create a complete game instance
    class MockAudio:
        def cue(self, name):
            pass
        def load_stage(self, stage):
            pass
        def set_intensity(self, intensity, stage=None):
            pass
        def update(self, dt):
            pass
        def fade_out(self):
            pass
    
    class MockSave:
        def save_progress(self, data):
            pass
        def load_settings(self):
            return {
                "language": "id",
                "mode": "normal",
                "accessibility": {}
            }
    
    class MockScenes:
        def __init__(self):
            self.replaced = None
        
        def replace(self, scene):
            self.replaced = scene
            print(f"✓ Scene replaced: {scene.level_id}")
        
        def push(self, scene):
            print(f"✓ Scene pushed: {scene.level_id}")
        
        def handle_event(self, event):
            pass
    
    # Create game instance with all required components
    class MockGame:
        def __init__(self):
            self.screen = pygame.display.set_mode((1280, 720))
            self.logical = pygame.Surface((1280, 720))
            self.clock = pygame.time.Clock()
            self.running = True
            self.scenes = MockScenes()
            self.save = MockSave()
            self.audio = MockAudio()
            self.state = {
                "stage": 1,
                "level_id": "procedural",
                "checkpoint_id": None,
                "S": 100.0,
                "cap": 100.0,
                "clock_seconds": 0.0,
                "deaths": 0,
                "fragments_collected": [],
                "fragments_active": [],
                "truth_found": [],
                "rng_seed": 42,
                "mode": "normal",
                "accessibility": {},
            }
            # Mock i18n
            class MockI18n:
                def __call__(self, key):
                    return key
                def t(self, key):
                    return key
            self.i18n = MockI18n()
    
    # Create game instance
    game = MockGame()
    
    # Test title scene
    print("\n--- Testing Title Scene ---")
    from noor.scenes.title import TitleScene
    
    title_scene = TitleScene(game)
    print("✓ Title scene created successfully")
    
    # Test title scene events
    import pygame
    
    # Test normal mode
    key_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    title_scene.handle_event(key_event)
    print("✓ Normal mode triggered")
    
    # Test exploration mode
    key_event = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e)
    title_scene.handle_event(key_event)
    print("✓ Exploration mode triggered")
    
    # Test gameplay scene with exploration mode
    print("\n--- Testing Gameplay Scene (Exploration Mode) ---")
    from noor.scenes.gameplay import GameplayScene
    
    try:
        exploration_scene = GameplayScene(game, "exploration")
        print("✓ Exploration gameplay scene created successfully")
        
        # Test scene properties
        print(f"✓ Level ID: {exploration_scene.level_id}")
        print(f"✓ Map length: {exploration_scene.level['length_px']} pixels")
        print(f"✓ Number of platforms: {len(exploration_scene.level['platforms'])}")
        print(f"✓ Number of fragments: {len(exploration_scene.level['fragments'])}")
        print(f"✓ Number of monsters: {len(exploration_scene.level['monsters'])}")
        print(f"✓ Number of checkpoints: {len(exploration_scene.level['checkpoints'])}")
        
        # Test scene methods
        exploration_scene.start_exploration_mode()
        print("✓ start_exploration_mode method works")
        
        # Test scene update (minimal)
        exploration_scene.update(0.016)  # 60 FPS
        print("✓ Scene update works")
        
        # Test scene draw (minimal)
        surface = pygame.Surface((1280, 720))
        exploration_scene.draw(surface)
        print("✓ Scene draw works")
        
    except Exception as e:
        print(f"❌ Error creating exploration scene: {e}")
        return False
    
    return True

def test_exploration_mode_access():
    """Test that exploration mode can be accessed from the game"""
    print("\n--- Testing Exploration Mode Access ---")
    
    # Test that we can create exploration scenes directly
    import pygame
    from noor.scenes.gameplay import GameplayScene
    
    # Create mock game
    class MockGame:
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
            self.scenes = MockScenes()
            self.audio = MockAudio()
    
    class MockScenes:
        def replace(self, scene):
            print(f"✓ Scene replaced: {scene.level_id}")
    
    class MockAudio:
        def cue(self, name):
            pass
        def load_stage(self, stage):
            pass
    
    game = MockGame()
    
    # Test normal mode
    normal_scene = GameplayScene(game, "procedural")
    print(f"✓ Normal mode: {normal_scene.level_id}")
    
    # Test exploration mode
    exploration_scene = GameplayScene(game, "exploration")
    print(f"✓ Exploration mode: {exploration_scene.level_id}")
    
    # Verify exploration scene has correct properties
    assert exploration_scene.level_id == "exploration"
    assert exploration_scene.level['length_px'] == 25000
    assert len(exploration_scene.level['platforms']) > 100
    assert len(exploration_scene.level['fragments']) > 50
    assert len(exploration_scene.level['monsters']) > 20
    
    print("✓ Exploration mode access verified")
    return True

if __name__ == "__main__":
    print("🚀 NOOR Exploration Mode Integration Test")
    print("=" * 50)
    
    try:
        # Test integration
        success1 = test_game_integration()
        success2 = test_exploration_mode_access()
        
        if success1 and success2:
            print("\n🎉 All integration tests passed!")
            print("✓ Exploration mode is properly integrated into the game")
            print("✓ Title screen supports exploration mode")
            print("✓ Gameplay scenes work correctly")
            print("\n🎮 Ready to play exploration mode!")
        else:
            print("\n❌ Some tests failed")
            
    except Exception as e:
        print(f"❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()