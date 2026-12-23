"""TaskFlow (Jira Demo) uygulama girişi: veritabanı, oturum ve task rotaları.

Bu dosya yalnızca bağlar; iş kuralları Flask'tan bağımsız modüllerdedir:
task_flow.py (task akışı), defect_flow.py (defect akışı), security.py (güvenlik),
defects.py / reporting.py (rota grupları, register deseni).
"""
import os
import sqlite3
from functools import wraps

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

import defect_flow
import defects
import migrate
import reporting
import security
import seed
import task_flow
import timeutil

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("TASKFLOW_DB", os.path.join(BASE, "jira-demo.db"))
app = Flask(__name__)
app.secret_key = security.resolve_secret_key(os.environ)          # B-02
app.jinja_env.filters["yerel"] = timeutil.to_local                # UTC -> yerel saat

# Eski adlar korunur (testler ve şablonlar bu adları kullanır).
STATUSES = task_flow.STATUSES
TRANSITIONS = task_flow.TRANSITIONS
DEFECT_FROM = task_flow.DEFECT_FROM
SEVERITIES = defect_flow.SEVERITIES
PRIORITIES = defect_flow.PRIORITIES
FIX_FROM = ("Açık", "İnceleniyor", "Tekrar Açıldı")


# ---------- DB ----------
def db():
    """İstek boyunca kullanılan veritabanı bağlantısını döndürür."""
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


@app.teardown_appcontext
def close_db(_):
    """İstek sonunda bağlantıyı kapatır."""
    d = g.pop("db", None)
    if d:
        d.close()


def init_db(with_demo=False):
    """Şemayı kurar/günceller, rolleri ve kullanıcıları ekler; istenirse örnek veriyi yükler."""
    con = sqlite3.connect(DB)
    migrate.upgrade(con)          # eski veritabanını güncel şemaya taşır
    with open(os.path.join(BASE, "schema.sql"), encoding="utf-8") as fh:
        con.executescript(fh.read())
    seed.ensure_roles(con)
    seed.ensure_users(con)
    if with_demo:                 # ilk çalıştırmada sabit proje + örnek veri (Issue #34)
        seed.seed_demo(con)
    con.commit()
    con.close()


def developer_ids():
    """Developer rolündeki kullanıcıların id kümesini döndürür."""
    return {r["id"] for r in db().execute("SELECT id FROM users WHERE role='developer'")}


def user_name(uid):
    """Kullanıcının tam adını döndürür; yoksa None."""
    if not uid:
        return None
    row = db().execute("SELECT full_name FROM users WHERE id=?", (uid,)).fetchone()
    return row["full_name"] if row else None


# ---------- Auth ----------
@app.before_request
def load_user():
    """Oturumdaki kullanıcıyı yükler; giriş yapılmamışsa giriş sayfasına yönlendirir."""
    g.user = None
    if session.get("uid"):
        g.user = db().execute("SELECT * FROM users WHERE id=?", (session["uid"],)).fetchone()
    if not g.user and request.endpoint not in ("login", "static"):
        return redirect(url_for("login"))
    return None


@app.route("/login", methods=["GET", "POST"])
def login():
    """Kullanıcı adı ve şifreyle giriş yapar."""
    if request.method == "POST":
        u = db().execute("SELECT * FROM users WHERE username=?",
                         (request.form.get("username", ""),)).fetchone()
        if u and check_password_hash(u["password_hash"], request.form.get("password", "")):
            session["uid"] = u["id"]
            return redirect(url_for("board"))
        flash("Kullanıcı adı veya şifre hatalı.")
    return render_template("login.html")


@app.route("/logout")
def logout():
    """Oturumu kapatır."""
    session.clear()
    return redirect(url_for("login"))


def roles(*allowed):
    """Rotayı verilen rollere (ve her zaman admin'e) açan dekoratör; diğerlerine 403."""
    def deco(f):
        """Rota fonksiyonunu rol kontrolüyle sarar."""
        @wraps(f)
        def wrapper(*a, **k):
            """İzinli rol değilse 403 döner, değilse rotayı çalıştırır."""
            if g.user["role"] not in allowed and g.user["role"] != "admin":
                abort(403)
            return f(*a, **k)
        return wrapper
    return deco


def allowed_moves(task):
    """Oturumdaki kullanıcının task için yapabileceği geçişleri döndürür."""
    return task_flow.allowed_task_moves(task["status"], g.user["role"],
                                        task["assignee_id"] == g.user["id"])


def log(task_id, frm, to, note=""):
    """Task geçmişine kayıt ekler."""
    db().execute("INSERT INTO history(task_id,user_id,from_status,to_status,note) "
                 "VALUES(?,?,?,?,?)", (task_id, g.user["id"], frm, to, note))


# ---------- Sayfalar ----------
@app.route("/")
def board():
    """Kanban panosu; ?mine=1 ile yalnızca kullanıcıya atanmış task'lar."""
    q = "SELECT t.*, u.full_name AS assignee FROM tasks t LEFT JOIN users u ON u.id=t.assignee_id"
    args = []
    if request.args.get("mine"):
        q += " WHERE t.assignee_id=?"
        args.append(g.user["id"])
    rows = db().execute(q + " ORDER BY t.id DESC", args).fetchall()
    cols = {s: [r for r in rows if r["status"] == s] for s in STATUSES}
    return render_template("board.html", cols=cols)


@app.route("/tasks/new", methods=["GET", "POST"])
@roles("admin")
def new_task():
    """Admin yeni task açar ve developer'a atar (B-05/B-06: sunucuda doğrulanır)."""
    devs = db().execute("SELECT * FROM users WHERE role='developer'").fetchall()
    if request.method == "POST":
        f = request.form
        errors = task_flow.validate_task_form(f, developer_ids())
        if errors:
            for msg in errors:
                flash(msg)
            return render_template("new_task.html", devs=devs), 400
        cur = db().execute(
            "INSERT INTO tasks(title,description,priority,assignee_id,creator_id) "
            "VALUES(?,?,?,?,?)",
            (f["title"].strip(), f.get("description", ""), f["priority"],
             f.get("assignee_id") or None, g.user["id"]))
        log(cur.lastrowid, None, "Development", "Task oluşturuldu")
        db().commit()
        return redirect(url_for("task", tid=cur.lastrowid))
    return render_template("new_task.html", devs=devs)


@app.route("/tasks/<int:tid>")
def task(tid):
    """Task detayı: defect'ler, geçmiş, geçiş ve defect formu."""
    d = db()
    t = d.execute("SELECT t.*, u.full_name AS assignee FROM tasks t "
                  "LEFT JOIN users u ON u.id=t.assignee_id WHERE t.id=?",
                  (tid,)).fetchone() or abort(404)
    rows = d.execute("SELECT d.*, u.full_name AS reporter FROM defects d "
                     "LEFT JOIN users u ON u.id=d.reporter_id WHERE task_id=? "
                     "ORDER BY d.id DESC", (tid,)).fetchall()
    hist = d.execute("SELECT h.*, u.full_name FROM history h "
                     "LEFT JOIN users u ON u.id=h.user_id WHERE task_id=? ORDER BY h.id DESC",
                     (tid,)).fetchall()
    devs = d.execute("SELECT * FROM users WHERE role='developer'").fetchall()
    can_defect = t["status"] in DEFECT_FROM and g.user["role"] in ("qa", "admin")
    modules = d.execute("SELECT * FROM modules ORDER BY name").fetchall()
    return render_template("task.html", t=t, defects=rows, hist=hist, moves=allowed_moves(t),
                           can_defect=can_defect, devs=devs, modules=modules,
                           severities=SEVERITIES, priorities=PRIORITIES)


def _defects_touched(tid, kind):
    """Task geçişinin etkileyeceği defect id'lerini döndürür (Issue #16/#19)."""
    if kind == "fix":
        sql = "SELECT id FROM defects WHERE task_id=? AND status IN (?,?,?)"
        return [r["id"] for r in db().execute(sql, (tid, *FIX_FROM))]
    if kind == "retest":
        sql = "SELECT id FROM defects WHERE task_id=? AND status<>'Kapandı'"
        return [r["id"] for r in db().execute(sql, (tid,))]
    return []


@app.post("/tasks/<int:tid>/move")
def move(tid):
    """Task'ı bir sonraki duruma geçirir; bağlı defect'lere not işlenir (Issue #16/#19)."""
    t = db().execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone() or abort(404)
    target = request.form.get("target", "")
    if target not in allowed_moves(t):
        abort(403)
    note = (request.form.get("note") or "").strip()
    kind = defect_flow.task_move_note_kind(t["status"], target)
    touched = _defects_touched(tid, kind)
    if touched:
        rule_target = "Test Bekliyor" if kind == "fix" else "Kapandı"
        errors = defect_flow.validate_move_note(rule_target, note)
        if errors:
            for msg in errors:
                flash(msg + " (Bu geçiş açık defect'leri etkiliyor; not onlara işlenir.)")
            return redirect(url_for("task", tid=tid))
    d = db()
    for did in touched:
        if kind == "fix":
            d.execute("UPDATE defects SET status='Test Bekliyor' WHERE id=?", (did,))
            defects.record_fix(d, did, note)
        else:
            d.execute("UPDATE defects SET status='Kapandı', closed_at=CURRENT_TIMESTAMP "
                      "WHERE id=?", (did,))
            defects.record_retest(d, did, g.user["id"], "Geçti", note)
    d.execute("UPDATE tasks SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
              (target, tid))
    if target == "Live":          # B-07: f-string yerine ayrı, parametreli sorgu
        d.execute("UPDATE tasks SET live_at=CURRENT_TIMESTAMP WHERE id=?", (tid,))
    log(tid, t["status"], target, note)
    d.commit()
    return redirect(url_for("task", tid=tid))


@app.post("/tasks/<int:tid>/assign")
@roles("admin")
def assign(tid):
    """Task'ın atanan developer'ını değiştirir (B-06 rol kontrolü, B-10 isimli geçmiş)."""
    t = db().execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone() or abort(404)
    who = (request.form.get("assignee_id") or "").strip()
    if not task_flow.valid_assignee(who, developer_ids()):
        abort(400)
    new_id = int(who) if who else None
    db().execute("UPDATE tasks SET assignee_id=? WHERE id=?", (new_id, tid))
    log(tid, None, None, task_flow.assign_note(user_name(t["assignee_id"]), user_name(new_id)))
    db().commit()
    return redirect(url_for("task", tid=tid))


security.register(app)                                            # B-04
defects.register(app, db, log, roles)
reporting.register(app, db)


if __name__ == "__main__":
    init_db(with_demo=os.environ.get("TASKFLOW_SEED", "1") != "0")
    app.run(debug=security.debug_enabled(os.environ))             # B-03
