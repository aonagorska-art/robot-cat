"""Structural checks for the apartment's user-visible and physical geometry."""

from pathlib import Path
import xml.etree.ElementTree as ET


WORLD = (
    Path(__file__).resolve().parents[3]
    / "src/robot_cat_bringup/worlds/apartment_world.sdf"
)

FURNITURE_GUARDS = {
    "furniture_kitchen_island",
    "furniture_west_counter",
    "furniture_living_cabinet",
    "furniture_northwest_group",
    "furniture_dining_table",
    "furniture_west_kitchen_unit",
    "furniture_room_divider_unit",
    "furniture_south_cabinet_run",
    "furniture_kitchen_chair_south",
    "furniture_kitchen_chair_middle",
    "furniture_kitchen_chair_north",
    "furniture_sofa_guard",
}

STRUCTURAL_GUARDS = {
    "wall_north",
    "wall_south",
    "wall_west",
    "wall_east",
    "wall_kitchen_low_divider",
    "wall_passage_west_jamb",
    "wall_central_room_block",
}


def _root():
    return ET.parse(WORLD).getroot()


def test_every_furniture_group_has_a_named_collision_guard():
    names = {node.get("name") for node in _root().findall(".//collision")}
    assert FURNITURE_GUARDS <= names


def test_all_structural_walls_have_collision_guards():
    names = {node.get("name") for node in _root().findall(".//collision")}
    assert STRUCTURAL_GUARDS <= names
    assert "kitchen_wall_east" not in names
    assert "c7_left" not in names
    assert "c7_right" not in names


def test_furniture_guards_reach_the_floor_without_a_robot_sized_gap():
    guards = {
        node.get("name"): node for node in _root().findall(".//collision")
        if node.get("name", "").startswith("furniture_")
    }
    for name in FURNITURE_GUARDS:
        node = guards[name]
        z = float(node.find("pose").text.split()[2])
        height = float(node.find("geometry/box/size").text.split()[2])
        assert z - height / 2.0 <= 0.001, f"{name} leaves a gap at floor level"


def test_tile_grout_lines_are_not_rendered():
    visual_names = {node.get("name", "") for node in _root().findall(".//visual")}
    assert not any(name.startswith("grout_") for name in visual_names)


def test_debug_helpers_are_hidden_in_the_demo_scene():
    root = _root()
    assert root.findtext(".//scene/grid") == "false"
    assert root.findtext(".//scene/origin_visual") == "false"
    assert all(light.findtext("visualize") == "false" for light in root.findall(".//light"))
