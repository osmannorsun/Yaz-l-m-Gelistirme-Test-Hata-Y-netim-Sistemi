"""Issue #30/#33 - Rapor ekranı, grafikler, tarih filtresi ve dışa aktarma."""
import sqlite3
from datetime import date, timedelta

import charts
import reporting
import timeutil
from conftest import _tmp, as_user

# Uygulama günleri yerel saate göre sayar (timeutil); testler de aynı kuralı kullanır.
TODAY = timeutil.local_today
LOCAL_DAY = "date(created_at, '" + timeutil.sqlite_offset() + "')"


def _collect(start, end):
    con = sqlite3.connect(_tmp.name)
    con.row_factory = sqlite3.Row
    try:
        return reporting.collect(con, start, end)
    finally:
        con.close()


def _count_defects(sql_where, *args):
    con = sqlite3.connect(_tmp.name)
    try:
        return con.execute("SELECT COUNT(*) FROM defects WHERE " + sql_where, args).fetchone()[0]
    finally:
        con.close()


def test_report_shows_kpis_and_three_chart_types(seeded):
    html = seeded.get("/reports").get_data(as_text=True)
    assert html.count('class="card kpi"') >= 4
    assert "<path" in html                      # pasta dilimi
    assert "<rect" in html                      # çubuk
    assert "<polyline" in html                  # çizgi
    assert html.count("<svg") == 4


def test_report_without_data_does_not_crash(admin):
    r = admin.get("/reports")
    assert r.status_code == 200 and "Veri yok." in r.get_data(as_text=True)


def test_date_filter_changes_numbers(seeded):
    start = TODAY() - timedelta(days=7)
    data = _collect(start, TODAY())
    expected = _count_defects(LOCAL_DAY + " >= ?", start.isoformat())
    assert data["kpi"]["all_defects"] == expected and 0 < expected < 13
    assert sum(r["c"] for r in data["by_sev"]) == expected
    assert sum(r["c"] for r in data["by_module"]) == expected
    assert data["kpi"]["all_defects"] < _collect(None, None)["kpi"]["all_defects"]


def test_trend_counts_events_on_their_own_dates(seeded):
    data = _collect(TODAY() - timedelta(days=29), TODAY())
    opened = dict(data["trend_series"])["Açılan"]
    assert sum(opened) == 13
    closed = dict(data["trend_series"])["Kapanan"]
    assert sum(closed) == _count_defects("closed_at IS NOT NULL")
    assert len(data["trend_labels"]) == 30


def test_end_before_start_warns_and_ignores_filter(seeded):
    html = seeded.get("/reports?start=2026-12-10&end=2026-12-01").get_data(as_text=True)
    assert "Bitiş tarihi başlangıç tarihinden önce olamaz." in html
    assert "<b>13</b>Toplam Defect" in html          # filtre uygulanmadı


def test_invalid_date_format_warns(seeded):
    html = seeded.get("/reports?start=32-13-2026").get_data(as_text=True)
    assert "Geçersiz tarih" in html


def test_parse_range_cases():
    assert reporting.parse_range("", "") == (None, None, [])
    s, e, err = reporting.parse_range("2026-12-01", "2026-12-05")
    assert (s, e, err) == (date(2026, 12, 1), date(2026, 12, 5), [])
    assert reporting.parse_range("2026-12-05", "2026-12-01")[2]


def test_long_range_is_trimmed(seeded):
    con = sqlite3.connect(_tmp.name)
    labels, _, trimmed = reporting.trend(con, date(2020, 1, 1), date(2020, 12, 31))
    con.close()
    assert trimmed is True and len(labels) == reporting.MAX_TREND_DAYS


def test_csv_export_respects_range_and_encoding(seeded):
    r = seeded.get("/reports/export.csv")
    assert r.status_code == 200 and "text/csv" in r.headers["Content-Type"]
    assert "attachment" in r.headers["Content-Disposition"]
    body = r.get_data(as_text=True)
    assert body.startswith("﻿") and len(body.strip().splitlines()) == 14
    assert "Canlıda rapor tarih aralığını" in body       # Türkçe karakterler bozulmaz
    start = (TODAY() - timedelta(days=7)).isoformat()
    part = seeded.get("/reports/export.csv?start=" + start).get_data(as_text=True)
    assert len(part.strip().splitlines()) - 1 == _count_defects(LOCAL_DAY + " >= ?", start)


def test_csv_rejects_bad_range(seeded):
    assert seeded.get("/reports/export.csv?start=2026-12-10&end=2026-12-01").status_code == 400


def test_csv_neutralises_formula_injection(seeded):
    as_user(seeded, "ops1", "ops123")
    seeded.post("/defects/live", data={"task_id": "1", "title": "=HYPERLINK(1)",
                                       "description": "x", "severity": "Minor",
                                       "priority": "Low"})
    as_user(seeded, "admin", "admin123")
    body = seeded.get("/reports/export.csv").get_data(as_text=True)
    assert "'=HYPERLINK(1)" in body and ";=HYPERLINK" not in body


def test_reports_have_print_rules():
    with open("static/style.css", encoding="utf-8") as fh:
        css = fh.read()
    assert "@media print" in css


def test_chart_functions_edge_cases():
    assert charts.pie_svg([]) == "" and charts.pie_svg([("a", 0)]) == ""
    assert "<circle" in charts.pie_svg([("tek", 5)])          # tek dilim = tam daire
    assert charts.bar_svg([]) == ""
    assert charts.line_svg([], []) == ""
    assert charts.line_svg(["01.12"], [("x", [0])]) == ""     # hiç olay yok
    assert "<polyline" in charts.line_svg(["01.12", "02.12"], [("x", [1, 3])])


def test_chart_labels_are_escaped():
    svg = charts.bar_svg([("<script>alert(1)</script>", 3)])
    assert "<script>" not in svg and "&lt;script&gt;" in svg
