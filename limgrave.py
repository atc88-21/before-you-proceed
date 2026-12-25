# ChatGPT wrote these checks for Anthony's spoiler controls and region review.
# Each entry links to the guides used for the advice. Check those before changing a route.

leads = {
    "cave": {
        "title": "A fight in a riverside cave",
        "category": "Quest decision",
        "advice": "If your opponent asks for mercy, stop attacking. Killing them ends their quest. Leaving Limgrave is not the trigger.",
        "hint": "Follow the stream north from the big lake. Look for an opening in the cliff.",
        "name": "Patches",
        "route": "In Murkwater Cave, open the chest in the boss room. Take the fight slowly. When Patches gives up, back away, wait for the fight to end and speak to him.",
        "options": {"open": "Not sure yet", "spared": "I spared them", "dead": "They died"},
        "sources": {
            "GamesRadar+ · surrender and later encounters": "https://www.gamesradar.com/elden-ring-patches-questline-walkthrough-quest/",
            "Gamepressure · shop access after the fight": "https://www.gamepressure.com/elden-ring/patches/z1f72b"
        }
    },
    "visitor": {
        "title": "A visitor after dark",
        "category": "Second chance",
        "advice": "Once you can ride, revisit an early church at night. A visitor offers a tool for summoning help. If you miss the meeting, you can still buy the tool.",
        "hint": "Think back to the merchant near the start. Try returning after sunset.",
        "name": "Spirit Calling Bell",
        "route": "After getting Torrent, return to the Church of Elleh at night. Speak to Renna and confirm you can call your steed.",
        "fallback": "If the meeting is no longer available, check the Twin Maiden Husks at Roundtable Hold for the Spirit Calling Bell. Look in your key items first.",
        "options": {"open": "Still looking", "absent": "No visitor", "got": "I have it", "skip": "Skip"},
        "sources": {
            "Gamer Guides · gift and backup shop": "https://www.gamerguides.com/elden-ring/database/items/key-items/spirit-calling-bell",
            "GamesRadar+ · nighttime meeting": "https://www.gamesradar.com/elden-ring-gets-even-more-difficult-if-you-miss-this-vital-early-npc/"
        }
    },
    "flask": {
        "title": "A reusable boost",
        "category": "Optional pickup",
        "advice": "If a fight is giving you trouble, this lets you combine two effects in one drink. It refills when you rest. You can come back for it later.",
        "hint": "Search the ruined church on the north side of the woods in eastern Limgrave.",
        "name": "Flask of Wondrous Physick",
        "route": "At the Third Church of Marika, look in the basin east of the Site of Grace. Mix Crystal Tears at a Site of Grace to choose the effects.",
        "options": {"open": "Still looking", "got": "I have it", "skip": "Skip"},
        "sources": {
            "PowerPyx · pickup location": "https://www.powerpyx.com/elden-ring-flask-of-wondrous-physick-location/",
            "Eldenpedia · mixing and refills": "https://eldenring.wiki.gg/wiki/Flask_of_Wondrous_Physick"
        }
    },
    "blade": {
        "title": "A weapon for a Dexterity build",
        "category": "Optional fight",
        "advice": "This curved greatsword causes blood loss. One optional boss drops it every time. Check the requirements before making the detour.",
        "hint": "Look for a circular stone arena above the road leading south, before the bridge.",
        "name": "Bloodhound’s Fang",
        "stats": "18 Strength and 17 Dexterity to wield one-handed. Its skill, Bloodhound’s Finesse, has a follow-up attack.",
        "route": "In southern Limgrave, enter the Forlorn Hound Evergaol and defeat Bloodhound Knight Darriwil. The weapon is a guaranteed reward.",
        "options": {"open": "Still looking", "got": "I have it", "skip": "Skip"},
        "sources": {
            "Eldenpedia · weapon and skill": "https://eldenring.wiki.gg/wiki/Bloodhound%27s_Fang",
            "Gamer Guides · weapon requirements": "https://www.gamerguides.com/elden-ring/database/weapons//curved-greatswords/bloodhounds-fang",
            "Pro Game Guides · where to find the fight": "https://progameguides.com/elden-ring/elden-ring-how-to-find-bloodhound-knight-darriwil/"
        }
    }
}


def read_notes(value):
    # Only use answers offered on the four cards, even if the cookie is out of date.
    notes = {}
    for entry in value.split("."):
        key, _, answer = entry.partition("-")
        if key in leads and answer in leads[key]["options"] and answer != "open":
            notes[key] = answer
    return notes


def review(notes):
    # Leaving the region and losing a quest are two different things.
    if notes.get("cave") == "dead":
        warning = "The cave quest ended for this run. The shop has a fallback. Other quests have their own conditions."
    elif notes.get("cave") == "spared":
        warning = "You spared the opponent. That keeps the next encounter possible. It doesn’t finish the quest."
    else:
        warning = "You can leave the region. If you fight in the riverside cave, stop when your opponent yields to keep the quest open."

    advice = []
    if notes.get("visitor") == "absent":
        advice.append(("visitor", "No visitor? Check the backup shop before spending more time waiting."))
    elif "visitor" not in notes:
        advice.append(("visitor", "Want help in combat? Try the nighttime visit. The gift has a fallback."))
    if "flask" not in notes:
        advice.append(("flask", "Come back for the reusable boost if a fight gets tough."))
    if "blade" not in notes:
        advice.append(("blade", "Check the weapon’s stats only if a new sword interests you."))
    return warning, advice
