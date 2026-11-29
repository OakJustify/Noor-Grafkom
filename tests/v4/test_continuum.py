from itertools import pairwise

import pytest

from nur_game import config
from nur_game.continuum import REGIONS, WORLD_WIDTH
from nur_game.engine import DT
from nur_game.physics import NurInput
from nur_game.story import FRAGMENTS
from scripts.playtest_continuum import run


def test_short_route_keeps_the_opening_four_puzzle_families_and_story_fragments():
    assert [r.source.name for r in REGIONS[:4]] == ['RUMAH', 'KORIDOR', 'DAPUR', 'LOTENG']
    assert REGIONS[-1].source.name == 'YANG MENYEBUT NAMA'
    assert config.BOSS_ARENA_ROOM == len(REGIONS) - 1
    plans = [r.plan for r in REGIONS if r.plan]
    assert len(plans) == 12
    assert {plan.family for plan in plans} == {'absence', 'parallax', 'witness', 'fold'}
    assert [REGIONS[f.room].source.name for f in FRAGMENTS] == ['RUMAH', 'RUANG KELAS', 'HUTAN PENANDA', 'LEMARI KENANGAN']
    assert all(0 <= f.x < REGIONS[f.room].source.level.width for f in FRAGMENTS)


def test_all_authored_plans_are_translated_without_changing_the_puzzles():
    assert len(REGIONS) == 17 and WORLD_WIDTH == REGIONS[-1].end
    for r in REGIONS:
        if not r.plan:
            continue
        assert r.plan.family==r.source.quest.family and r.plan.order==r.source.quest.order
        for new,old in zip(r.plan.nodes,r.source.quest.nodes):
            assert new.x==old.x+r.start and new.y==old.y and new.kind==old.kind
        assert len(r.plan.platforms)==len(r.source.quest.platforms)
    assert all(a.end==b.start for a,b in pairwise(REGIONS))


def test_crossing_an_area_does_not_reset_player_space_props_camera_or_light(game):
    space,body=game.world.space,game.world.player
    body.position=(REGIONS[0].end-10,438)  # Boundary unit fixture, not playtest evidence.
    game.camera=body.position.x-400
    game.world.crates[0].body.position=(520,431)
    game.lantern.charge=.55
    before=game.camera
    for _ in range(35):
        game.update(DT,NurInput(move=1))
    assert game.room==1 and game.transitions==1
    assert game.world.space is space and game.world.player is body
    assert game.camera>before and game.camera-before<100
    assert game.world.crates[0].body.position.x==pytest.approx(520,abs=1)
    assert .54<game.lantern.charge<.55
    for _ in range(55):
        game.update(DT,NurInput(move=-1))
    assert game.room==0 and game.world.space is space


def test_world_phantoms_change_in_all_regions_without_rebuilding_the_space(game):
    space=game.world.space
    game.world.set_phase(1)
    count=sum(len(q.plan.platforms) for q in game.world.quests.values())
    assert len(game.world.phantom_shapes)==count
    game.world.set_phase(0)
    assert not game.world.phantom_shapes and game.world.space is space


def test_held_q_is_one_global_edge_even_when_crossing_into_another_puzzle(game):
    game.start(4)
    game.world.player.position=(REGIONS[4].end-10,438)
    for _ in range(60):
        game.update(DT,NurInput(move=1,shift=True))
    assert game.room==5 and game.world.phase==1
    game.update(DT,NurInput())
    game.update(DT,NurInput(shift=True))
    assert game.world.phase==0 and game.lantern.protects


def test_checkpoint_retry_keeps_open_paths_and_physics_identity(game):
    game.world.quests[4].stage=6
    game.world._gate(DT)
    assert game.world.gates[4]['open']
    space=game.world.space
    game.last_refuge=4
    game.restart_room()
    assert game.world.space is space and game.world.quests[4].stage==6
    assert game.world.gates[4]['open'] and game.room==4


def test_full_continuous_campaign_is_input_only_and_about_half_as_long(tmp_path):
    report=run(tmp_path/'campaign.json')
    assert report['completed'] and report['error'] is None
    assert report['one_space_preserved']
    # A global phase persists across area borders instead of resetting to NYATA.
    plans = [r.plan for r in REGIONS if r.plan]
    assert report['milestones'] == sum(len(plan.order) for plan in plans)
    assert report['perception_shifts'] >= 2 * len(plans)
    full_route_seconds = 1204.833  # Original route, same input pilot and game speed.
    assert .475 <= report['gameplay_seconds'] / full_route_seconds <= .525
    assert report['active_input_seconds'] >= .93 * report['gameplay_seconds']
    assert report['simulation']['transitions'] == len(REGIONS) - 1
    assert report['simulation']['lantern']['deaths']==0
    assert report['simulation']['lantern']['recoveries']==0
    assert report['refuges_visited'] == list(range(len(REGIONS)))
    assert len(report['observed_monster_forms'])==8
    assert report['maximum_onscreen_monsters']>=3
    assert len(report['simulation']['threats']['unlocked'])==8
