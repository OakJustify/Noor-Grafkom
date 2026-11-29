import pygame
import os
from PIL import Image
import numpy as np

# Simulate the asset structure
# We have assets/layer-2/floating-soil-island/{top,middle,bottom}/*.png
# The game expects them to be in assets/layer-2/export/terrain/
# I will copy them there, naming them appropriately for the game to find.

os.makedirs("assets/layer-2/export/terrain", exist_ok=True)

# Copy and rename for the game
# The game expects l2_terrain_soil_island_{variant}.png
# I will make a composite "l2_terrain_soil_island_full_{v}.png" for testing, 
# or just copy them.
# The user wants to see if we can use the 3 pieces to form an island.

# Let's just create a composite image for each variant to test
variants = ["classic", "plateau", "terraced", "rounded", "rugged", "hilly"]
# Map them to middle/bottom variants
middle_vars = ["straight", "barrel", "waisted", "curved", "stepped", "cracked"]
bottom_vars = ["classic", "blunt", "split", "spike", "chunk", "stalactite"]

for i in range(len(variants)):
    v_top = variants[i]
    v_mid = middle_vars[i]
    v_bot = bottom_vars[i]
    
    top = Image.open(f"assets/layer-2/floating-soil-island/top/island_top_{v_top}.png")
    mid = Image.open(f"assets/layer-2/floating-soil-island/middle/island_middle_{v_mid}.png")
    bot = Image.open(f"assets/layer-2/floating-soil-island/bottom/island_bottom_{v_bot}.png")
    
    # Composite: Top (210h) + Mid (130h) + Bot (270h) = 610h
    comp = Image.new("RGBA", (640, 610), (0,0,0,0))
    comp.paste(top, (0, 0))
    comp.paste(mid, (0, 210))
    comp.paste(bot, (0, 340))
    
    comp.save(f"assets/layer-2/export/terrain/l2_terrain_soil_island_{variants[i]}.png")

print("Created composite islands for testing.")
