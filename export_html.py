"""Build the offline edition from the Flask page. ChatGPT wrote this exporter."""
from base64 import b64encode
from pathlib import Path

from app import app


ROOT = Path(__file__).resolve().parent


def make_html():
    """Put the stylesheet, landscape and script inside a copy of the home page."""
    with app.test_client() as client:
        response = client.get("/")
        if response.status_code != 200:
            raise RuntimeError("The tracker did not load")
        page = response.get_data(as_text=True)

    assets = ROOT / "static"
    image = b64encode((assets / "limgrave.svg").read_bytes()).decode("ascii")
    css = (assets / "style.css").read_text(encoding="utf-8")
    css = css.replace("/static/limgrave.svg", "data:image/svg+xml;base64," + image)
    script = (assets / "tracker.js").read_text(encoding="utf-8")

    page = page.replace('<link rel="stylesheet" href="/static/style.css">', f"<style>{css}</style>")
    page = page.replace('<script src="/static/tracker.js"></script>', f"<script>{script}</script>")
    if "/static/" in page:
        raise ValueError("An asset still needs a local server")
    return page


if __name__ == "__main__":
    output = ROOT / "Limgrave-Tracker.html"
    output.write_text(make_html(), encoding="utf-8")
    print("Saved", output)
