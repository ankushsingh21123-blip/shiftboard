"""ShiftBoard: full-stack shift scheduler (Flask API + SQLite + single-page frontend).

Add staff shifts with a day, start and end hour, reject overlaps for the same
person, and show a weekly coverage summary per day. Synthetic demo only.
AI-assisted practice project.
"""
import os
import sqlite3
from flask import Flask, g, jsonify, request, Response
from page import PAGE

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path or os.environ.get("SHIFTBOARD_DB", "/tmp/shiftboard.db")

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
            g.db.executescript(
                "CREATE TABLE IF NOT EXISTS shifts(id INTEGER PRIMARY KEY, person TEXT NOT NULL, day TEXT NOT NULL, start INTEGER NOT NULL, end INTEGER NOT NULL);")
        return g.db

    @app.teardown_appcontext
    def close(_e):
        c = g.pop("db", None)
        if c is not None:
            c.close()

    def err(m, code=400):
        return jsonify({"error": m}), code

    def overlaps(a_start, a_end, b_start, b_end):
        return a_start < b_end and b_start < a_end

    def summary():
        out = []
        for d in DAYS:
            rows = db().execute("SELECT * FROM shifts WHERE day=? ORDER BY start", (d,)).fetchall()
            out.append({"day": d, "shifts": len(rows), "hours": sum(r["end"] - r["start"] for r in rows),
                        "people": sorted({r["person"] for r in rows})})
        return out

    @app.get("/")
    def index():
        return Response(PAGE, mimetype="text/html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "shiftboard"})

    @app.get("/api/shifts")
    def list_shifts():
        rows = db().execute("SELECT * FROM shifts ORDER BY day, start").fetchall()
        return jsonify({"shifts": [dict(r) for r in rows], "summary": summary()})

    @app.post("/api/shifts")
    def add_shift():
        d = request.get_json(silent=True) or {}
        person = str(d.get("person", "")).strip()
        day = str(d.get("day", "")).strip().title()[:3]
        start, end = d.get("start"), d.get("end")
        if not person or len(person) > 30:
            return err("person required (max 30 chars)")
        if day not in DAYS:
            return err("day must be one of " + ", ".join(DAYS))
        if not isinstance(start, int) or not isinstance(end, int) or not 0 <= start < end <= 24:
            return err("start and end must be whole hours with 0 <= start < end <= 24")
        for r in db().execute("SELECT start,end FROM shifts WHERE person=? AND day=?", (person.lower(), day)):
            if overlaps(start, end, r["start"], r["end"]):
                return err(f"{person} already works {r['start']:02d}:00-{r['end']:02d}:00 on {day}", 409)
        cur = db().execute("INSERT INTO shifts(person,day,start,end) VALUES (?,?,?,?)", (person.lower(), day, start, end))
        db().commit()
        row = db().execute("SELECT * FROM shifts WHERE id=?", (cur.lastrowid,)).fetchone()
        return jsonify(dict(row)), 201

    @app.delete("/api/shifts/<int:sid>")
    def delete_shift(sid):
        cur = db().execute("DELETE FROM shifts WHERE id=?", (sid,))
        db().commit()
        return (jsonify({"deleted": sid}) if cur.rowcount else err("not found", 404))

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
