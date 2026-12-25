# ChatGPT built this prototype from Anthony's player flow and spoiler decisions.
# Flask patterns: https://flask.palletsprojects.com/en/stable/quickstart/
from flask import Flask, request, render_template, redirect, url_for
from checkpoints import checkpoints, check_route
from places import places
from discovery import trails, valid_history
from limgrave import leads, read_notes, review

app = Flask(__name__)
cookie = "byp_trails_v2"
answers = ["No", "Yes", "Unsure"]


def history():
    return valid_history(request.cookies.get(cookie, "").split("."))


def limgrave_notes():
    return read_notes(request.cookies.get("byp_limgrave", ""))


def remember(found, destination):
    response = redirect(destination, code=303)
    # Only short discovery IDs go into this cookie, never names or game data.
    response.set_cookie(cookie, ".".join(found), max_age=31536000,
                        httponly=True, samesite="Lax")
    return response


@app.after_request
def fresh_pages(response):
    if response.mimetype == "text/html":
        response.headers["Cache-Control"] = "no-store"
    return response


@app.context_processor
def journal():
    found = history()
    return dict(found=found, places=places, notes=limgrave_notes())


@app.route("/")
def home():
    found = history()
    cards = trails(found)
    known = [code for code in cards if code in found]
    unknown = [code for code in cards if code not in found]
    new_clues = []
    if request.args.get("highlight") == found[-1]:
        previous = trails(found[:-1])
        new_clues = [code for code in unknown if code not in previous]
    return render_template("home.html", known=known, unknown=unknown, new_clues=new_clues)


@app.post("/record/<entry>")
def record(entry):
    found = history()
    updated = valid_history(found + [entry])
    if updated == found:
        return redirect(url_for("home"), code=303)
    code = entry.lstrip("g")
    area = places[code]
    if entry.startswith("g"):
        parent = area.get("inside", area.get("from"))
        destination = url_for("region", code=parent, _anchor="trail-" + code)
    elif area.get("inside"):
        destination = url_for("region", code=code)
    else:
        destination = url_for("home", highlight=code)
    return remember(updated, destination)


@app.post("/undo")
def undo():
    found = history()
    if len(found) > 1 and request.form.get("last") == found[-1]:
        found.pop()
    return remember(found, url_for("home"))


@app.post("/reset")
def reset():
    response = remember(["01"], url_for("home"))
    response.delete_cookie("byp_limgrave")
    return response


@app.post("/limgrave/<key>")
def update_note(key):
    answer = request.form.get("answer")
    if key not in leads or answer not in leads[key]["options"]:
        return render_template("unknown.html", title="Check your answer",
                               message="Choose one of the options on the card."), 400

    notes = limgrave_notes()
    if answer == "open":
        notes.pop(key, None)
    else:
        notes[key] = answer

    # Return to the card without resubmitting the form on refresh.
    destination = url_for("region", code="01", focus=key, _anchor="lead-" + key)
    response = redirect(destination, code=303)
    saved = ".".join(item + "-" + state for item, state in notes.items())
    response.set_cookie("byp_limgrave", saved, max_age=31536000,
                        httponly=True, samesite="Lax")
    return response


@app.route("/region/<code>")
def region(code):
    found = history()
    if code not in places or code not in found:
        title, message = check_route(None, None, None)
        return render_template("unknown.html", title=title, message=message)
    area = places[code]
    gates = {}
    for key, location in places.items():
        if code in (location.get("inside"), location.get("from")) and "gate" in location:
            if "g" + key not in found:
                gates[key] = location["gate"]
    nearby = [key for key in trails(found) if places[key].get("from") == code]
    focus = request.args.get("focus")
    if focus not in leads and focus != "review":
        focus = None
    return render_template("region.html", code=code, area=area, gates=gates,
                           leads=leads, focus=focus, summary=review(limgrave_notes()),
                           local=trails(found, code), nearby=nearby)


@app.route("/check/<code>", methods=["GET", "POST"])
def check(code):
    area = places.get(code)
    if code not in history() or not area or "step" not in area:
        return redirect(url_for("home"), code=303)
    rule = checkpoints[area["step"]]
    if request.method == "GET":
        return render_template("check.html", area=area, code=code, record=rule,
                               answers=answers)

    action = request.form.get("action")
    collected = request.form.get("collected")
    if action not in answers or collected not in answers:
        return render_template("unknown.html", title="Check your answers",
                               message="Select No, Yes or Unsure for both questions."), 400
    title, message = check_route(rule, action, collected)
    return render_template("result.html", code=code, area=area, record=rule,
                           title=title, message=message, action=action, collected=collected)
