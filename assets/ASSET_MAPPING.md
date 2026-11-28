# Full Asset Mapping — Floating Islands Theme
**All 5 Layers** mapped dari asset list Anda

---

## 📊 Quick Overview

| Layer | Folder | Asset Count | Priority |
|-------|--------|-------------|----------|
| 1 | `layer-1/` | ~8 | Medium (FX) |
| 2 | `layer-2/` | **~45** | **HIGH** (core gameplay) |
| 3 | `layer-3/` | ~15 | HIGH (player) |
| 4 | `layer-4/` | ~25 | Medium (atmosphere) |
| 5 | `layer-5/` | ~12 | Low (distant) |
| **Total** | | **~105** | |

---

## 🗂️ Mapping Detail

### LAYER 1 — Foreground (Menutupi Player)
*Particle, projectile, floating UI, screen effects*

| Your Asset | Layer 1 Asset ID | Type | Notes |
|------------|------------------|------|-------|
| Floating Particles (Atmosphere) | `l1_particle_float_dust` | Particle | Ambient dust motes |
| Star Particles (Atmosphere) | `l1_particle_star_glimmer` | Particle | Twinkling stars near camera |
| Wind Trails (Atmosphere) | `l1_particle_wind_trail` | Particle | Wind streak lines |
| Light Rays (Atmosphere) | `l1_effect_light_ray` | Screen Effect | God rays, volumetric light |
| — | `l1_projectile_*` | Projectile | Enemy/projectile (gameplay) |
| — | `l1_ui_damage_popup` | UI Floating | Damage numbers |
| — | `l1_ui_item_popup` | UI Floating | Item pickup text |
| — | `l1_vignette_sanity` | Screen Effect | Sanity vignette overlay |

---

### LAYER 2 — Interactive / Solid (Collision + Trigger)
**SEE: `ASSET_CHECKLIST.md` untuk detail lengkap 45 asset**

| Your Category | Your Asset | Layer 2 Mapping |
|---------------|------------|-----------------|
| **Terrain** | Floating Soil Islands | `l2_terrain_soil_island` (Solid ground) |
| | Broken Island Edges | `l2_terrain_broken_edge` (Solid edge) |
| | Floating Stone Platforms | `l2_terrain_stone_platform` (One-way platform) |
| | Jagged Rocks | `l2_terrain_jagged_rock` (Solid obstacle) |
| | Hanging Cliffs | `l2_terrain_hanging_cliff` (Climbable wall) |
| | Suspended Pebbles | `l2_terrain_suspended_pebble` (Small stepping stone) |
| | Cracked Ground | `l2_terrain_cracked_ground` (Tile variant) |
| **Structures** | Floating Ruins | `l2_struct_floating_ruin` (Climbable cover) |
| | Broken Pillars | `l2_struct_broken_pillar` (Wall jump) |
| | Ancient Arches | `l2_struct_ancient_arch` (Trigger gate) |
| | Floating Staircases | `l2_struct_floating_stair` (Climbable steps) |
| | Broken Bridges | `l2_struct_broken_bridge` (Gap crossing) |
| | Suspended Platforms | `l2_struct_suspended_platform` (Moving platform) |
| **Vegetation** | Hanging Vines | `l2_veg_hanging_vine` (Climbable trigger) |
| | Hanging Roots | `l2_veg_hanging_root` (Climbable trigger) |
| | Glowing Plants | `l2_veg_glowing_plant` (Light + sanity pickup) |
| **Environmental** | Floating Rocks (Large) | `l2_env_floating_rock` (Physics dynamic) |
| | Hanging Lanterns | `l2_env_hanging_lantern` (Light toggle) |
| | Floating Clocks | `l2_env_floating_clock` (Puzzle) |
| | Floating Books | `l2_env_floating_book` (Collectible) |
| | Broken Statues | `l2_env_broken_statue` (Cover/climb) |
| **Hazards** | (New) Spikes, Void Pool, Debris | `l2_hazard_*` (Damage triggers) |
| **Collectibles** | (New) Fragments, Orbs, Keys | `l2_collect_*` (Pickups) |

---

### LAYER 3 — Player Character
*Player sprites, animations, equipment, sanity overlay*

| Asset ID | Description | Frames |
|----------|-------------|--------|
| `l3_player_noor_atlas` | Main atlas (idle/walk/run/jump/glide/attack/dash/hurt/death) | ~52 |
| `l3_player_blink` | Blink overlay (2 frames) | 2 |
| `l3_player_hurt_flash` | Hurt flash (white silhouette) | 1 |
| `l3_player_sanity_overlay_s1` | Fractured glitch overlay | Shader/4 frames |
| `l3_player_sanity_overlay_s2` | Labyrinth distortion | Shader/8 frames |
| `l3_player_sanity_overlay_s3` | End void silhouette | Shader |
| `l3_player_shadow_blob` | Blob shadow (scales by height) | 1 |
| `l3_equip_weapon` | Weapon sprite (attached to hand socket) | 4–8 |
| `l3_equip_artifact_glow` | Artifact glow (back socket) | 4 loop |
| `l3_player_sockets` | Socket positions (JSON) | — |
| `l3_player_hitboxes` | Hitboxes per animation (JSON) | — |

---

### LAYER 4 — Background / Environment (Dekorasi, Parallax 0.3–0.8)
*No collision, sanity reactive, Y-sort*

| Your Category | Your Asset | Layer 4 Asset ID | Scroll | Sanity Variants |
|---------------|------------|------------------|--------|-----------------|
| **Vegetation** | Floating Grass | `l4_veg_floating_grass` | 0.6 | 4 |
| | Small Trees | `l4_veg_small_tree` | 0.5 | 4 |
| | Floating Flowers | `l4_veg_floating_flower` | 0.7 | 4 |
| | Glowing Plants (decor) | `l4_veg_glowing_plant_decor` | 0.5 | 4 |
| | Hanging Vines (decor) | `l4_veg_hanging_vine_decor` | 0.6 | 4 |
| | Hanging Roots (decor) | `l4_veg_hanging_root_decor` | 0.6 | 4 |
| **Structures** | Floating Ruins (bg) | `l4_struct_floating_ruin_bg` | 0.4 | 4 |
| | Broken Pillars (bg) | `l4_struct_broken_pillar_bg` | 0.4 | 4 |
| | Ancient Arches (bg) | `l4_struct_ancient_arch_bg` | 0.5 | 4 |
| | Floating Staircases (bg) | `l4_struct_floating_stair_bg` | 0.5 | 4 |
| | Broken Bridges (bg) | `l4_struct_broken_bridge_bg` | 0.5 | 4 |
| | Suspended Platforms (bg) | `l4_struct_suspended_platform_bg` | 0.5 | 4 |
| **Environmental** | Floating Rocks (small) | `l4_env_floating_rock_small` | 0.7 | 4 |
| | Floating Clocks | `l4_env_floating_clock` | 0.6 | 4 |
| | Floating Books | `l4_env_floating_book` | 0.6 | 4 |
| | Broken Statues (bg) | `l4_env_broken_statue_bg` | 0.5 | 4 |
| **Atmosphere** | Floating Clouds | `l4_atmo_floating_cloud` | 0.6 | 4 |
| | Atmospheric Fog | `l4_atmo_fog_layer` | 0.5 | Shader |
| | Light Rays (bg) | `l4_atmo_light_ray_bg` | 0.4 | 4 |

> **Note**: Asset yang sama nama tapi beda layer = beda file. Layer 2 = interactive (collision), Layer 4 = visual only (parallax, Y-sort).

---

### LAYER 5 — Far Background / Parallax (Paling Belakang, Parallax 0.0–0.3)
*Sky, distant terrain, shader-based, infinite loop*

| Your Category | Your Asset | Layer 5 Asset ID | Type | Scroll |
|---------------|------------|------------------|------|--------|
| **Background** | Dreamlike Sky | `l5_sky_dreamlike` | Shader (gradient) | 0.0 |
| | Distant Floating Islands | `l5_terrain_distant_islands` | Sprite Loop | 0.1 |
| | Abstract Mountains | `l5_terrain_abstract_mountains` | Sprite Loop | 0.12 |
| | Large Floating Rocks | `l5_terrain_large_rocks` | Sprite Loop | 0.15 |
| | Distant Ruins | `l5_struct_distant_ruins` | Sprite Loop | 0.18 |
| **Atmosphere** | Floating Clouds (far) | `l5_atmo_clouds_far` | Sprite Loop / Shader | 0.08 |
| | Atmospheric Fog (far) | `l5_atmo_fog_far` | Shader | 0.1 |
| | Star Particles | `l5_atmo_starfield` | Shader | 0.02 |
| | Wind Trails (far) | `l5_atmo_wind_streak` | Shader | 0.05 |
| | Light Rays (far) | `l5_atmo_light_ray_far` | Shader | 0.0 |
| **Celestial** | Sun/Moon | `l5_celestial_sun_moon` | Sprite | 0.05 |
| | Void Horizon (stage 3) | `l5_void_horizon` | Shader | 0.0 |

---

## 🔄 Asset Sharing Strategy (DRY)

| Asset | Layer 2 (Interactive) | Layer 4 (Background) | Layer 5 (Far) |
|-------|----------------------|---------------------|---------------|
| **Floating Ruins** | Full collision, climbable | Same art, no collision, parallax 0.4 | Silhouette only, parallax 0.18 |
| **Broken Pillars** | Wall jump, cover | Decor only, parallax 0.4 | Silhouette, parallax 0.12 |
| **Hanging Vines** | Climbable trigger | Visual sway only, parallax 0.6 | — |
| **Glowing Plants** | Light + pickup | Light only, parallax 0.5 | — |
| **Floating Rocks** | Physics dynamic | Static decor, parallax 0.7 | Large static, parallax 0.15 |

**Workflow**: Buat **base art sekali** → export varian per layer:
- Layer 2: Full res + collision mesh + sanity variants (4)
- Layer 4: Same art, no collision, add parallax config, sanity variants (4)
- Layer 5: Downscale + silhouette + shader, loopable width

---

## 📋 Production Checklist Per Layer

| Layer | Status | Next Action |
|-------|--------|-------------|
| **Layer 2** | 📋 Planned (45 assets) | **START HERE** — terrain → structures → hazards |
| Layer 3 | 📋 Planned (15 assets) | Parallel dengan Layer 2 (player priority) |
| Layer 1 | 📋 Planned (8 assets) | After core gameplay berjalan |
| Layer 4 | 📋 Planned (25 assets) | Setelah level blockout selesai |
| Layer 5 | 📋 Planned (12 assets) | Terakhir (skybox, distant) |

---

## 🎨 Naming Convention (All Layers)
```
l{layer}_{category}_{name}_s{stage}.png
l{layer}_{category}_{name}.json     # manifest/physics
l{layer}_{category}_{name}.frag     # shader
```

**Contoh:**
- `l2_terrain_soil_island.png` (stage 0 default)
- `l2_terrain_soil_island_s1.png` (stage 1 fractured)
- `l2_terrain_soil_island_s2.png` (stage 2 labyrinth)
- `l2_terrain_soil_island_s3.png` (stage 3 end)
- `l4_terrain_soil_island_bg.png` (layer 4 version)
- `l5_terrain_distant_islands.png` (layer 5 loop)

---

*Generated: 2026-11-28 | Theme: Floating Islands | Project: Noor Grafkom v7*