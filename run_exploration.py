#!/usr/bin/env python3
"""
Script to run NOOR with exploration mode.
This starts the game directly in exploration mode.
"""

import os
import sys

# Add paths
sys.path.insert(0, "src")
sys.path.insert(0, ".")

def run_exploration_mode():
    """Run NOOR game with exploration mode enabled"""
    print("🚀 Starting NOOR Exploration Mode")
    print("=" * 50)
    
    # Set environment for exploration mode
    os.environ["NOOR_MODE"] = "exploration"
    
    try:
        # Import and run the game
        from noor.game import Game
        
        # Create game instance
        game = Game()
        
        # Override state to ensure exploration mode
        game.state["level_id"] = "exploration"
        game.state["stage"] = 1
        game.state["seed"] = 42
        game.state["rng_seed"] = 42
        game.state["S"] = 100.0
        game.state["cap"] = 100.0
        game.state["clock_seconds"] = 0.0
        game.state["accessibility"] = {}
        game.state["fragments_collected"] = []
        
        print("✓ Game instance created")
        print("✓ State configured for exploration mode")
        print("✓ Starting game...")
        
        # Run the game
        game.run()
        
    except Exception as e:
        print(f"❌ Error starting exploration mode: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def run_normal_mode():
    """Run NOOR game in normal mode"""
    print("🚀 Starting NOOR Normal Mode")
    print("=" * 50)
    
    try:
        # Import and run the game
        from noor.game import Game
        
        # Create game instance
        game = Game()
        
        print("✓ Game instance created")
        print("✓ Starting game...")
        
        # Run the game
        game.run()
        
    except Exception as e:
        print(f"❌ Error starting normal mode: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    print("🎮 NOOR Game Launcher")
    print("=" * 50)
    print("Choose game mode:")
    print("1. Exploration Mode (15+ minutes)")
    print("2. Normal Mode")
    print("3. Exit")
    
    try:
        choice = input("Enter your choice (1-3): ").strip()
        
        if choice == "1":
            print("\n🔍 Starting Exploration Mode...")
            print("Features:")
            print("• 25,000 pixel map")
            print("• 179 platforms")
            print("• 95 fragments to collect")
            print("• 25 monsters to defeat")
            print("• 15 checkpoints")
            print("• 15+ minutes of gameplay")
            print("\nControls:")
            print("• ENTER/SPACE: Start normal game")
            print("• E: Start exploration mode")
            print("• ESC: Exit")
            print()
            
            success = run_exploration_mode()
            
        elif choice == "2":
            print("\n🎯 Starting Normal Mode...")
            success = run_normal_mode()
            
        elif choice == "3":
            print("👋 Goodbye!")
            sys.exit(0)
            
        else:
            print("❌ Invalid choice. Starting normal mode...")
            success = run_normal_mode()
        
        if success:
            print("🎉 Game completed successfully!")
        else:
            print("❌ Game failed to start")
            
    except KeyboardInterrupt:
        print("\n👋 Game cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)