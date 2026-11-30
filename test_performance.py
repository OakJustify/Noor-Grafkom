#!/usr/bin/env python3
"""
Performance test for the game with all platform types.
"""

import os
import sys
import pygame
import time

# Set up dummy display for headless testing
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

# Add paths
sys.path.insert(0, "src")
sys.path.insert(0, ".")

def test_performance():
    """Test game performance with all platform types"""
    print("=== Performance Test ===")
    
    # Initialize pygame
    pygame.init()
    pygame.display.set_mode((1280, 720))
    
    # Import game components
    from tests.test_gameplay import FakeGame
    from noor.scenes.gameplay import GameplayScene
    
    # Create game scene
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    
    # Test performance over 300 frames (5 seconds at 60 FPS)
    start_time = time.time()
    frames = 300
    
    for i in range(frames):
        scene.update(1/60)
        if i % 60 == 0:
            print(f"  Frame {i+1}/{frames}")
    
    end_time = time.time()
    actual_time = end_time - start_time
    fps = frames / actual_time
    
    print(f"\nPerformance Results:")
    print(f"  Simulated frames: {frames}")
    print(f"  Actual time: {actual_time:.2f} seconds")
    print(f"  Average FPS: {fps:.1f}")
    
    # Test rendering performance
    print(f"\nTesting rendering performance...")
    start_time = time.time()
    
    surface = pygame.Surface((1280, 720))
    for i in range(60):  # Test 60 frames of rendering
        scene.draw(surface)
    
    render_time = time.time() - start_time
    render_fps = 60 / render_time
    
    print(f"  Render time for 60 frames: {render_time:.2f} seconds")
    print(f"  Render FPS: {render_fps:.1f}")
    
    # Memory usage check (basic)
    import gc
    gc.collect()
    print(f"  Memory check: Garbage collection completed")
    
    return fps >= 55 and render_fps >= 55  # Should be close to 60 FPS

if __name__ == "__main__":
    success = test_performance()
    print(f"\nPerformance test {'PASSED' if success else 'FAILED'}")
    sys.exit(0 if success else 1)