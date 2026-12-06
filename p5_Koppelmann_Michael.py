# Michael Koppelmann Z23649817

"""Serve the comment board and store its posts in a local CSV file."""

import csv
import os
import re
import secrets
from datetime import datetime
from pathlib import Path
from threading import Lock

from flask import Flask, redirect, render_template, request, session, url_for


app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

COMMENTS_FILE = Path(__file__).with_name("comments.csv")
COMMENT_FIELDS = ("author", "datetime", "hashtags", "text")
# Keep reads, initialization, and appends from overlapping in this process.
_csv_lock = Lock()

SAMPLE_COMMENTS = (
    {
        "author": "Sam",
        "datetime": "02/05/2020 8:30AM",
        "hashtags": "#Heat,#NBA",
        "text": "Anyone watching the Heat game tonight?",
    },
    {
        "author": "Alice",
        "datetime": "02/05/2020 9:15AM",
        "hashtags": "#Clippers,#NBA",
        "text": 'My prediction: a close game, with a "big finish" in the fourth.',
    },
    {
        "author": "Julio",
        "datetime": "02/05/2020 12:05PM",
        "hashtags": "#Heat,#Clippers,#NBA",
        "text": "I'll catch the highlights after class.",
    },
)


def clean_hashtags(raw_hashtags):
    """Turn comma- or whitespace-separated tags into a CSV field."""
    # Splitting on runs of delimiters also trims whitespace around each tag.
    tags = re.split(r"[,\s]+", raw_hashtags)
    return ",".join(tag if tag.startswith("#") else f"#{tag}" for tag in tags if tag)


def format_timestamp(now):
    """Format a server timestamp with a 12-hour clock and no hour padding."""
    # Midnight and noon use 12 on a 12-hour clock.
    hour = now.hour % 12 or 12
    period = "AM" if now.hour < 12 else "PM"
    return f"{now:%m/%d/%Y} {hour}:{now.minute:02d}{period}"


def _initialize_comments_file():
    """Seed a new file while preserving any existing file."""
    try:
        # Exclusive creation keeps the sample rows from replacing saved posts.
        csv_file = COMMENTS_FILE.open("x", newline="", encoding="utf-8")
    except FileExistsError:
        return

    with csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=COMMENT_FIELDS)
        writer.writeheader()
        writer.writerows(SAMPLE_COMMENTS)


def load_comments():
    """Read the saved comments in their original posting order."""
    with _csv_lock:
        _initialize_comments_file()
        # DictReader uses the header row to name each field.
        with COMMENTS_FILE.open("r", newline="", encoding="utf-8") as csv_file:
            return list(csv.DictReader(csv_file))


def save_comment(author, hashtags, text):
    """Stamp and append a comment, then return the stored row."""
    with _csv_lock:
        _initialize_comments_file()
        comment = {
            "author": author,
            "datetime": format_timestamp(datetime.now()),
            "hashtags": clean_hashtags(hashtags),
            "text": text,
        }
        # Let DictWriter handle quotes, commas, and embedded line breaks.
        with COMMENTS_FILE.open("a", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(csv_file, fieldnames=COMMENT_FIELDS)
            writer.writerow(comment)
    return comment


def search_comments(query, author):
    """Return newest-first comments matching all terms and the author filter."""
    # Ignore a leading hash so a hashtag query can also match plain text.
    terms = [word.removeprefix("#") or word for word in query.casefold().split()]
    author_filter = author.strip().casefold()
    matches = []

    for comment in reversed(load_comments()):
        if author_filter not in comment["author"].casefold():
            continue
        searchable = f"{comment['text']} {comment['hashtags']}".casefold()
        if all(term in searchable for term in terms):
            matches.append(comment)

    return matches


@app.route("/", methods=("GET", "POST"))
def index():
    """Show recent posts or validate and save a submitted comment."""
    username = session.get("username", "")
    form_username = username
    hashtags = ""
    comment = ""
    error = None

    if request.method == "POST":
        form_username = request.form.get("username", "").strip()
        hashtags = request.form.get("hashtags", "")
        comment = request.form.get("comment", "")
        if form_username and comment.strip():
            save_comment(form_username, hashtags, comment)
            session["username"] = form_username
            # Refreshing the resulting GET should never resubmit the comment.
            return redirect(url_for("index"), code=303)
        error = "Enter a user name and a comment."

    return render_template(
        "index.html",
        username=username,
        form_username=form_username,
        hashtags=hashtags,
        comment=comment,
        comments=list(reversed(load_comments())),
        error=error,
    ), 400 if error else 200


@app.get("/search")
def search():
    """Show search results and keep the submitted filters in the form."""
    # Keep what the user typed for display while the helper normalizes matches.
    q = request.args.get("q", "")
    author = request.args.get("author", "")
    return render_template(
        "search.html", q=q, author=author, comments=search_comments(q, author)
    )


_initialize_comments_file()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
