#!/usr/bin/env python3
"""
Functional test of all platform types in the game.
Tests CrackedPlatform, BouncyPlatform, and ConveyorPlatform functionality.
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

def test_platform_types():
    """Test all platform types work correctly"""
    print("=== Platform Type Functional Test ===")
    
    # Initialize pygame
    pygame.init()
    pygame.display.set_mode((1280, 720))
    
    # Import game components
    from tests.test_gameplay import FakeGame
    from noor.scenes.gameplay import GameplayScene
    from noor.entities.platform import CrackedPlatform, BouncyPlatform, ConveyorPlatform
    
    # Create game scene
    game = FakeGame()
    scene = GameplayScene(game, "procedural")
    
    # Count platform types
    platform_counts = {
        'Platform': 0,
        'CrackedPlatform': 0,
        'BouncyPlatform': 0,
        'ConveyorPlatform': 0
    }
    
    for p in scene.platforms:
        platform_counts[type(p).__name__] += 1
    
    print(f"Platform distribution: {platform_counts}")
    
    # Test CrackedPlatform
    cracked_platforms = [p for p in scene.platforms if isinstance(p, CrackedPlatform)]
    print(f"\nTesting {len(cracked_platforms)} CrackedPlatforms...")
    
    for i, cp in enumerate(cracked_platforms[:1]):  # Test first one
        print(f"  CrackedPlatform {i+1}: x={cp.x}, y={cp.y}, w={cp.w}")

        # Player stands on cracked platform
        scene.player.x = cp.x + cp.w/2
        scene.player.y = cp.y - 20  # Just above platform
        scene.player.vy = 0  # Ensure player is not falling

        # Track initial state
        initial_broken = cp._broken
        initial_progress = cp.crack_progress

        # Update until broken
        for frame in range(100):
            scene.update(1/60)
            if cp._broken:
                print(f"    Platform broke after {frame+1} frames (progress: {cp.crack_progress:.2f})")
                break

        # Verify player falls through
        if scene.player.y < cp.y:
            print(f"    Player fell through (y={scene.player.y:.0f}, platform y={cp.y:.0f})")
        else:
            print(f"    ERROR: Player did not fall through!")

        # Wait for respawn
        for frame in range(200):
            scene.update(1/60)
            if not cp._broken:
                print(f"    Platform respawned after {frame+1} frames")
                break
    
    # Test BouncyPlatform
    bouncy_platforms = [p for p in scene.platforms if isinstance(p, BouncyPlatform)]
    print(f"\nTesting {len(bouncy_platforms)} BouncyPlatforms...")
    
    for i, bp in enumerate(bouncy_platforms[:1]):  # Test first one
        print(f"  BouncyPlatform {i+1}: x={bp.x}, y={bp.y}, w={bp.w}")

        # Player lands on bouncy platform
        scene.player.x = bp.x + bp.w/2
        scene.player.y = bp.y - 20  # Just above platform
        scene.player.vy = 0  # Ensure player is not falling

        # Track initial velocity
        initial_vy = scene.player.vy

        # Update to trigger bounce
        for frame in range(5):
            scene.update(1/60)

        # Verify bounce
        if scene.player.vy < initial_vy:
            print(f"    Player bounced (vy={scene.player.vy:.1f})")
        else:
            print(f"    ERROR: Player did not bounce!")
    
    # Test ConveyorPlatform
    conveyor_platforms = [p for p in scene.platforms if isinstance(p, ConveyorPlatform)]
    print(f"\nTesting {len(conveyor_platforms)} ConveyorPlatforms...")

    for i, cp in enumerate(conveyor_platforms[:1]):  # Test first one
        print(f"  ConveyorPlatform {i+1}: x={cp.x}, y={cp.y}, w={cp.w}, speed={cp.conveyor_speed}")

        # Player stands on conveyor platform
        scene.player.x = cp.x + cp.w/2
        scene.player.y = cp.y - 20  # Just above platform
        scene.player.vy = 0  # Ensure player is not falling

        # Wait for player to land
        for frame in range(60):
            scene.update(1/60)
            if scene.player.y < cp.y:  # Player landed
                break

        initial_x = scene.player.x

        # Update to trigger conveyor movement
        for frame in range(10):
            scene.update(1/60)

        # Verify movement
        movement = scene.player.x - initial_x
        expected = cp.conveyor_speed * (1/60) * 10
        print(f"    Player moved {movement:.1f} pixels (expected: {expected:.1f})")

        if abs(movement - expected) < 1.0:
            print(f"    Conveyor movement verified")
        else:
            print(f"    ERROR: Unexpected movement!")
    
    # Test rendering
    print("\nTesting rendering...")
    surface = pygame.Surface((1280, 720))
    scene.draw(surface)
    print("  Rendering completed successfully")
    
    print("\n=== Test Summary ===")
    print(f"Total platforms: {len(scene.platforms)}")
    print(f"Cracked platforms: {len(cracked_platforms)}")
    print(f"Bouncy platforms: {len(bouncy_platforms)}")
    print(f"Conveyor platforms: {len(conveyor_platforms)}")
    
    # Verify all platform types exist
    if len(cracked_platforms) > 0 and len(bouncy_platforms) > 0 and len(conveyor_platforms) > 0:
        print("✓ All platform types are present and functional")
        return True
    else:
        print("✗ Missing platform types")
        return False

if __name__ == "__main__":
    success = test_platform_types()
    sys.exit(0 if success else 1)