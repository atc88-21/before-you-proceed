"""Limgrave and Weeping Peninsula guide data and the links between quest steps and loot.

ChatGPT compiled the records, wrote the directions and implemented the tracker
from Anthony's design. The source keys below link each entry to a guide.
"""
import csv
from pathlib import Path


GUIDES = {
    "scroll": "https://www.powerpyx.com/elden-ring-royal-house-scroll-location/",
    "road": "https://www.powerpyx.com/elden-ring-weeping-peninsula-walkthrough/",
    "peninsula": "https://eip.gg/elden-ring/guides/weeping-peninsula-walkthrough/",
    "morne": "https://eip.gg/elden-ring/guides/castle-morne-walkthrough/",
    "irina": "https://www.pushsquare.com/guides/elden-ring-how-to-help-irina-deliver-irinas-letter-to-her-father-edgar",
    "hyetta": "https://eip.gg/elden-ring/db/hyetta/",
    "rise": "https://www.gamerguides.com/elden-ring/database/locations/weeping-peninsula/oridyss-rise",
    "queen": "https://www.gamerguides.com/elden-ring/database/locations/weeping-peninsula/demi-human-forest-ruins",
    "tears": "https://www.powerpyx.com/elden-ring-all-sacred-tear-locations/",
    "isolated": "https://www.gamerguides.com/elden-ring/database/npcs/merchants/isolated-merchant-weeping-peninsula",
    "varre": "https://eldenring.wiki.gg/wiki/White_Mask_Varr%C3%A9",
    "sellen": "https://www.pcgamer.com/elden-ring-sellen-quest-location/",
    "nod": "https://video-game-guide-walkthrough.supersoluce.com/solution/elden-ring-guide-walkthrough/er-optional-areas/limgrave-west/waypoint-ruins/",
    "roderika": "https://www.neoseeker.com/elden-ring/NPCs/Roderika",
    "hunter": "https://www.neoseeker.com/elden-ring/NPCs/D_Hunter_of_the_Dead",
    "melina": "https://www.pcgamer.com/how-to-level-up-elden-ring-melina-location-refuse-accept/",
    "eip": "https://eip.gg/elden-ring/guides/limgrave-walkthrough/",
    "bosses": "https://primagames.com/gaming/all-limgrave-bosses-locations-and-drops-elden-ring-guide",
    "kale": "https://www.gamerguides.com/elden-ring/database/npcs/merchants/merchant-kale",
    "bell": "https://www.gamerguides.com/elden-ring/database/items/key-items/spirit-calling-bell",
    "renna": "https://www.gamerguides.com/elden-ring/database/npcs/npcs/renna/",
    "gate": "https://www.gamerguides.com/elden-ring/guide/limgrave/locations/how-to-find-and-complete-the-gatefront-ruins-in-limgrave",
    "coast": "https://www.gamerguides.com/elden-ring/database/npcs/merchants/nomadic-merchant-west-limgrave",
    "stormfoot": "https://eip.gg/elden-ring/guides/stormfoot-catacombs-dungeon-walkthrough/",
    "nobles": "https://eldenring.wiki.gg/wiki/Wandering_Noble_Ashes",
    "grave": "https://eldenring.wiki.gg/wiki/Fringefolk_Hero%27s_Grave",
    "patch-gear": "https://eldenring.wiki.gg/wiki/Patches",
    "shamshir": "https://www.gamerguides.com/elden-ring/database/weapons/curved-swords/shamshir",
    "stormhill": "https://www.neoseeker.com/elden-ring/walkthrough/Stormhill",
    "shack": "https://eldenring.wiki.gg/wiki/Stormhill_Shack",
    "strength": "https://eldenring.wiki.gg/wiki/Strength-knot_Crystal_Tear",
    "uchi": "https://www.pcgamer.com/elden-ring-uchigatana-location/",
    "catacombs": "https://eip.gg/elden-ring/guides/deathtouched-catacombs-dungeon-guide/",
    "mistwood": "https://eldenring.wiki.gg/wiki/Mistwood",
    "fort": "https://eldenring.wiki.gg/wiki/Fort_Haight",
    "blaidd": "https://www.pcgamer.com/elden-ring-blaidd-quest-armor-darriwil/",
    "kenneth": "https://www.pcgamer.com/elden-ring-kenneth-haight-quest/",
    "boc": "https://www.pcgamer.com/elden-ring-boc-quest/",
    "alexander": "https://www.pushsquare.com/guides/elden-ring-how-to-complete-iron-fist-alexanders-quest",
    "yura": "https://www.pushsquare.com/guides/elden-ring-how-to-complete-bloody-finger-hunter-yuras-quest",
    "patches": "https://www.gamesradar.com/elden-ring-patches-questline-walkthrough-quest/",
}


# Optional reading is separate from walkthroughs. Some stories go past Limgrave.
WIKI = "https://eldenring.wiki.gg/wiki/"
QUEST_LORE = {
    "varre": ("Varré and the Bloody Fingers", WIKI + "Bloody_Fingers"),
    "sellen": ("Sellen and the primeval current", WIKI + "Sorceress_Sellen"),
    "roderika": ("Roderika’s story", WIKI + "Roderika"),
    "hunter": ("The hunter and his brother", WIKI + "D%2C_Hunter_of_the_Dead"),
    "melina": ("Melina and her purpose", WIKI + "Melina"),
    "renna": ("The visitor at the church", WIKI + "Renna"),
    "irina": ("Edgar and the fall of Castle Morne", WIKI + "Edgar"),
    "blaidd": ("Blaidd the Half-Wolf", WIKI + "Blaidd_the_Half-Wolf"),
    "boc": ("Boc and his family", WIKI + "Boc_the_Seamster"),
    "kenneth": ("Kenneth’s claim to Limgrave", WIKI + "Kenneth_Haight"),
    "alexander": ("Alexander, the warrior jar", WIKI + "Alexander%2C_Warrior_Jar"),
    "yura": ("Yura and the Bloody Fingers", WIKI + "Bloody_Finger_Hunter_Yura"),
    "patches": ("Patches across FromSoftware’s games",
                "https://kotaku.com/elden-ring-from-software-patches-dark-souls-bloodborne-1848578949"),
}

# Only include links with a story behind the gear or the people who used it.
ITEM_LORE = {
    "grafted": ("The siege of Morne · Lokey’s interpretation", "https://lokeysouls.com/2024/05/17/fringefolk-rebellion/"),
    "winged": ("The scythe’s white wings", WIKI + "Winged_Scythe"),
    "frenzy": ("The Frenzied Flame", WIKI + "Flame_of_Frenzy"),
    "irina-letter": ("Irina of Morne", WIKI + "Irina_of_Morne"),
    "ambush": ("The prisoner at Witchbane", WIKI + "Sorceress_Sellen"),
    "fang": ("The Bloodhound Knights", "https://lokeysouls.com/2026/06/25/bloodhound-knights/"),
    "reduvia": ("The Bloody Fingers", WIKI + "Bloody_Fingers"),
    "halberd": ("The Tree Sentinels", WIKI + "Tree_Sentinel"),
    "uchi": ("The Land of Reeds", WIKI + "Land_of_Reeds"),
    "dagger": ("An aristocrat’s dagger", WIKI + "Erdsteel_Dagger"),
    "bow": ("The Erdtree", WIKI + "Erdtree"),
    "favor": ("Marika’s blessing", WIKI + "Erdtree%27s_Favor"),
    "crimson": ("The Night of Black Knives", WIKI + "Night_of_Black_Knives"),
    "bird": ("The Deathbirds", WIKI + "Deathbird"),
    "seal": ("Dragon Communion", WIKI + "Dragon_Communion"),
    "tail": ("The Crucible Knights", WIKI + "Crucible_Knights"),
    "oleg": ("Oleg, a Wing of the Storm", WIKI + "Banished_Knight_Oleg"),
    "engvall": ("Engvall, a Wing of the Storm", WIKI + "Banished_Knight_Engvall"),
    "jelly": ("The stargazing sisters", WIKI + "Aureliette"),
    "wolves": ("The lone wolves", WIKI + "Lone_Wolf_Ashes"),
}

# Reuse an item ID only when the step means obtaining that exact pickup.
# Other actions have their own IDs so players can do things out of order.
QUESTS = [
    {
        "id": "blaidd",
        "name": "Blaidd",
        "steps": [
            ("hear", "Listen for a howl while exploring Mistwood Ruins."),
            ("snap", "Ask Kalé at the Church of Elleh about the howl and learn Finger Snap."),
            ("meet", "Use Finger Snap below the tower in Mistwood Ruins, then speak with Blaidd."),
            ("darriwil", "Defeat Darriwil at the Forlorn Hound Evergaol."),
            ("fang", "Confirm that you received Bloodhound’s Fang."),
            ("somber", "Speak with Blaidd outside the arena and collect his Somber Smithing Stone [2]."),
        ],
    },
    {
        "id": "boc",
        "name": "Boc the Seamster",
        "steps": [
            ("bush", "Follow the voice southeast of Agheel Lake North. Roll into the talking bush and speak with Boc."),
            ("coastal", "Find Boc by the grace just inside Coastal Cave on the western beach."),
            ("chiefs", "Defeat the Demi-Human Chiefs inside the cave."),
            ("needle", "Check that you received the Sewing Needle."),
            ("return", "Give the needle to Boc near the grace and finish the conversation."),
        ],
    },
    {
        "id": "kenneth",
        "name": "Kenneth Haight",
        "steps": [
            ("request", "Speak with Kenneth on the broken arch southwest of the Third Church of Marika. Accept his request."),
            ("knight", "Defeat the knight on the ramparts of Fort Haight."),
            ("blood", "Check that you received Bloody Slash."),
            ("dagger", "Report back at the arch and receive the Erdsteel Dagger."),
            ("service", "Continue the conversation and agree to enter Kenneth’s service."),
            ("fort-return", "Return to Fort Haight and talk to Kenneth on the battlements."),
        ],
    },
    {
        "id": "alexander",
        "name": "Iron Fist Alexander",
        "steps": [
            ("stuck", "Follow the calls on the hill west of Saintsbridge and offer to help Alexander."),
            ("free", "Stand behind him and use a heavy strike to knock him free."),
            ("delight", "Receive the Triumphant Delight gesture."),
            ("flesh", "Finish talking to Alexander and receive Exalted Flesh."),
        ],
    },
    {
        "id": "yura",
        "name": "Bloody Finger Hunter Yura",
        "steps": [
            ("warning", "Meet Yura under the ruins near the Seaside Ruins grace, south of Agheel Lake."),
            ("nerijus", "Defeat the invader Nerijus in the ravine near Murkwater Cave."),
            ("reduvia", "Confirm that you received Reduvia."),
            ("underpass", "Walk farther north up the stream. Speak to Yura under the ruined arch."),
        ],
    },
    {
        "id": "patches",
        "name": "Patches",
        "steps": [
            ("chest", "Open the chest in the boss chamber of Murkwater Cave. Pause before finishing the fight if you want to keep this quest open."),
            ("mercy", "When Patches asks for mercy, stop attacking and wait for the fight to end. Killing him ends his quest for this playthrough."),
            ("talk", "Talk to Patches after the fight and spare him."),
            ("shop", "Rest at a grace, then return to the chamber and check his shop."),
        ],
    },
    {
        "id": "varre",
        "name": "White Mask Varré",
        "steps": [
            ("varre-first", "Talk to the masked man beside The First Step grace as you emerge into Limgrave."),
            ("varre-return", "If Varré is still here after your first visit to Roundtable Hold, speak to him again. If he has moved, check his old spot for a message."),
        ],
        "later": "After an audience with the Two Fingers, check The First Step for a message and a gesture. Varré’s next meeting is at Rose Church in Liurnia. These early conversations are optional.",
    },
    {
        "id": "sellen",
        "name": "Sorceress Sellen",
        "steps": [
            ("waypoint", "East of Agheel Lake, find the stairs into the cellar at Waypoint Ruins."),
            ("pumpkin", "Defeat Mad Pumpkin Head, then open the door past the grace."),
            ("apprentice", "Speak with Sellen and agree to study sorcery under her."),
            ("nod", "Finish the conversation. Check your gestures for Nod in Thought."),
        ],
        "later": "You can find Ambush Shard in the Witchbane Ruins cellar on the Weeping Peninsula. Attacking the prisoner will not free her. Return when Sellen specifically sends you there.",
        "later_guide": "peninsula",
    },
    {
        "id": "roderika",
        "name": "Roderika",
        "steps": [
            ("shack-talk", "Stop at Stormhill Shack on the road toward the castle. Speak with Roderika there, or find her by the grace at Roundtable Hold if she has moved on."),
            ("sitting", "Speak again and check for the Sitting Sideways gesture."),
            ("jelly", "Keep talking and check for Spirit Jellyfish Ashes. If she has moved, try speaking with her at Roundtable Hold."),
        ],
        "later": "At Roundtable Hold, ask the blacksmith about Roderika and carry the conversation between them.",
    },
    {
        "id": "hunter",
        "name": "D, Hunter of the Dead",
        "steps": [
            ("mariner", "On the road east of Saintsbridge, listen for D’s warning if he’s there. Defeat the Tibia Mariner in Summonwater Village."),
            ("root-boat", "Confirm that you received the Deathroot from the boatman. The one from the catacombs is a separate pickup."),
            ("d-intro", "Talk to D in the village with Deathroot. If he has moved, look at Roundtable Hold. Ask about his introduction."),
        ],
        "later": "D can mark a sending gate that takes you to the Beast Clergyman. The village encounter is one route to this introduction.",
    },
    {
        "id": "melina",
        "name": "Melina",
        "steps": [
            ("accord", "Activate a few outdoor sites of grace and rest at Gatefront. Speak with Melina and accept her accord. Other graces can also trigger the meeting."),
            ("whistle", "Check your key items for the Spectral Steed Whistle. You can use it outside to call Torrent."),
        ],
    },
    {
        "id": "renna",
        "name": "Renna",
        "steps": [
            ("night-visit", "Once you can summon Torrent, visit the Church of Elleh at night. If Renna calls to you, speak to her. If she has moved on, check the Twin Maiden Husks for the two items."),
            ("bell", "Confirm that you have the Spirit Calling Bell."),
            ("wolves", "Check your spirit ashes for Lone Wolf Ashes."),
        ],
    },
    {
        "id": "irina",
        "name": "Irina & Edgar",
        "area": "Weeping Peninsula",
        "steps": [
            ("irina-letter", "Cross the Bridge of Sacrifice heading south. Talk to Irina by the road and accept her letter for her father."),
            ("deliver", "Before fighting the castle boss, find Edgar on the tower above Castle Morne’s courtyard and deliver the letter. Try the ladders around the ramparts."),
            ("edgar-twig", "Check for the Sacrificial Twig from your conversation with Edgar."),
            ("leonine", "Follow the path behind the castle to the beach. Defeat the Leonine Misbegotten."),
            ("grafted", "Check your colossal swords for the Grafted Blade Greatsword. Keep it with you for the return visit."),
            ("edgar-return", "Go back to Edgar on the tower and finish the conversation about the sword."),
            ("bridge-return", "Return to Irina’s spot south of the Bridge of Sacrifice. Speak to Edgar there if present."),
        ],
        "later": "Look for Hyetta near the Lake-Facing Cliffs in Liurnia. Her path explores the Frenzied Flame. A later encounter with Edgar at the Revenger’s Shack can yield a Shabriri Grape. This journal only counts the peninsula steps.",
        "later_guide": "hyetta",
    },
]


# These discoveries help tell a story without being required quest steps.
RELATED = {
    "bravo": "varre",
    "ambush": "sellen",
    "royal-scroll": "sellen",
    "militia": "hunter",
}


def connect_quests(by_id, records):
    """Match rewards by pickup ID, so two copies of a named item stay separate."""
    quests = []
    seen = set()
    for quest in records:
        steps = []
        for step_id, description in quest["steps"]:
            if step_id in seen:
                raise ValueError("Duplicate step " + step_id)
            seen.add(step_id)
            step = {"id": step_id, "description": description}
            if step_id in by_id:
                item = by_id[step_id]
                item["quest"] = quest["name"]
                item["quest_id"] = quest["id"]
                step["item"] = item["name"]
            steps.append(step)
        story, lore_url = QUEST_LORE[quest["id"]]
        next_guide = quest.get("later_guide", quest["id"])
        quests.append(dict(quest, steps=steps, url=GUIDES[quest["id"]],
                           story=story, lore_url=lore_url, later_url=GUIDES[next_guide]))
    return quests


# ChatGPT grouped the equipment by pickup ID using the weapon
# tables linked in the README. The name alone can be misleading.
WEAPON_CLASSES = {
    "bow": "Greatbow",
    "broad": "Straight Sword",
    "claymore": "Greatsword",
    "dagger": "Dagger",
    "fang": "Curved Greatsword",
    "flail": "Flail",
    "grafted": "Colossal Sword",
    "greataxe": "Greataxe",
    "halberd": "Halberd",
    "lance": "Great Spear",
    "morning-star": "Hammer",
    "night-flail": "Flail",
    "queen-staff": "Glintstone Staff",
    "reduvia": "Dagger",
    "seal": "Sacred Seal",
    "shamshir": "Curved Sword",
    "steel-wire": "Torch",
    "sword": "Greatsword",
    "torch": "Torch",
    "twinblade": "Twinblade",
    "uchi": "Katana",
    "whip": "Whip",
    "winged": "Reaper",
    "zwei": "Colossal Sword",
}

# Keep detailed types in the loot tracker and use fewer groups in Collection.
COLLECTION_TYPES = {
    "Weapon": "Weapons",
    "Armor": "Armor",
    "Shield": "Shields",
    "Talisman": "Talismans",
    "Tool": "Reusable items",
    "Key item": "Key items",
    "Cookbook": "Key items",
    "Consumable": "Consumables",
    "Ash of War": "Spells & ashes",
    "Incantation": "Spells & ashes",
    "Sorcery": "Spells & ashes",
    "Spirit ashes": "Spells & ashes",
    "Crystal tear": "Upgrades",
    "Upgrade": "Upgrades",
    "Gesture": "Other",
    "Other": "Other",
}

# A player can log weapons from outside the hand-picked list.
EXTRA_WEAPON_CLASSES = [
    "Axe", "Ballista", "Bow", "Claw", "Colossal Weapon", "Crossbow", "Fist",
    "Great Hammer", "Heavy Thrusting Sword", "Light Bow", "Spear", "Thrusting Sword",
    "Backhand Blade", "Beast Claw", "Great Katana", "Hand-to-Hand Arts",
    "Light Greatsword", "Perfume Bottle", "Throwing Blade",
]


def load_catalog():
    """Load the checklist, add guide links and prepare choices for the filters."""
    path = Path(__file__).with_name("loot.csv")
    with path.open(encoding="utf-8", newline="") as file:
        items = list(csv.DictReader(file, delimiter="|"))

    by_id = {}
    areas = []
    kinds = set()
    for item in items:
        if item["id"] in by_id:
            raise ValueError("Duplicate item " + item["id"])
        by_id[item["id"]] = item
        if item["area"] not in areas:
            areas.append(item["area"])
        kinds.add(item["kind"])
        if item["kind"] == "Weapon":
            item["weapon_class"] = WEAPON_CLASSES[item["id"]]
        item["url"] = GUIDES[item["guide"]]
        if item["id"] in ITEM_LORE:
            item["story"], item["lore_url"] = ITEM_LORE[item["id"]]

    quests = connect_quests(by_id, QUESTS)
    names = {quest["id"]: quest["name"] for quest in quests}
    for item_id, person in RELATED.items():
        by_id[item_id]["related_id"] = person
        by_id[item_id]["related"] = names[person]

    return {
        "items": items, "quests": quests, "areas": areas, "kinds": sorted(kinds) + ["Other"],
        "weapon_classes": sorted(set(WEAPON_CLASSES.values()) | set(EXTRA_WEAPON_CLASSES)),
        "collection_types": COLLECTION_TYPES,
    }
