# ChatGPT wrote checks for Anthony's opening, routes and decision rules.
import pytest
from app import app
from checkpoints import check_route, checkpoints
from discovery import valid_history
from places import places


@pytest.fixture
def client():
    return app.test_client()


def record(client, *steps):
    for step in steps:
        response = client.post("/record/" + step, follow_redirects=True)
        assert response.status_code == 200
    return client.get("/").get_data(as_text=True)


def test_fresh_journey(client):
    page = client.get("/").get_data(as_text=True)
    assert "Limgrave" in page
    assert page.count('class="mystery"') == 2
    assert "Eastern road" in page and "Northern road" in page
    for code, place in places.items():
        if code != "01":
            assert place["name"] not in page
            if "art" in place:
                assert place["art"] + ".svg" not in page


def test_caelid_adds_underground_lead(client):
    page = record(client, "02")
    assert "Caelid" in page and "Underground passage" in page
    assert 'href="#trail-05"' in client.get("/?highlight=02").get_data(as_text=True)
    assert 'id="trail-05"' in page
    assert "Siofra" not in page and "Liurnia" not in page
    assert "Siofra River" in record(client, "05")


def test_early_well_counts_once(client):
    assert b"Underground passage" in client.get("/region/01").data
    page = record(client, "05", "02", "05")
    assert page.count('href="/region/05"') == 1
    assert "Underground passage" not in page
    assert "Deep Siofra Well" not in page


def test_local_area_does_not_become_a_region(client):
    page = record(client, "04")
    assert "Weeping Peninsula" not in page
    assert b"Weeping Peninsula" in client.get("/region/01").data
    assert b"Bridge of Sacrifice" in client.get("/region/04").data


def test_academy_key_and_manor(client):
    record(client, "03", "08", "07")
    lake = client.get("/region/03").get_data(as_text=True)
    assert "Caria Manor" in lake
    assert "Academy of Raya Lucaria" not in lake
    assert 'action="/record/08"' not in lake
    response = client.post("/record/g08")
    assert response.location == "/region/03#trail-08"
    assert b'Sealed entrance' in client.get("/region/03").data
    record(client, "08")
    assert b"Academy of Raya Lucaria" in client.get("/region/03").data


def test_no_skipping_late_destinations(client):
    page = record(client, "g16", "16", "14", "15", "g12", "99", "11")
    assert "Haligtree" not in page and "Sealed waygate" not in page
    assert b"No information yet" in client.get("/region/16").data
    assert b"No information yet" in client.get("/region/g16").data
    assert client.get("/check/14").status_code == 303
    assert client.get("/record/03").status_code == 405


def test_secret_route(client):
    page = record(client, "03", "g09", "09", "g12", "12", "g13", "13", "g15", "15")
    assert "Haligtree" not in page and "Sealed waygate" not in page
    page = record(client, "g16")
    assert "Sealed waygate" in page and "Haligtree" not in page
    assert "Haligtree" in record(client, "16")
    client.post("/undo", data={"last": "16"})
    assert b"Haligtree" not in client.get("/").data


def test_undo_and_reset(client):
    record(client, "02", "03")
    client.post("/undo", data={"last": "02"})
    assert b"Liurnia" in client.get("/").data
    client.post("/undo", data={"last": "03"})
    page = client.get("/").data
    assert b"Liurnia" not in page and b"Caelid" in page
    client.post("/reset")
    test_fresh_journey(client)


def test_every_route_opens(client):
    history = []
    for code, area in places.items():
        if "gate" in area:
            history.append("g" + code)
        history.append(code)
    record(client, *history)
    assert valid_history(history) == history
    for code, area in places.items():
        response = client.get("/region/" + code)
        assert area["name"] in response.get_data(as_text=True)
        assert area["guide"][1] in response.get_data(as_text=True)
        if "step" in area:
            assert client.get("/check/" + code).status_code == 200
            data = {"action": "No", "collected": "No"}
            result = client.post("/check/" + code, data=data)
            assert result.status_code == 200
            for url in checkpoints[area["step"]]["sources"].values():
                assert url in result.get_data(as_text=True)


def test_manor_caution(client):
    record(client, "03", "g09", "09", "10", "11")
    manor = client.get("/region/11").get_data(as_text=True)
    assert "unfinished requests" in manor and "Rykard" not in manor
    before = client.post("/check/11", data={"action": "No", "collected": "No"})
    assert b"Pause before proceeding" in before.data
    after = client.post("/check/11", data={"action": "Yes", "collected": "No"})
    assert b"Check what remains" in after.data
    assert b"Route closed" not in after.data


def test_shared_pickup():
    assert places["12"]["step"] == places["14"]["step"] == "capital"
    assert places["03"]["step"] != places["12"]["step"]


def test_hint_when_unsure(client):
    record(client, "03")
    data = {"action": "No", "collected": "Unsure"}
    reply = client.post("/check/03", data=data).get_data(as_text=True)
    assert "Check your progress" in reply
    assert checkpoints["handoff"]["hint"] in reply
    assert "<details open" not in reply


def test_decisions():
    record = checkpoints["capital"]
    assert check_route(record, "No", "No")[0] == "Pause before proceeding"
    assert check_route(record, "Yes", "No")[0] == "Route closed this run"
    for action in ["No", "Yes", "Unsure"]:
        assert check_route(record, action, "Yes")[0] == "Collected this run"
        assert check_route(record, action, "Unsure")[0] == "Check your progress"
    assert check_route(record, "Unsure", "No")[0] == "Check your progress"
    example = record.copy()
    example["conflict"] = True
    assert check_route(example, "Yes", "No")[0] == "Guides disagree"


def test_unknown_and_invalid(client):
    assert b"No information yet" in client.get("/region/other").data
    record(client, "03")
    assert client.post("/check/03", data={"action": "maybe"}).status_code == 400


def test_leave_limgrave(client):
    from limgrave import review
    warning, stops = review({})
    assert "stop when your opponent yields" in warning
    assert len(stops) == 3
    warning, stops = review({"cave": "spared", "visitor": "absent", "flask": "got", "blade": "skip"})
    assert "spared" in warning
    assert len(stops) == 1
    assert "backup shop" in stops[0][1]
    warning, stops = review({"cave": "dead", "visitor": "got", "flask": "got", "blade": "skip"})
    assert "ended" in warning
    assert stops == []


def test_limgrave_notes_and_reset(client):
    from limgrave import leads
    page = client.get("/region/01").get_data(as_text=True)
    for key, lead in leads.items():
        assert 'action="/limgrave/' + key + '"' in page
        for source in lead["sources"].values():
            assert source in page
    saved = client.post("/limgrave/blade", data={"answer": "skip"})
    assert saved.status_code == 303
    assert saved.location.endswith("?focus=blade#lead-blade")
    assert b"Skipped for now" in client.get("/region/01").data
    client.post("/limgrave/blade", data={"answer": "open"})
    assert b"Skipped for now" not in client.get("/region/01").data
    client.post("/limgrave/visitor", data={"answer": "absent"})
    assert b"No visitor?" in client.get("/region/01").data
    client.post("/reset")
    assert b"0 of 4 answered" in client.get("/region/01").data


def test_cave_decision_follows_player(client):
    client.post("/limgrave/cave", data={"answer": "spared"})
    assert b"No information yet" in client.get("/region/11").data
    assert b"Volcano Manor" not in client.get("/region/01").data
    record(client, "03", "g09", "09", "10", "11")
    assert b"extra assignment" in client.get("/region/11").data
    client.post("/limgrave/cave", data={"answer": "dead"})
    page = client.get("/region/11").data
    assert b"other residents" in page and b"extra assignment" not in page
    client.post("/undo", data={"last": "11"})
    assert b"cave quest ended" in client.get("/region/01").data


def test_invalid_limgrave_answers(client):
    from limgrave import read_notes
    assert read_notes("cave-spared.blade-dead.unknown-got.skip") == {"cave": "spared"}
    assert client.post("/limgrave/blade", data={"answer": "spared"}).status_code == 400
    assert client.post("/limgrave/other", data={"answer": "got"}).status_code == 400
    assert client.post("/limgrave/cave").status_code == 400
    assert b"0 of 4 answered" in client.get("/region/01").data
