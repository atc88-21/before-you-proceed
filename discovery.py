# ChatGPT implemented Anthony's rule: only offer a place once a connecting route is known.
from places import places


def connected(code, found):
    area = places[code]
    if code == "05":
        # Either the early well or the later lead points to the same underground region.
        return "01" in found
    return area.get("inside", area.get("from")) in found


def available(code, found):
    if code in found or not connected(code, found):
        return False
    return "gate" not in places[code] or "g" + code in found


def valid_history(history):
    # Replay in order so stale links and invalid entries cannot skip a prerequisite.
    found = ["01"]
    for entry in history:
        if entry in found:
            continue
        if entry.startswith("g"):
            code = entry[1:]
            if code in places and "gate" in places[code] and connected(code, found):
                found.append(entry)
        elif entry in places and available(entry, found):
            found.append(entry)
    return found


def trails(found, parent=None):
    # The home screen shows regions. Local stops appear inside their own region.
    cards = []
    for code, area in places.items():
        if code == "05" and parent == "01":
            cards.append(code)
            continue
        if code == "05" and "02" not in found and code not in found:
            continue
        if area.get("inside") == parent and (code in found or available(code, found)):
            cards.append(code)
    return cards
