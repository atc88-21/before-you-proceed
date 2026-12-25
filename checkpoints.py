# ChatGPT adapted the Colab examples and the manor warning to Anthony's per-reward design.
# Sources are part of each record so the same links appear in the planner.
# Guide review: Dec 22–23, 2026. No in-game verification.

checkpoints = {
    "handoff": {
        "kind": "Optional talisman",
        "action": "Have you handed Ranni the blade?",
        "reward": "Magic Scorpion Charm",
        "risk": "Handing over the blade can end the quest for an optional talisman.",
        "hint": "Check a sorcerer’s quest before you hand over the blade.",
        "route": "If Seluvis’s quest is open, progress to his Amber Starlight request. Give him the Amber Starlight before giving Ranni the Fingerslayer Blade.",
        "sources": {
            "PC Gamer — quest steps and reward": "https://www.pcgamer.com/elden-ring-seluvis-quest-guide/",
            "SegmentNext — the handoff cutoff": "https://segmentnext.com/elden-ring/items/fingerslayer-blade"
        },
        "conflict": False
    },
    "capital": {
        "kind": "Weapon pickup",
        "action": "Have you defeated the boss linked to this pickup?",
        "reward": "Bolt of Gransax",
        "risk": "Winning the linked boss fight can close off a weapon pickup in the capital.",
        "hint": "Look for an unusually large spear in the Royal Capital.",
        "route": "In Leyndell, Royal Capital, take the lift down west of the Erdtree Sanctuary. Find the giant spear below the railing and follow it up to the weapon. Pick it up before defeating the boss identified in the optional boss hint.",
        "sources": {
            "PowerPyx — the boss cutoff": "https://www.powerpyx.com/elden-ring-trophy-guide-roadmap/",
            "PC Gamer — the pickup location": "https://www.pcgamer.com/elden-ring-bolt-of-gransax-location/"
        },
        "conflict": False
    }
}

# Finishing the boss may end requests, but it does not seal every room in the manor.
checkpoints["manor"] = {
    "kind": "Optional requests",
    "action": "Have you defeated the manor boss?",
    "goal": "Have you finished the requests you care about and claimed their rewards?",
    "risk": "Defeating the manor boss can end unfinished requests. Check with the residents first.",
    "hint": "Read any letters in the drawing room and speak to the residents again. Check the side rooms for hidden passages.",
    "reward": "The manor’s optional requests and rewards",
    "route": "Before defeating Rykard, review Tanith’s letters, turn in completed requests and check on Rya. An accepted request may behave differently from one you never picked up. Check your letters and the guides.",
    "sources": {
        "PC Gamer — requests and the boss": "https://www.pcgamer.com/elden-ring-volcano-manor-quest/",
        "Eldenpedia — reward exception for an existing letter": "https://eldenring.wiki.gg/wiki/Serpentbone_Blade",
        "SegmentNext — hidden passage": "https://segmentnext.com/elden-ring/quests/rya"
    },
    "conflict": False
}


def manor_status(action, completed):
    if completed == "Yes":
        return "Requests checked", "You marked your chosen requests complete for this run."
    if action == "Yes":
        return "Check what remains", "Some requests may have ended. Check letters you already hold and revisit the rooms. The boss does not necessarily block every reward."
    if action == "No":
        return "Pause before proceeding", checkpoints["manor"]["risk"]
    return "Check your progress", checkpoints["manor"]["risk"]


def check_route(record, action, collected):
    if not record:
        return "No information yet", "This planner only covers selected routes and decisions."
    if record == checkpoints["manor"]:
        return manor_status(action, collected)
    if collected == "Yes":
        return "Collected this run", "You’ve marked this reward as collected. This check covers only that reward."
    if record["conflict"]:
        return "Guides disagree", "Check both sources before relying on a cutoff."
    if action == "Yes" and collected == "No":
        return "Route closed this run", "The usual route closed with that action. Other ways to get this item aren’t covered."
    if action == "No" and collected == "No":
        return "Pause before proceeding", record["risk"]
    return "Check your progress", record["risk"] + " Open a hint if you’re unsure."
