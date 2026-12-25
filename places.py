# Anthony designed discovery by adjacency. ChatGPT implemented the routes and checked the linked guides.
# Short IDs let a mystery form work without sending a future place name to the browser.
# "inside" groups a local stop with its larger region. "gate" is a player's own travel confirmation.

places = {
    "01": {
        "name": "Limgrave", "art": "limgrave",
        "hint": "Follow the road south for a side trip, or look for a way down in the eastern woods.",
        "guide": ("EIP Gaming", "https://eip.gg/elden-ring/guides/limgrave-walkthrough/")
    },
    "02": {
        "name": "Caelid", "art": "caelid", "from": "01",
        "trail": "Eastern road", "clue": "Follow the road east from Limgrave. Look for the change in the color of the earth.",
        "hint": "A ravine here connects to a route below. Look back in Limgrave’s eastern woods for a way down. The ravine lift first opens from below.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-caelid-walkthrough/"),
        "other": ("Eldenpedia · ravine access", "https://eldenring.wiki.gg/wiki/Deep_Siofra_Well")
    },
    "03": {
        "name": "Liurnia", "art": "liurnia", "from": "01",
        "trail": "Northern road", "clue": "Look along the eastern cliff outside the castle in northwest Limgrave.",
        "hint": "One route follows the western shore. Another entrance in the lake needs a key.",
        "step": "handoff", "title": "Before handing over a blade",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-liurnia-of-the-lakes-walkthrough/"),
        "other": ("EIP Gaming", "https://eip.gg/elden-ring/guides/limgrave-walkthrough/")
    },
    "04": {
        "name": "Weeping Peninsula", "inside": "01",
        "trail": "Southern crossing", "clue": "Have you crossed the long bridge south of Limgrave?",
        "hint": "Just past the Bridge of Sacrifice, check the roadside for someone with a letter before heading farther south.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-weeping-peninsula-walkthrough/"),
        "other": ("PC Gamer", "https://www.pcgamer.com/elden-ring-irina-quest-castle-morne/")
    },
    "05": {
        "name": "Siofra River", "art": "river", "from": "02",
        "trail": "Underground passage", "clue": "Look for a well in Mistwood, in eastern Limgrave. The lift in the ravine on the other side opens from below.",
        "hint": "The Mistwood lift leads to Siofra River Well Depths. To open a second way out, look for a lift in the northeast. It takes two Stonesword Keys.",
        "guide": ("PC Gamer", "https://www.pcgamer.com/elden-ring-siofra-river-well-map-location/"),
        "other": ("Eldenpedia", "https://eldenring.wiki.gg/wiki/Deep_Siofra_Well")
    },
    "06": {
        "name": "Deep Siofra Well", "inside": "05",
        "trail": "Ravine lift", "gate": "I activated the northeastern lift with two Stonesword Keys.",
        "clue": "Have you ridden the northeastern lift up from the river?",
        "hint": "This lift rises into a secluded ravine. The initial activation is on the river side.",
        "guide": ("Eldenpedia", "https://eldenring.wiki.gg/wiki/Deep_Siofra_Well")
    },
    "07": {
        "name": "Caria Manor", "inside": "03",
        "trail": "Northwest shore", "clue": "Follow the western shore toward the ruins. An archway may be hiding a road.",
        "hint": "Look for the road north through Kingsrealm Ruins. A wall can conceal the way through.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-caria-manor-walkthrough/"),
        "other": ("Gamer Guides", "https://www.gamerguides.com/elden-ring/guide/liurnia-of-the-lakes/locations/how-to-find-and-complete-the-kingsrealm-ruins-in-liurnia/")
    },
    "08": {
        "name": "Academy of Raya Lucaria", "inside": "03",
        "trail": "Sealed entrance", "gate": "I have the key for the blue seal in the lake.",
        "clue": "Have you reached the entrance behind the blue seal?",
        "hint": "The southern gate accepts the Academy Glintstone Key. Look for a clue beside the seal if you need it.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-how-to-enter-south-raya-lucaria-gate/")
    },
    "09": {
        "name": "Altus Plateau", "art": "plateau", "from": "03",
        "trail": "High road", "gate": "I have both halves for the northern lift or cleared the passage at the top of the ravine.",
        "clue": "Have you emerged onto the high ground north of the lake?",
        "hint": "The Grand Lift of Dectus and the Ruin-Strewn Precipice are two routes up from Liurnia. The next paths head west and east.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-altus-plateau-walkthrough/"),
        "other": ("RPG Site", "https://www.rpgsite.net/feature/12467-elden-ring-grand-lift-of-dectus-how-to-get-the-medallions-to-use-the-lift-or-skip-it-entirely")
    },
    "10": {
        "name": "Mt. Gelmir", "art": "gelmir", "from": "09",
        "trail": "Western ascent", "clue": "Have you reached the volcanic slopes west of the plateau?",
        "hint": "Beyond the rope bridge, look for ladders along the cliffs. A large residence here has optional requests worth checking before its boss.",
        "guide": ("Prima Games", "https://primagames.com/tips/elden-ring-how-to-get-to-volcano-manor-answered")
    },
    "11": {
        "name": "Volcano Manor", "inside": "10",
        "trail": "Mountain residence", "clue": "Have you reached the residence on the mountain?",
        "hint": "Look closely at the walls in the side rooms off the hall. Explore and check on the residents before finishing the boss fight.",
        "step": "manor", "title": "Before the manor boss",
        "guide": ("PC Gamer", "https://www.pcgamer.com/elden-ring-volcano-manor-quest/"),
        "other": ("SegmentNext", "https://segmentnext.com/elden-ring/quests/rya")
    },
    "12": {
        "name": "Leyndell", "art": "leyndell", "from": "09",
        "trail": "Eastern ramparts", "gate": "I can pass the seal into the city beyond the outer wall.",
        "clue": "Have you entered the city proper, beyond the outskirts?",
        "hint": "Check for a missable weapon before moving too far along the main story.",
        "step": "capital", "title": "Before leaving the capital",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-leyndell-royal-capital-walkthrough/")
    },
    "13": {
        "name": "Mountaintops of the Giants", "art": "snow", "from": "12",
        "trail": "Mountain pass", "gate": "I received the medallion for the lift after the capital.",
        "clue": "Did you take the main lift into the mountains?",
        "hint": "The Grand Lift of Rold has another use. Look at the descriptions of any medallion halves you find.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-mountaintops-of-the-giants-walkthrough/"),
        "other": ("Gamer Guides", "https://www.gamerguides.com/elden-ring/database/items/key-items/rold-medallion")
    },
    "14": {
        "name": "Crumbling Farum Azula", "art": "farum", "from": "13",
        "trail": "Beyond the forge", "gate": "I took the main story path onward from the forge.",
        "clue": "Did the event at the forge take you to a new area?",
        "hint": "If you care about the pickup in the capital, double-check it before the final boss of this area.",
        "step": "capital", "title": "Before the final fight here",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-how-to-reach-crumbling-farum-azula/")
    },
    "15": {
        "name": "Consecrated Snowfield", "art": "frost", "from": "13",
        "trail": "Hidden pass", "gate": "I have both halves of the secret medallion for the lift.",
        "clue": "Have you reached the open snow beyond the hidden passage?",
        "hint": "Look for a puzzle in the town in the north. Completing it opens a way onward.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-how-to-reach-west-of-mountaintops-of-the-giants/")
    },
    "16": {
        "name": "Miquella’s Haligtree", "art": "canopy", "from": "15",
        "trail": "Sealed waygate", "gate": "I solved the puzzle in the northern town and opened the waygate.",
        "clue": "Have you crossed the waygate above the stairs?",
        "hint": "The waygate in Ordina leads to the canopy. Take care on narrow branches.",
        "guide": ("PowerPyx", "https://www.powerpyx.com/elden-ring-how-to-reach-elphael-miquellas-haligtree/")
    }
}
