# Before You Proceed

An unofficial Elden Ring field guide for people who like finding things on their own. The planner starts in Limgrave. A player can ask for one clue, leave a destination hidden, or mark a place they have reached. Selected decisions have a separate check for missable rewards and quest steps.

## Check Limgrave first

On the Limgrave page, try **Ready to leave Limgrave?** before marking anything. A cave decision is different from an optional detour. The advice tells you which action matters. You can open a hint, check weapon requirements or look up the exact route separately.

- Record how the cave fight ended. When you discover the mountain residence, the same answer changes its follow-up note.
- If a nighttime visitor is missing, select **No visitor** for a second way to get the item.
- Try **Skip** on either optional pickup and review the remaining stops. Select **Still looking** to bring it back.
- The list covers four examples, not every quest. Leaving the region does not automatically fail these quests. The guide links on each card may contain spoilers.

## Run locally

Clone or download the repository and open Terminal in the folder containing `app.py` and `requirements.txt`. Install Anaconda or Miniconda if needed. For a new environment, run:

```sh
conda create -n proceed-env python=3.11
conda activate proceed-env
python -m pip install -r requirements.txt
```

On later visits, activate the environment again. Run these commands from the project folder:

```sh
python -m pytest
python -m flask --app app run --port 5050
```

Open [the planner](http://127.0.0.1:5050). Leave Terminal open and stop the server with Control+C when finished. If the port is busy, stop the previous server first. No API keys, accounts or environment variables are needed. The app and illustrations run locally. External guide links require internet access.

## Try the first few minutes

1. Start with Limgrave and two unnamed routes. Open **Eastern road**, then choose **Keep hidden**. Opening a clue does not count as a discovery.
2. Open **Limgrave**. The **Southern crossing** leads to a local area with its own page. Return to **All regions** to see that local areas stay inside their parent region.
3. Reveal **Eastern road**. An underground clue now appears on the home page, unless you already recorded that route in Limgrave. Refresh the page and check that the discovery remains.
4. Open **Northern road** and reveal the region. Compare the local clues with the travel milestones. Only confirm a milestone you have reached. The new card still needs your permission to show its name.
5. Choose **Check this decision**. Leave a question on **Unsure** and open **One hint**. The reward and detailed route stay folded until you ask for them.

**Undo last discovery** on the home page steps back through discoveries or travel confirmations. It leaves your decision answers intact. **Reset progress** asks before clearing both. A separate browser profile is useful for a demo if you want to preserve a playthrough.

## How it works

- `places.py` lists the 16 locations, route clues, travel requirements and guide links. Large regions appear on the home page. Five local areas have their own pages within a region.
- `discovery.py` checks the route history in order. A destination may need an earlier region, a travel milestone, or both. Two directions to the same underground area share one entry.
- `app.py` uses Flask to display the available cards, record discoveries and evaluate decisions. An unreached location has no usable direct link. Opening a clue sends no form until the player confirms.
- `limgrave.py` holds four starting leads and their guide links. Flask stores selected answers as short codes in the `byp_limgrave` cookie. Undoing a discovery leaves these answers alone. Reset progress clears them.
- `checkpoints.py` covers two individual rewards and one set of optional requests. Two regions refer to the same pickup, so updating it in one updates the other.
- `templates/` and `static/` provide the views, browser checklist, styles and original illustrations. Names and art for undiscovered regions stay out of the starting page. Optional hints and links on later pages can contain spoilers in the HTML source.
- `test/planner_test.py` checks the opening, prerequisites, undo, reset, hidden destinations and decision results. The included GitHub workflow runs these tests on pushes and pull requests when installed in a repository with Actions enabled.

## Progress and limits

The planner follows one playthrough in one browser. It uses a cookie called `byp_trails_v2` for discovery IDs and browser storage under `before-you-proceed-v1` for decision answers. Return to the same browser, address and port to keep earlier answers. The old version uses the same answer key, so resetting here also clears those saved answers at that address. Clearing site data or closing a private session can remove progress.

You mark what you have reached. The planner cannot read a game save. It models selected routes, so some shortcuts, alternate entrances, quest branches and rewards are absent. A missing warning does not guarantee that it is safe to proceed. The game conditions are guide-based and have not been independently reproduced in the game.

## Contributions and sources

Anthony Castiello proposed the region readiness check and the planner, defined the two mystery cards and nested locations, suggested the manor warning from his first playthrough, and specified optional reveals and memory across regions. His Colab trial identified an ambiguous instruction and a missing hint. ChatGPT researched the linked guides and wrote the Python implementation, templates, browser logic, styles, illustrations, tests and documentation. ChatGPT also wrote the Limgrave extension after Anthony found the opening area too empty. Sources appear with each entry. The workflow follows the earlier [course project](https://github.com/atc88-21/my-first-app).

Technical references include the [Flask quickstart](https://flask.palletsprojects.com/en/stable/quickstart/) and [MDN on local storage](https://developer.mozilla.org/en-US/docs/Web/API/Window/localStorage).

<details>
<summary>Game references and route notes (spoilers)</summary>

Each region links to its guides in Field notes. Decision results include their own sources. These are the main entries to check if a guide changes.

- Limgrave and its southern crossing use [EIP Gaming](https://eip.gg/elden-ring/guides/limgrave-walkthrough/) and [PowerPyx](https://www.powerpyx.com/elden-ring-weeping-peninsula-walkthrough/).
- The Caelid clue points back to the [Mistwood entrance](https://www.pcgamer.com/elden-ring-siofra-river-well-map-location/). The [Deep Siofra Well lift](https://eldenring.wiki.gg/wiki/Deep_Siofra_Well) first opens from below. Finding the early well also works.
- Liurnia’s handoff uses [PC Gamer](https://www.pcgamer.com/elden-ring-seluvis-quest-guide/) and [SegmentNext](https://segmentnext.com/elden-ring/items/fingerslayer-blade).
- The shared capital pickup uses [PowerPyx](https://www.powerpyx.com/elden-ring-trophy-guide-roadmap/) for the cutoff and [PC Gamer](https://www.pcgamer.com/elden-ring-bolt-of-gransax-location/) for the location.
- The manor check links [PC Gamer](https://www.pcgamer.com/elden-ring-volcano-manor-quest/), [Eldenpedia](https://eldenring.wiki.gg/wiki/Serpentbone_Blade) and [SegmentNext](https://segmentnext.com/elden-ring/quests/rya). Outstanding requests and already accepted letters may have different outcomes.
- The hidden late route uses [PowerPyx](https://www.powerpyx.com/elden-ring-how-to-reach-elphael-miquellas-haligtree/).

</details>
