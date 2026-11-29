import pymunk
import pytest

from nur_game import config
from nur_game.continuum import REGIONS, WORLD_WIDTH, ContinuousWorld
from nur_game.game.debug import PUZZLE_WAYPOINTS, PuzzleWaypoint
from nur_game.geometry import Rect
from nur_game.memory_puzzle import STATION_X


DAPUR = REGIONS[2]
DAPUR_ANCHOR = (DAPUR.start + DAPUR.source.level.plate.x - 48, 430)


@pytest.fixture
def grabbing_world():
    world = ContinuousWorld()
    crate = world.crates[0].body
    world.player.position = (crate.position.x - 48, 435)
    world.space.reindex_shapes_for_body(world.player)
    world._ground()
    world._grab()
    assert world.grounded and world.support is not None
    assert world.grabbed is crate and world.grab_joint in world.space.constraints
    return world


@pytest.mark.parametrize("phase", [0, 1])
def test_campaign_waypoints_land_safely(phase):
    ids = [waypoint.id for waypoint in PUZZLE_WAYPOINTS]
    assert len(ids) == len(set(ids)) == 14 and all(ids)
    assert PUZZLE_WAYPOINTS[0] == PuzzleWaypoint("region-01", "RUMAH · Papan Ingatan", (STATION_X, 430))
    dapur = next(waypoint for waypoint in PUZZLE_WAYPOINTS if waypoint.id == "region-03")
    assert dapur.position == DAPUR_ANCHOR

    world = ContinuousWorld(room=4)
    world.set_phase(phase)
    world.quests[4].stage = 1
    progress = world.progress()
    space, player = world.space, world.player
    live_puzzles = [REGIONS[0], DAPUR, *(region for region in REGIONS if region.plan)]
    for region, waypoint in zip(live_puzzles, PUZZLE_WAYPOINTS, strict=True):
        assert waypoint.id == f"region-{region.index + 1:02d}"
        if region.index != 0:
            assert waypoint.name == region.source.name
        if region.plan:
            node = region.plan.nodes[region.plan.order[0]]
            assert waypoint.position == (node.x, node.y)
        assert world.try_teleport_player(waypoint.position), waypoint.id
        assert player.position == waypoint.position
        assert world.chapter == region.index
        assert world.quest is world.quests.get(region.index)
        for _ in range(30):
            world.step()
        assert world.grounded and not world.dead, waypoint.id
        assert world.space is space and world.player is player
    assert world.phase == phase and world.progress() == progress


def test_teleport_uses_nearby_clearance():
    world = ContinuousWorld()
    x, y = DAPUR_ANCHOR
    crate = next(prop for prop in world.crates if DAPUR.start < prop.body.position.x < DAPUR.end)
    crate.body.position = (x, 431)
    world.space.reindex_shapes_for_body(crate.body)
    _, sensor = world._static_rect(Rect(x - 64, y - 10, 16, 20))
    sensor.sensor = True

    assert world.try_teleport_player((x, y))
    assert world.player.position == (x - 56, y)
    for _ in range(30):
        world.step()
    assert world.grounded and not world.dead


def test_teleport_avoids_restored_crate_before_first_step(game, tmp_path, monkeypatch):
    monkeypatch.setattr(config, "SAVE_PATH", tmp_path / "checkpoint.json")
    waypoint = next(waypoint for waypoint in PUZZLE_WAYPOINTS if waypoint.id == "region-03")
    x, y = waypoint.position
    crate = next(prop for prop in game.world.crates if DAPUR.start < prop.body.position.x < DAPUR.end)
    crate.body.position = (x, 431)
    game.persist = True
    game._save()

    assert game.load_save()
    assert game.world.try_teleport_player(waypoint.position)
    assert game.world.player.position == (x - 56, y)


@pytest.mark.parametrize("obstacle", ["wall", "no floor", "sensor floor"])
def test_teleport_rejects_blocked_or_unsupported_destination(grabbing_world, obstacle):
    world = grabbing_world
    x, y = DAPUR_ANCHOR
    if obstacle == "wall":
        world._static_rect(Rect(x - 80, y - 35, 160, 60))
    else:
        y = 410  # The real floor is 25 px below the hull here.
        if obstacle == "sensor floor":
            _, sensor = world._static_rect(Rect(x - 80, 440, 160, 10))
            sensor.sensor = True
    player, joint, support = world.player, world.grab_joint, world.support
    player.velocity = (130, -20)
    player.force = (11, 17)
    position, velocity, force = player.position, player.velocity, player.force
    world.coyote = 0.08

    assert not world.try_teleport_player((x, y))
    assert (player.position, player.velocity, player.force) == (position, velocity, force)
    assert world.grounded and world.support is support and world.coyote == 0.08
    assert world.grab_joint is joint and joint in world.space.constraints
    assert world.chapter == 0 and world.quest is None


def test_teleport_does_not_cross_into_the_neighboring_region():
    world = ContinuousWorld()
    start = REGIONS[1].start
    # The wall clips the rounded hull at the anchor and blocks both right offsets.
    world._static_rect(Rect(start + 16, 400, 64, 55))
    position = world.player.position

    assert not world.try_teleport_player((start + 4, 430))
    assert world.player.position == position


@pytest.mark.parametrize("y", [411, 435], ids=["24 px clearance", "touching floor"])
def test_teleport_accepts_floor_at_clearance_limits(y):
    world = ContinuousWorld()

    assert world.try_teleport_player((DAPUR_ANCHOR[0], y))


@pytest.mark.parametrize("position", [
    (float("nan"), 430), (DAPUR_ANCHOR[0], float("inf")),
    (-1, 430), (WORLD_WIDTH + 1, 430), (DAPUR_ANCHOR[0], 621),
])
def test_teleport_rejects_invalid_coordinates(position):
    world = ContinuousWorld()
    before = world.player.position

    assert not world.try_teleport_player(position)
    assert world.player.position == before


def test_teleport_releases_constraint_and_clears_motion(grabbing_world):
    world = grabbing_world
    space, player = world.space, world.player
    other_joints = set(space.constraints) - {world.grab_joint}
    player.force = (180, -80)
    player.velocity = (132, 42)
    player.angle = 0.4
    player.angular_velocity = 1.5
    player.torque = 20
    world.jump_buffer = world.coyote = world.regrab_delay = 0.08
    world.rope_distance = 12
    world.gliding = world.sprinting = True
    x, y = DAPUR_ANCHOR
    destination = (x, y + 4)  # Only the upright pose fits 1 px above the floor.

    assert world.try_teleport_player(destination)
    assert world.space is space and world.player is player
    assert set(space.constraints) == other_joints
    assert world.grab_joint is None and world.grabbed is None and not world.grab_kind
    assert player.position == destination
    assert player.force == player.velocity == (0, 0)
    assert player.angle == player.angular_velocity == player.torque == 0
    assert not world.grounded and world.support is None
    assert world.jump_buffer == world.coyote == world.regrab_delay == world.rope_distance == 0
    assert not world.gliding and not world.sprinting
    player_filter = pymunk.ShapeFilter(mask=world.player_shape.filter.categories)
    hit = space.point_query_nearest(destination, 0, player_filter)
    assert hit is not None and hit.shape is world.player_shape
