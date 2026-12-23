"""Defect rotaları: liste/filtre, detay, durum geçişi, canlı defect, AI analizi.

Issue #28 (yaşam döngüsü), #29 (liste ve filtre), #31 (AI), #32 (canlı defect),
#16 (düzeltme notu), #19 (retest kaydı).
Rotalar ince tutulur; iş kuralları defect_flow.py ve ai.py içindedir.
"""
import json

from flask import abort, flash, g, redirect, render_template, request, url_for

import ai
from defect_flow import (DEFECT_STATUSES, ENVIRONMENTS, PRIORITIES, RETEST_RESULT,
                         SEVERITIES, allowed_defect_moves, note_kind, validate_defect_form,
                         validate_move_note)

PER_PAGE = 10
LIST_SELECT = ("SELECT d.*, t.title AS task_title, m.name AS module, a.full_name AS assignee "
               "FROM defects d JOIN tasks t ON t.id=d.task_id "
               "LEFT JOIN modules m ON m.id=d.module_id "
               "LEFT JOIN users a ON a.id=d.assignee_id")
DETAIL_SELECT = ("SELECT d.*, t.title AS task_title, t.status AS task_status, "
                 "m.name AS module, a.full_name AS assignee, r.full_name AS reporter "
                 "FROM defects d JOIN tasks t ON t.id=d.task_id "
                 "LEFT JOIN modules m ON m.id=d.module_id "
                 "LEFT JOIN users a ON a.id=d.assignee_id "
                 "LEFT JOIN users r ON r.id=d.reporter_id WHERE d.id=?")


def build_filters(args):
    """Sorgu parametrelerinden WHERE parçalarını ve değerlerini üretir.

    Yalnızca sabit SQL parçaları birleştirilir; kullanıcı girdisi her zaman '?' ile bağlanır.
    """
    clauses, params = [], []
    for key, column in (("status", "d.status"), ("severity", "d.severity"),
                        ("priority", "d.priority"), ("environment", "d.environment")):
        if args.get(key):
            clauses.append(column + "=?")
            params.append(args[key])
    for key, column in (("module", "d.module_id"), ("assignee", "d.assignee_id")):
        if args.get(key, "").isdigit():
            clauses.append(column + "=?")
            params.append(int(args[key]))
    q = (args.get("q") or "").strip()
    if q:
        clauses.append("(d.title LIKE ? OR d.description LIKE ?)")
        params += ["%" + q + "%"] * 2
    return clauses, params


def record_fix(d, defect_id, note):
    """Defect'in düzeltme notunu ve düzeltme zamanını yazar (Issue #16)."""
    d.execute("UPDATE defects SET fix_note=?, fixed_at=CURRENT_TIMESTAMP WHERE id=?",
              (note, defect_id))


def record_retest(d, defect_id, user_id, result, note):
    """Retest sonucunu retests tablosuna ekler (Issue #19)."""
    d.execute("INSERT INTO retests(defect_id,user_id,result,note) VALUES(?,?,?,?)",
              (defect_id, user_id, result, note))


def register(app, db, log, roles):
    """Defect rotalarını uygulamaya bağlar (app.py'dan çağrılır)."""

    def lookups():
        """Formlarda kullanılan sabit listeleri ve modülleri döndürür."""
        d = db()
        return {"modules": d.execute("SELECT * FROM modules ORDER BY name").fetchall(),
                "devs": d.execute("SELECT * FROM users WHERE role='developer'").fetchall()}

    @app.route("/project")
    def project_overview():
        """Sabit proje, modüller ve test senaryoları sayfası."""
        d = db()
        return render_template(
            "project.html",
            projects=d.execute("SELECT * FROM projects").fetchall(),
            modules=d.execute(
                "SELECT m.*, p.name AS project, (SELECT COUNT(*) FROM defects x "
                "WHERE x.module_id=m.id) AS defect_count FROM modules m "
                "JOIN projects p ON p.id=m.project_id ORDER BY m.id").fetchall(),
            scenarios=d.execute(
                "SELECT s.*, m.name AS module FROM test_scenarios s "
                "JOIN modules m ON m.id=s.module_id ORDER BY s.code").fetchall(),
            role_defs=d.execute("SELECT * FROM roles ORDER BY name").fetchall(),
            users=d.execute("SELECT username, full_name, role FROM users ORDER BY id").fetchall())

    @app.route("/defects")
    def defect_list():
        """Defect listesi: çoklu filtre, arama ve sayfalama."""
        clauses, params = build_filters(request.args)
        where = (" WHERE " + " AND ".join(clauses)) if clauses else ""
        d = db()
        total = d.execute("SELECT COUNT(*) FROM defects d" + where, params).fetchone()[0]
        pages = max(1, -(-total // PER_PAGE))
        raw_page = request.args.get("page", "1")
        page = min(max(int(raw_page) if raw_page.isdigit() else 1, 1), pages)
        rows = d.execute(LIST_SELECT + where + " ORDER BY d.id DESC LIMIT ? OFFSET ?",
                         params + [PER_PAGE, (page - 1) * PER_PAGE]).fetchall()
        args = {k: v for k, v in request.args.items() if k != "page" and v}
        return render_template("defects_list.html", rows=rows, total=total, page=page,
                               pages=pages, args=args, statuses=DEFECT_STATUSES,
                               severities=SEVERITIES, priorities=PRIORITIES,
                               environments=ENVIRONMENTS, **lookups())

    @app.route("/defects/<int:did>")
    def defect_detail(did):
        """Defect detayı: geçişler, düzeltme notu, retest kayıtları, AI analizi."""
        row = db().execute(DETAIL_SELECT, (did,)).fetchone() or abort(404)
        moves = allowed_defect_moves(row["status"], g.user["role"],
                                     row["assignee_id"] == g.user["id"])
        analysis = json.loads(row["ai_analysis"]) if row["ai_analysis"] else None
        retests = db().execute(
            "SELECT r.*, u.full_name FROM retests r LEFT JOIN users u ON u.id=r.user_id "
            "WHERE r.defect_id=? ORDER BY r.id DESC", (did,)).fetchall()
        note_required = bool(moves) and all(note_kind(m) for m in moves)
        return render_template("defect_detail.html", d=row, moves=moves, ai=analysis,
                               retests=retests, note_required=note_required,
                               can_analyze=g.user["role"] in ("admin", "qa", "developer"),
                               **lookups())

    @app.post("/defects/<int:did>/move")
    def defect_move(did):
        """Defect durumunu değiştirir; düzeltme/retest notunu kaydeder (#16/#19)."""
        row = db().execute("SELECT * FROM defects WHERE id=?", (did,)).fetchone() or abort(404)
        target = request.form.get("target", "")
        if target not in allowed_defect_moves(row["status"], g.user["role"],
                                              row["assignee_id"] == g.user["id"]):
            abort(403)
        note = (request.form.get("note") or "").strip()
        errors = validate_move_note(target, note)
        if errors:
            for msg in errors:
                flash(msg)
            return redirect(url_for("defect_detail", did=did))
        d = db()
        d.execute("UPDATE defects SET status=? WHERE id=?", (target, did))
        if target == "Test Bekliyor":
            record_fix(d, did, note)
            log(row["task_id"], None, None, f"Defect #{did} düzeltme notu: {note}")
        if target in RETEST_RESULT:
            record_retest(d, did, g.user["id"], RETEST_RESULT[target], note)
        if target == "Kapandı":
            d.execute("UPDATE defects SET closed_at=CURRENT_TIMESTAMP WHERE id=?", (did,))
        if target == "Tekrar Açıldı":
            d.execute("UPDATE defects SET closed_at=NULL WHERE id=?", (did,))
            task = d.execute("SELECT * FROM tasks WHERE id=?", (row["task_id"],)).fetchone()
            if task["status"] == "Retest":
                d.execute("UPDATE tasks SET status='Defect', updated_at=CURRENT_TIMESTAMP "
                          "WHERE id=?", (task["id"],))
                log(task["id"], "Retest", "Defect", f"Defect #{did} tekrar açıldı")
        log(row["task_id"], None, None, f"Defect #{did}: {row['status']} → {target}")
        d.commit()
        return redirect(url_for("defect_detail", did=did))

    @app.post("/defects/<int:did>/assign")
    @roles("admin")
    def defect_assign(did):
        """Defect'i bir developer'a atar (yalnızca developer kabul edilir)."""
        row = db().execute("SELECT * FROM defects WHERE id=?", (did,)).fetchone() or abort(404)
        who = request.form.get("assignee_id", "")
        if who:
            dev = db().execute("SELECT 1 FROM users WHERE id=? AND role='developer'",
                               (who,)).fetchone()
            if not dev:
                abort(400)
        db().execute("UPDATE defects SET assignee_id=? WHERE id=?", (who or None, did))
        log(row["task_id"], None, None, f"Defect #{did} ataması değiştirildi")
        db().commit()
        return redirect(url_for("defect_detail", did=did))

    @app.post("/defects/<int:did>/analyze")
    @roles("qa", "developer")
    def defect_analyze(did):
        """Defect metnini yapay zekayla analiz eder; hata olursa mesaj gösterir (#31)."""
        row = db().execute("SELECT * FROM defects WHERE id=?", (did,)).fetchone() or abort(404)
        modules = [m["name"] for m in db().execute("SELECT name FROM modules")]
        known = [(r["id"], r["title"]) for r in db().execute(
            "SELECT id, title FROM defects WHERE id<>? ORDER BY id DESC LIMIT 30", (did,))]
        try:
            result = ai.analyze(row["title"], row["description"] or "", modules, known)
        except ai.AIError as exc:
            flash(f"Yapay zeka analizi alınamadı: {exc}. Defect kaydı etkilenmedi.")
            return redirect(url_for("defect_detail", did=did))
        db().execute("UPDATE defects SET ai_analysis=? WHERE id=?",
                     (json.dumps(result, ensure_ascii=False), did))
        db().commit()
        return redirect(url_for("defect_detail", did=did))

    @app.post("/tasks/<int:tid>/defect")
    @roles("qa")
    def add_defect(tid):
        """QA task üzerinden defect açar; task Defect durumuna geçer."""
        t = db().execute("SELECT * FROM tasks WHERE id=?", (tid,)).fetchone() or abort(404)
        if t["status"] not in ("Testing", "Retest"):
            abort(403)
        f = request.form
        errors = validate_defect_form(f)
        assignee = f.get("assignee_id") or t["assignee_id"]
        if f.get("assignee_id") and not db().execute(
                "SELECT 1 FROM users WHERE id=? AND role='developer'",
                (f["assignee_id"],)).fetchone():
            errors.append("Atanan kişi bir developer olmalıdır.")
        if f.get("module_id") and not db().execute(
                "SELECT 1 FROM modules WHERE id=?", (f["module_id"],)).fetchone():
            errors.append("Geçersiz modül.")
        if errors:
            for msg in errors:
                flash(msg)
            return redirect(url_for("task", tid=tid))
        db().execute(
            "INSERT INTO defects(task_id,title,description,severity,priority,module_id,"
            "assignee_id,reporter_id) VALUES(?,?,?,?,?,?,?,?)",
            (tid, f["title"].strip(), f["description"].strip(), f["severity"], f["priority"],
             f.get("module_id") or None, assignee, g.user["id"]))
        db().execute("UPDATE tasks SET status='Defect', updated_at=CURRENT_TIMESTAMP "
                     "WHERE id=?", (tid,))
        log(tid, t["status"], "Defect", f"Hata: {f['title'].strip()} ({f['severity']})")
        db().commit()
        return redirect(url_for("task", tid=tid))

    @app.route("/defects/live", methods=["GET", "POST"])
    @roles("ops")
    def defect_live():
        """Ops rolü için canlı ortam defect formu (#32)."""
        d = db()
        live_tasks = d.execute("SELECT id, title FROM tasks WHERE status='Live' "
                               "ORDER BY id DESC").fetchall()
        if request.method == "POST":
            f = request.form
            errors = validate_defect_form(f)
            task = d.execute("SELECT * FROM tasks WHERE id=? AND status='Live'",
                             (f.get("task_id", 0),)).fetchone()
            if not task:
                errors.append("Geçerli bir canlı task seçilmelidir.")
            if errors:
                for msg in errors:
                    flash(msg)
                return render_template("defect_live.html", tasks=live_tasks,
                                       severities=SEVERITIES, priorities=PRIORITIES, form=f)
            cur = d.execute(
                "INSERT INTO defects(task_id,title,description,severity,priority,assignee_id,"
                "reporter_id,environment) VALUES(?,?,?,?,?,?,?,'Canlı Ortam')",
                (task["id"], f["title"].strip(), f["description"].strip(), f["severity"],
                 f["priority"], task["assignee_id"], g.user["id"]))
            log(task["id"], None, None, f"Canlı ortam hatası bildirildi: {f['title'].strip()}")
            d.commit()
            return redirect(url_for("defect_detail", did=cur.lastrowid))
        return render_template("defect_live.html", tasks=live_tasks, severities=SEVERITIES,
                               priorities=PRIORITIES, form={})
