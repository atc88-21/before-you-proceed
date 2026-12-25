"""Before You Proceed. ChatGPT wrote the Flask and template code for this version."""
from flask import Flask, render_template

from catalog import load_catalog


app = Flask(__name__)


@app.get("/")
def home():
    catalog = load_catalog()
    return render_template("index.html", **catalog)
