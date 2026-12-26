"""ChatGPT wrote these checks for the catalog and Flask page."""
import json
import re

from app import app
from catalog import load_catalog


def test_opening_screen():
    page = app.test_client().get("/")
    assert page.status_code == 200
    assert b"<h1>Limgrave</h1>" in page.data
    assert b"Loot tracker" in page.data
    assert b"Quest log" in page.data
    assert b"Log unlisted item" in page.data


def test_no_region_discovery():
    page = app.test_client().get("/")
    assert b"/region/" not in page.data
    assert b"Unlock" not in page.data
    assert app.test_client().get("/region/01").status_code == 404


def test_unique_controls():
    page = app.test_client().get("/").get_data(as_text=True)
    ids = re.findall(r' id="([^"]+)"', page)
    assert len(ids) == len(set(ids))


def test_items_sent_to_browser():
    page = app.test_client().get("/").get_data(as_text=True)
    data = page.split('<script id="catalog" type="application/json">')[1].split("</script>")[0]
    assert json.loads(data) == load_catalog()["items"]


def test_pickups_have_directions_and_sources():
    catalog = load_catalog()
    for item in catalog["items"]:
        assert item["name"] and item["place"] and item["hint"]
        assert item["area"] in catalog["areas"]
        assert item["kind"] in catalog["kinds"]
        assert item["url"].startswith("https://")


def test_separate_copies():
    items = load_catalog()["items"]
    seeds = [item for item in items if item["name"] == "Golden Seed"]
    assert len(seeds) == 4
    assert len({item["id"] for item in seeds}) == len(seeds)
    assert len([i for i in seeds if i["area"] == "Weeping Peninsula"]) == 1


def test_quest_steps_are_independent():
    catalog = load_catalog()
    ids = []
    for quest in catalog["quests"]:
        assert quest["url"].startswith("https://")
        assert len(quest["steps"]) > 1
        for step in quest["steps"]:
            assert step["description"]
            ids.append(step["id"])
    assert len(ids) == len(set(ids))


def test_links_point_both_ways():
    catalog = load_catalog()
    items = {item["id"]: item for item in catalog["items"]}
    linked = []
    for quest in catalog["quests"]:
        for step in quest["steps"]:
            if "item" in step:
                item = items[step["id"]]
                assert item["name"] == step["item"]
                assert item["quest_id"] == quest["id"]
                linked.append(item["id"])
    assert sorted(linked) == sorted(key for key in items if "quest" in items[key])


def test_defeating_darriwil_and_receiving_his_weapon_are_separate():
    quests = load_catalog()["quests"]
    blaidd = next(quest for quest in quests if quest["id"] == "blaidd")
    steps = {step["id"]: step for step in blaidd["steps"]}
    assert "item" not in steps["darriwil"]
    assert steps["fang"]["item"] == "Bloodhound’s Fang"


def test_assets():
    client = app.test_client()
    for path in ["style.css", "tracker.js", "limgrave.svg"]:
        assert client.get("/static/" + path).status_code == 200


def test_quest_hints_and_endings_start_hidden():
    page = app.test_client().get("/").get_data(as_text=True)
    for quest in load_catalog()["quests"]:
        assert quest["lore_url"].startswith("https://")
        assert quest["lore_url"] != quest["url"]
        for step in quest["steps"]:
            assert 'data-action="' + step["id"] + '" hidden' in page
            assert 'id="hint-' + step["id"] + '" hidden' in page
    assert page.count('class="ending" hidden') == len(load_catalog()["quests"])


def test_equipment_reading_is_optional():
    items = load_catalog()["items"]
    stories = [item for item in items if "lore_url" in item]
    assert 0 < len(stories) < len(items)
    assert any(item["id"] == "fang" for item in stories)
    for item in stories:
        assert item["story"]
        assert item["lore_url"].startswith("https://")
        assert item["lore_url"] != item["url"]


def test_no_broken_equipment_ids():
    from catalog import ITEM_LORE
    item_ids = {item["id"] for item in load_catalog()["items"]}
    assert set(ITEM_LORE).issubset(item_ids)


def test_pickup_clues_start_concealed():
    page = app.test_client().get("/").get_data(as_text=True)
    assert 'class="item-hint" hidden' in page
    assert 'class="peek" aria-expanded="false"' in page


def test_peninsula_pickups_and_lore():
    catalog = load_catalog()
    south = [item for item in catalog["items"] if item["area"] == "Weeping Peninsula"]
    assert len(south) == 35
    tears = [item["place"] for item in south if item["name"] == "Sacred Tear"]
    assert len(set(tears)) == 3
    blade = next(item for item in south if item["id"] == "grafted")
    assert blade["quest_id"] == "irina"
    assert blade["lore_url"].startswith("https://lokeysouls.com/")


def test_morne_boss_does_not_claim_the_sword():
    quest = next(q for q in load_catalog()["quests"] if q["id"] == "irina")
    steps = {step["id"]: step for step in quest["steps"]}
    assert "item" not in steps["deliver"]
    assert "item" not in steps["leonine"]
    assert steps["grafted"]["item"] == "Grafted Blade Greatsword"
    assert "Hyetta" in quest["later"]
    assert quest["later_url"] != quest["url"]


def test_optional_pickups_do_not_count_as_quest_steps():
    catalog = load_catalog()
    names = {q["id"] for q in catalog["quests"]}
    optional = {i["id"]: i for i in catalog["items"] if "related_id" in i}
    assert optional["ambush"]["related_id"] == "sellen"
    assert optional["bravo"]["related_id"] == "varre"
    for item in optional.values():
        assert item["related_id"] in names
        assert "quest_id" not in item


def test_melina_and_renna_pickups_have_different_owners():
    owners = {i["id"]: i.get("quest_id") for i in load_catalog()["items"]}
    assert owners["whistle"] == "melina"
    assert owners["bell"] == owners["wolves"] == "renna"


def test_duplicate_step_cannot_change_two_quests():
    import pytest
    from catalog import connect_quests

    quest = {"id": "irina", "name": "Irina", "steps": [("letter", "Accept it")]}
    with pytest.raises(ValueError, match="Duplicate step"):
        connect_quests({}, [quest, quest])


def test_offline_edition_uses_the_same_data():
    from export_html import make_html

    page = make_html()
    assert "/static/" not in page
    assert "data:image/svg+xml;base64," in page
    assert "function showItems()" in page
    data = page.split('<script id="catalog" type="application/json">')[1].split("</script>")[0]
    assert json.loads(data) == load_catalog()["items"]


def test_collection_controls():
    page = app.test_client().get("/").get_data(as_text=True)
    assert 'id="collection-button"' in page
    assert 'id="collection" hidden' in page
    assert 'id="find-search"' in page
    assert 'type="number" value="1" min="0" step="1"' in page


def test_collection_covers_every_type():
    catalog = load_catalog()
    groups = catalog["collection_types"]
    assert set(groups) == set(catalog["kinds"])
    assert groups["Tool"] == "Reusable items"
    assert groups["Cookbook"] == groups["Key item"] == "Key items"
    assert groups["Armor"] == "Armor"
    assert groups["Shield"] == "Shields"


def test_every_weapon_has_a_class():
    from catalog import WEAPON_CLASSES

    catalog = load_catalog()
    weapons = {i["id"] for i in catalog["items"] if i["kind"] == "Weapon"}
    assert set(WEAPON_CLASSES) == weapons
    for item in catalog["items"]:
        if item["kind"] == "Weapon":
            assert item["weapon_class"] in catalog["weapon_classes"]
        else:
            assert "weapon_class" not in item


def test_similar_sword_names_have_different_classes():
    items = {item["id"]: item for item in load_catalog()["items"]}
    assert items["grafted"]["weapon_class"] == "Colossal Sword"
    assert items["claymore"]["weapon_class"] == "Greatsword"
    assert items["fang"]["weapon_class"] == "Curved Greatsword"
