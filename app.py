# ChatGPT built this prototype from Anthony's player flow and spoiler decisions.
# Flask patterns: https://flask.palletsprojects.com/en/stable/quickstart/
from flask import Flask, request, render_template, redirect, url_for
from checkpoints import checkpoints, check_route
from places import places
from discovery import trails, valid_history

app = Flask(__name__)
cookie = "byp_trails_v2"
answers = ["No", "Yes", "Unsure"]


def history():
    return valid_history(request.cookies.get(cookie, "").split("."))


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
    return dict(found=found, places=places)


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
    return remember(["01"], url_for("home"))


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
    return render_template("region.html", code=code, area=area, gates=gates,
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
