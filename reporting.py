"""Rapor verisi, tarih filtresi, grafikler ve CSV dışa aktarma (Issue #30, #33).

Tarih filtresi verilmezse tüm zamanlar gösterilir. Filtre verilirse task'lar ve defect'ler
kendi oluşturulma tarihine (created_at) göre aralığa alınır; trend grafiğinde ise her olay
(açılma, düzeltilme, kapanma) kendi tarihine göre sayılır. Veritabanı UTC tutar; günler
yerel saate göre hesaplanır (timeutil.sqlite_offset), CSV'deki saatler de yerel saattir.
"""
import csv
import io
from datetime import date, timedelta

from flask import Response, flash, render_template, request
from markupsafe import Markup

import charts
import timeutil

MAX_TREND_DAYS = 92
CSV_HEADER = ["ID", "Task", "Başlık", "Modül", "Önem", "Öncelik", "Durum", "Atanan", "Ortam",
              "Açılış", "Düzeltme", "Kapanış", "Düzeltme notu", "Son retest"]
TIME_COLUMNS = ("created_at", "fixed_at", "closed_at")


def parse_range(start_raw, end_raw):
    """Metin tarihlerini (YYYY-AA-GG) çözer. Dönüş: (başlangıç, bitiş, hata_listesi).

    Herhangi bir hata varsa iki tarih de None döner (filtre uygulanmaz).
    """
    errors, values = [], []
    for raw in (start_raw, end_raw):
        raw = (raw or "").strip()
        if not raw:
            values.append(None)
            continue
        try:
            values.append(date.fromisoformat(raw))
        except ValueError:
            errors.append(f"Geçersiz tarih: {raw}. Biçim YYYY-AA-GG olmalıdır.")
            values.append(None)
    start, end = values
    if start and end and end < start:
        errors.append("Bitiş tarihi başlangıç tarihinden önce olamaz.")
    if errors:
        return None, None, errors
    return start, end, []


def _between(column, start, end):
    """Sütunu tarih aralığına bağlayan SQL parçası ve parametreleri (sütun adı sabittir)."""
    sql, params = "", []
    if start:
        sql += " AND date(" + column + ", ?) >= ?"
        params += [timeutil.sqlite_offset(), start.isoformat()]
    if end:
        sql += " AND date(" + column + ", ?) <= ?"
        params += [timeutil.sqlite_offset(), end.isoformat()]
    return sql, params


def trend(d, start, end):
    """Günlük açılan/düzeltilen/kapanan defect sayıları: (etiketler, seriler, kırpıldı)."""
    last = end or timeutil.local_today()
    first = start or (last - timedelta(days=29))
    trimmed = False
    if (last - first).days > MAX_TREND_DAYS - 1:
        first, trimmed = last - timedelta(days=MAX_TREND_DAYS - 1), True
    days = [first + timedelta(days=i) for i in range((last - first).days + 1)]
    series = []
    for name, col in (("Açılan", "created_at"), ("Düzeltilen", "fixed_at"),
                      ("Kapanan", "closed_at")):
        offset = timeutil.sqlite_offset()
        rows = d.execute("SELECT date(" + col + ", ?) AS day, COUNT(*) FROM defects WHERE "
                         + col + " IS NOT NULL AND date(" + col + ", ?) BETWEEN ? AND ? "
                         "GROUP BY day",
                         (offset, offset, first.isoformat(), last.isoformat())).fetchall()
        counts = {r[0]: r[1] for r in rows}
        series.append((name, [counts.get(x.isoformat(), 0) for x in days]))
    return [x.strftime("%d.%m") for x in days], series, trimmed


def collect(d, start, end):
    """Rapor ekranının tüm sayısal verisini toplar."""
    tw, tp = _between("t.created_at", start, end)
    dw, dp = _between("d.created_at", start, end)

    def one(sql, params):
        """Tek değer döndüren sorguyu çalıştırır."""
        return d.execute(sql, params).fetchone()[0]

    passed = one("SELECT COUNT(*) FROM tasks t WHERE t.status IN ('QA Approved','Live')" + tw, tp)
    clean = one("SELECT COUNT(*) FROM tasks t WHERE t.status IN ('QA Approved','Live')" + tw
                + " AND NOT EXISTS(SELECT 1 FROM defects x WHERE x.task_id=t.id)", tp)
    rejected = one("SELECT COUNT(*) FROM tasks t WHERE t.status='Rejected'" + tw, tp)
    kpi = {
        "total": one("SELECT COUNT(*) FROM tasks t WHERE 1=1" + tw, tp),
        "live": one("SELECT COUNT(*) FROM tasks t WHERE t.status='Live'" + tw, tp),
        "all_defects": one("SELECT COUNT(*) FROM defects d WHERE 1=1" + dw, dp),
        "open_defects": one("SELECT COUNT(*) FROM defects d WHERE d.status<>'Kapandı'" + dw, dp),
        "first_pass": round(100 * clean / passed) if passed else 0,
        "approval": round(100 * passed / (passed + rejected)) if passed + rejected else 0,
        "avg_fix": one("SELECT ROUND(AVG((julianday(d.fixed_at)-julianday(d.created_at))*24),1)"
                       " FROM defects d WHERE d.fixed_at IS NOT NULL" + dw, dp),
    }
    by_dev = d.execute(
        "SELECT u.full_name, COUNT(DISTINCT t.id) tasks, COUNT(df.id) defects, "
        "ROUND(1.0*COUNT(df.id)/MAX(COUNT(DISTINCT t.id),1),2) per_task FROM users u "
        "LEFT JOIN tasks t ON t.assignee_id=u.id" + tw
        + " LEFT JOIN defects df ON df.task_id=t.id WHERE u.role='developer' GROUP BY u.id",
        tp).fetchall()
    labels, series, trimmed = trend(d, start, end)
    return {
        "kpi": kpi,
        "by_status": d.execute("SELECT t.status, COUNT(*) c FROM tasks t WHERE 1=1" + tw
                               + " GROUP BY t.status", tp).fetchall(),
        "by_sev": d.execute("SELECT d.severity, COUNT(*) c FROM defects d WHERE 1=1" + dw
                            + " GROUP BY d.severity", dp).fetchall(),
        "by_dev": by_dev,
        "by_module": d.execute(
            "SELECT COALESCE(m.name,'Modülsüz') name, COUNT(*) c FROM defects d "
            "LEFT JOIN modules m ON m.id=d.module_id WHERE 1=1" + dw
            + " GROUP BY m.id ORDER BY c DESC", dp).fetchall(),
        "resolved_by_dev": d.execute(
            "SELECT a.full_name name, COUNT(*) c FROM defects d JOIN users a "
            "ON a.id=d.assignee_id WHERE d.status IN ('Test Bekliyor','Kapandı')" + dw
            + " GROUP BY a.id ORDER BY c DESC", dp).fetchall(),
        "trend_labels": labels, "trend_series": series, "trend_trimmed": trimmed,
    }


def _safe_cell(value):
    """CSV/Excel formül enjeksiyonunu önlemek için tehlikeli başlangıçlı metni etkisizleştirir."""
    text = "" if value is None else str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def register(app, db):
    """Rapor rotalarını uygulamaya bağlar (app.py'dan çağrılır)."""

    @app.route("/reports")
    def reports():
        """Rapor ekranı: KPI, grafikler, tarih aralığı filtresi."""
        start_raw, end_raw = request.args.get("start", ""), request.args.get("end", "")
        start, end, errors = parse_range(start_raw, end_raw)
        for msg in errors:
            flash(msg)
        data = collect(db(), start, end)
        pie = charts.pie_svg([(r["severity"], r["c"]) for r in data["by_sev"]],
                             "Önem derecesine göre defect dağılımı")
        bar_module = charts.bar_svg([(r["name"], r["c"]) for r in data["by_module"]],
                                    "Modül bazlı defect yoğunluğu")
        bar_dev = charts.bar_svg([(r["name"], r["c"]) for r in data["resolved_by_dev"]],
                                 "Developer bazlı çözülen defect")
        line = charts.line_svg(data["trend_labels"], data["trend_series"],
                               "Günlük defect trendi")
        return render_template("reports.html", start=start_raw, end=end_raw,
                               filtered=bool(start or end), pie=Markup(pie),
                               bar_module=Markup(bar_module), bar_dev=Markup(bar_dev),
                               line=Markup(line), **data)

    @app.route("/reports/export.csv")
    def reports_csv():
        """Seçilen aralıktaki defect'leri CSV (Defect Log) olarak indirir."""
        start, end, errors = parse_range(request.args.get("start", ""),
                                         request.args.get("end", ""))
        if errors:
            return Response("\n".join(errors), status=400, mimetype="text/plain")
        dw, dp = _between("d.created_at", start, end)
        rows = db().execute(
            "SELECT d.id, t.title AS task, d.title, m.name AS module, d.severity, d.priority, "
            "d.status, a.full_name AS assignee, d.environment, d.created_at, d.fixed_at, "
            "d.closed_at, d.fix_note, (SELECT r.result || ': ' || r.note FROM retests r "
            "WHERE r.defect_id=d.id ORDER BY r.id DESC LIMIT 1) AS last_retest "
            "FROM defects d JOIN tasks t ON t.id=d.task_id "
            "LEFT JOIN modules m ON m.id=d.module_id LEFT JOIN users a ON a.id=d.assignee_id "
            "WHERE 1=1" + dw + " ORDER BY d.id", dp).fetchall()
        buf = io.StringIO()
        writer = csv.writer(buf, delimiter=";")
        writer.writerow(CSV_HEADER)
        for r in rows:
            values = [timeutil.to_local(r[k]) if k in TIME_COLUMNS else r[k] for k in r.keys()]
            writer.writerow([_safe_cell(v) for v in values])
        body = "﻿" + buf.getvalue()   # BOM: Excel Türkçe karakterleri doğru açsın
        return Response(body, mimetype="text/csv; charset=utf-8", headers={
            "Content-Disposition": "attachment; filename=defect_raporu.csv"})
