# NOOR Exploration Mode

## Overview

The Exploration Mode is a comprehensive game mode designed for extended gameplay sessions (15+ minutes). It features a massive procedurally generated map with diverse challenges, collectibles, and progression systems.

## Features

### 🗺️ Massive Map
- **Total Length**: 25,000 pixels (approximately 15-20 minutes of gameplay)
- **Multi-layered Platform Design**: 8 layers with increasing difficulty
- **Diverse Platform Types**:
  - Solid platforms (105)
  - Cracked platforms (24) - break after landing
  - Moving platforms (32) - dynamic navigation challenges
  - Bouncy platforms (18) - spring mechanics

### 🎮 Gameplay Elements
- **Fragments**: 100 collectibles scattered throughout the map
- **Monsters**: 25 enemies including:
  - Regular monsters (M1, M2, M3 types)
  - Boss monsters at climbing checkpoints
- **Checkpoints**: 15 save points at strategic locations
- **Props**: 30 decorative objects for environmental detail

### 🏗️ Challenge Sections
1. **Climbing Sections**: 5 vertical climbing challenges with boss monsters
2. **Puzzle Sections**: 3 bouncing platform sequences with collectible rewards
3. **Combat Zones**: Areas with higher monster density
4. **Exploration Zones**: Open areas with fragment hunting opportunities

## How to Use

### Starting Exploration Mode

```python
from noor.scenes.gameplay import GameplayScene

# Create game instance (simplified example)
game = Game()  # Your actual game instance

# Start exploration mode
exploration_scene = GameplayScene(game, "exploration")
```

### Alternative Method

```python
# From within the game
game.scenes.replace(GameplayScene(game, "exploration"))
```

## Map Progression

### Starting Point
- **Spawn Location**: (160, 600)
- **Initial Sanity**: 100.0
- **Stage**: 1

### Progression Flow
1. **Start** at spawn point
2. **Explore** the multi-layered platforms
3. **Collect** fragments and defeat monsters
4. **Use** checkpoints to save progress
5. **Complete** climbing challenges
6. **Solve** platform puzzles
7. **Reach** the final exit at position 24,500 pixels
8. **Trigger** ending scene

### Platform Types and Mechanics

#### Solid Platforms
- Standard platforms for basic navigation
- Stable and reliable

#### Cracked Platforms
- Break after player lands on them
- Require careful timing and planning
- Add challenge to platforming sections

#### Moving Platforms
- Move horizontally within a range
- Require timing and prediction
- Create dynamic navigation challenges

#### Bouncy Platforms
- Launch player upward when landed on
- Used in puzzle sequences
- Enable vertical navigation

### Monster Placement

#### Regular Monsters
- Scattered throughout the map
- Different types (M1, M2, M3) with varying behaviors
- Create combat challenges during exploration

#### Boss Monsters
- Located at the top of climbing sections
- More powerful enemies
- Mark significant progress points

### Fragment Distribution

#### Strategic Placement
- Regular fragments scattered across all platforms
- Puzzle fragments in bouncing platform sections
- Climbing fragments at the top of vertical challenges

#### Collection Mechanics
- Fragments restore sanity when collected
- Multiple fragments per platform in some areas
- Challenging to reach fragments on moving/bouncy platforms

## Technical Details

### Map Generation
- Uses `_generate_exploration_map()` function
- Procedurally generates platforms, monsters, and collectibles
- Ensures balanced difficulty progression
- Creates logical connectivity between platform layers

### Exit System
- Exit positioned at 24,500 pixels (near the end of the map)
- Triggers ending scene when reached
- Properly configured with `to_level: None`

### Performance Considerations
- Optimized for 60 FPS gameplay
- Efficient collision detection
- Balanced entity count for smooth performance

## File Structure

```
noor/scenes/gameplay.py
├── _generate_exploration_map()    # Main map generation function
├── GameplayScene.__init__()        # Scene initialization with exploration support
├── _go_to_level()                  # Level transition system
└── start_exploration_mode()        # Helper method

test_exploration.py               # Test script for exploration mode
start_exploration.py              # Launcher script
EXPLORATION_MODE.md               # This documentation
```

## Testing

### Running Tests
```bash
# Test map generation
python test_exploration.py

# Start exploration mode
python start_exploration.py
```

### Test Coverage
- Map generation statistics
- Platform variety verification
- Fragment and monster placement
- Exit system functionality
- Scene initialization

## Customization

### Modifying Map Length
Edit the `_generate_exploration_map()` function:
```python
total_length = 25000  # Change this value for longer/shorter maps
```

### Adjusting Difficulty
Modify parameters in the generation function:
- `monster_count`: Number of enemies
- `fragment_count`: Number of collectibles
- `checkpoint_count`: Number of save points
- Platform density and distribution

### Adding New Platform Types
1. Define new platform type in generation
2. Add corresponding platform class
3. Update platform type detection in scene initialization

## Troubleshooting

### Common Issues
- **Scene not loading**: Ensure all required game state keys are present
- **Missing platforms**: Check platform generation logic
- **Exit not working**: Verify exit configuration in level data

### Debug Mode
Add debug logging to track generation:
```python
print(f"Generated {len(platforms)} platforms")
print(f"Generated {len(fragments)} fragments")
```

## Future Enhancements

### Planned Features
- Dynamic weather systems
- Day/night cycles
- Additional platform types
- Power-up system
- Multiplayer support

### Performance Optimizations
- LOD (Level of Detail) system
- Culling for off-screen entities
- Optimized collision detection
- Streaming for very large maps

---

**Note**: This exploration mode is designed for players who enjoy extended gameplay sessions and challenging platforming mechanics. The map provides a comprehensive experience with multiple progression paths and plenty of content to discover.