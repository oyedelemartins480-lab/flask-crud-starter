"""Minimal notes app: create, read, update, delete with Flask and SQLite."""
import secrets, sqlite3
from flask import Flask, abort, g, redirect, render_template_string, request, session

PAGE = """<!doctype html><meta name=viewport content="width=device-width"><title>Notes</title><h1>Notes</h1>
<form method=post action="/save"><input type=hidden name=token value="{{token}}">
<input type=hidden name=id value="{{edit.id if edit else ''}}">
<label>Note <input name=body required value="{{edit.body if edit else ''}}"></label> <button>Save note</button></form>
<ul>{% for n in notes %}<li>{{n.body}} <a href="/?edit={{n.id}}">edit</a>
<form method=post action="/delete/{{n.id}}" style=display:inline><input type=hidden name=token value="{{token}}">
<button>Delete</button></form></li>{% endfor %}</ul>"""


def create_app(database="notes.db"):
    app = Flask(__name__)
    app.secret_key = secrets.token_hex(16)

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database)
            g.db.row_factory = sqlite3.Row
            g.db.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, body TEXT NOT NULL)")
        return g.db

    @app.teardown_appcontext
    def close(_):
        if "db" in g:
            g.db.close()

    @app.before_request
    def csrf():
        session.setdefault("token", secrets.token_hex(16))
        if request.method == "POST" and request.form.get("token") != session["token"]:
            abort(400)

    @app.get("/")
    def index():
        edit = db().execute("SELECT * FROM notes WHERE id = ?", (request.args.get("edit"),)).fetchone()
        notes = db().execute("SELECT * FROM notes ORDER BY id DESC").fetchall()
        return render_template_string(PAGE, notes=notes, edit=edit, token=session["token"])

    @app.post("/save")
    def save():
        body, note_id = request.form["body"].strip(), request.form.get("id")
        if body:
            if note_id:
                db().execute("UPDATE notes SET body = ? WHERE id = ?", (body, note_id))
            else:
                db().execute("INSERT INTO notes (body) VALUES (?)", (body,))
            db().commit()
        return redirect("/")

    @app.post("/delete/<int:note_id>")
    def delete(note_id):
        db().execute("DELETE FROM notes WHERE id = ?", (note_id,))
        db().commit()
        return redirect("/")

    return app


if __name__ == "__main__":
    create_app().run()
