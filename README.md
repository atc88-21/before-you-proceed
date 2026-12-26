# Before You Proceed

A loot and quest tracker for Limgrave and the Weeping Peninsula in Elden Ring. A player coming back after a few days can search a place, see what they missed, check what they have and pick up a quest where they left off.

## What changed after trying the prototype

The first design let players reveal regions and ask for hints one at a time. When I opened Limgrave, I could tell where I was, but I couldn't record what I had picked up or figure out what I still needed. I wanted to start with the two questions I actually had when I came back to the game. What did I miss? Where did I leave off? The checklist now opens immediately, with a separate filter for the Weeping Peninsula.

The original requirements described 11 main regions, five local areas and three checks for a handoff, a weapon pickup and unfinished requests. This version covers a smaller part of the game in more detail. The discovery map and those three decision screens are outside this release.

The original goal of remembering progress still matters. A player can check off a reward in the quest log or the loot list and see the same result in both places. Finishing a fight and confirming a pickup are separate steps. Item names and broad areas are visible so you can spot what you missed. Item directions open when you ask for a hint or mark a pickup as found. Each new quest step starts with its instructions hidden.

## Run the app

Use Python 3.11 and open Terminal in the unzipped project folder. With Anaconda, create a new environment once or activate an existing one.

```sh
conda create -n limgrave-env python=3.11
conda activate limgrave-env
python -m pip install -r requirements.txt
python -m pytest
python -m flask --app app run --port 5051
```

Open [the tracker](http://127.0.0.1:5051/). Keep Terminal running while you use it. Press Control+C to stop the server. Next time, activate the environment and run the Flask command from the same folder.

The app runs without a game account, API key or database. To make the optional offline copy, run `python -m export_html`. This writes or replaces `Limgrave-Tracker.html` in the project folder. It uses the same page and data as Flask. Back up your progress before changing versions or addresses.

## A quick walkthrough

1. Search for **Gatefront**. Use **Show hint** on the Whetstone Knife to see its location and directions. Hide the hint and check the item off. Its details open automatically.
2. Clear the search. In **Quest log**, select **Blaidd**. Use **Reveal hint** if you need the current instructions. Choose **Complete step** to advance. The next hint stays closed. If you advance by mistake, use **Undo**.
3. Check a quest pickup in **Loot tracker**. When the quest reaches that pickup it skips the step you already recorded. Completing a pickup step in the quest also checks the item in the loot list.
4. Add a reminder in **My notes** and refresh. Your progress and notes stay in this browser. When you finish a character's local steps, you can open an optional story link.
5. Use **Log unlisted item** only for a discovery missing from the list. Leave **Already found** unchecked for a future pickup. Use **My entries** to edit or remove it.
6. Try **Irina & Edgar**. Completing the fight at Castle Morne leaves the Grafted Blade Greatsword unchecked until you confirm you collected it. If you already checked it off in the loot list, the quest skips that pickup. Finish the local steps to unlock an optional lead about Hyetta.

7. Check off two Golden Seeds in different places. Open **Collection** and search for "Golden Seed". Both locations share one total. Set it to zero after you spend the seeds and check that both places are still marked as found in **Loot tracker**.
8. In **Collection**, choose **Weapons** to see the classes you have found. Select a pickup location to return to the corresponding entry in **Loot tracker**.

## How Collection works

- Only checked items appear, including personal entries and rewards collected in **Quest log**. New quest instructions stay hidden. Search by name, class or location.
- Weapons are grouped by class. Other finds use broader groups such as Armor, Key items and Reusable items. When logging a personal weapon, choose its class or leave it under Other weapons.
- Use the plus and minus buttons or type a whole number to set the amount on hand. Use zero for a used or sold item. Uncheck the pickup in **Loot tracker** to correct an accidental discovery.
- Each newly checked location adds one. If a drop contains several copies, adjust the total yourself. Unchecking the last location removes the entry and its saved total. Older backups start with one per checked location.
- **Backup** includes your quantities. To keep them, restore in a version with the Collection tab.

## Coverage and progress

- 116 selected pickups across six mainland areas (81) and the Weeping Peninsula (35). Coverage includes Castle Morne and the approach to Stormveil. The interior of Stormveil and some drops, shop items and consumables are outside the list. Area labels are for grouping nearby stops.
- 13 local checklists for quests and encounters. Completion means you checked the listed local steps. Some characters continue their stories in other regions. Alternate paths and skipped meetings can change what is available, so use the notes field for exceptions.
- The total at the top counts pickup locations including custom entries. Collection combines finds with the same type and name into one entry. A checked item means you obtained it at least once, even if you later used it.
- You mark everything manually. The tracker cannot read a game save. It stores one playthrough in the current browser using local storage. Use the same address and port each time. Clearing site data can erase progress. The old discovery prototype has separate storage.
- Use **Backup** → **Download backup** to save a JSON copy before changing devices, moving the HTML file or switching to the Flask app. In the new copy, choose **Backup** → **Restore from file** and select the JSON file. Confirm only if you want to replace the current progress. Never put a personal backup in a public repository.

## How the code works

In `catalog.py`, Python's `load_catalog()` reads `loot.csv`, checks for duplicate IDs and builds the area and item filters. `connect_quests()` matches pickup IDs to quest steps. For example, the sword and its pickup step both use `grafted`. The fight uses `leonine`. An optional discovery like Ambush Shard links to Sellen without completing a step.

In `app.py`, Flask calls `load_catalog()` and passes the results to `templates/index.html`. Python also supplies the broad item groups and weapon classes. The browser runs `static/tracker.js` to filter the list, reveal hints, group checked pickups and save quantities, checkmarks, notes and personal entries. The offline copy runs that same JavaScript after Python has built the page.

Run `python -m pytest` for the catalog, route and template checks in `test/tracker_test.py`. GitHub Actions runs the same checks on pushes and pull requests when enabled. Use the walkthrough above to check browser interactions.

## Future plans for a build planner

I want to add weapon descriptions, stat requirements, scaling, upgrade levels, affinities and status buildup. Each entry would include its source and game version. The first useful comparison would be between two weapons I already own, using my current stats and a fixed number of levels to spend.

Eventually I want to use that data for min/maxing. The planner would explain what I gain and give up with each option, and let me keep undiscovered gear hidden. These are examples of questions I'd like it to handle in a future version.

- “I want an OP build.” Ask about level, play style and PvE or PvP before recommending gear.
- “I've put a lot of points into Strength. What should I level next?” Compare the benefits of another point against alternatives.
- “I want to build around this weapon.” Start with its requirements, then compare ways to support it.
- “Can I combine frostbite and bleed without katanas?” Filter out katanas before comparing options.

The current tracker records equipment and quest progress. It doesn't calculate damage or recommend builds.

## Credits and references

Anthony Castiello proposed Before You Proceed, tried the earlier versions, identified the empty starting area and chose the Limgrave checklist, personal entries and quest log as the first release. He also specified the one-step quest view, optional hints, lore links, the Weeping Peninsula expansion, the Collection view with editable amounts and the long-term build planner idea. ChatGPT researched the game guides, compiled the data, wrote the Python, HTML, JavaScript, CSS, artwork, tests and documentation, and adapted the test workflow from [the earlier course project](https://github.com/atc88-21/my-first-app).

The weapon classes use [Eldenpedia’s armament index](https://eldenring.wiki.gg/wiki/Armaments) and [GameLudens’ weapon list](https://gameludens.com/tool/eldenring/en/weapons/). The broader groupings are organizational choices for this tracker.

Open an item hint or a quest hint for the **Guide** or **Full guide** link. All 13 local questlines and 20 selected items also link to further reading from Eldenpedia, Lokey Lore or Kotaku. The Grafted Blade Greatsword links to [Lokey’s interpretation of the siege of Morne](https://lokeysouls.com/2024/05/17/fringefolk-rebellion/). The source list in `catalog.py` includes [EIP Gaming](https://eip.gg/elden-ring/guides/limgrave-walkthrough/), [Prima Games](https://primagames.com/gaming/all-limgrave-bosses-locations-and-drops-elden-ring-guide), [PowerPyx](https://www.powerpyx.com/elden-ring-weeping-peninsula-walkthrough/), Gamer Guides, Eldenpedia, Neoseeker, PC Gamer, Push Square and GamesRadar+. Guide and lore pages can reveal later events and require internet access. Game details are guide-based and have not been independently verified in a playthrough. This is an unofficial fan project.
