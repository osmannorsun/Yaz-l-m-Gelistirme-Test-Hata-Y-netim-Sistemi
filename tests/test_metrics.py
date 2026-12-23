"""Issue #18 - Kalite metrikleri hesaplaması ve Defect Log tutarlılığı. TC-142 ... TC-147."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import kalite_metrikleri as km  # noqa: E402

JUNIT = """<?xml version="1.0"?><testsuites><testsuite name="pytest" tests="10" failures="1"
errors="1" skipped="2"></testsuite></testsuites>"""


def test_junit_summary_and_pass_rate(tmp_path):
    """TC-142: JUnit özetinden geçen/başarısız/atlanan sayılır; atlananlar paydaya girmez."""
    path = tmp_path / "j.xml"
    path.write_text(JUNIT, encoding="utf-8")
    assert km.junit_summary(path) == (10, 6, 2, 2)
    assert km.pass_rate(10, 6, 2) == 75.0
    assert km.pass_rate(0, 0, 0) == 0.0


def test_coverage_lookup():
    """TC-143: kapsam JSON'undan dosya ve toplam yüzdesi okunur; olmayan dosya hata verir."""
    cov = {"totals": {"percent_covered": 99.64},
           "files": {"app.py": {"summary": {"percent_covered": 98.87}},
                     "tests/test_app.py": {"summary": {"percent_covered": 100}}}}
    assert km.coverage_of(cov) == 99.6
    assert km.coverage_of(cov, "app.py") == 98.9
    with pytest.raises(KeyError):
        km.coverage_of(cov, "yok.py")


def test_defect_stats_counts_open_blocking():
    """TC-144: açık Major sayılır, Info açık kalsa da engelleyici sayılmaz, kapanış oranı doğru."""
    rows = [{"onem": "Major", "durum": "Kapandı"}, {"onem": "Major", "durum": "Açık"},
            {"onem": "Info", "durum": "Açık"}, {"onem": "Critical", "durum": "Kapandı"}]
    stats = km.defect_stats(rows)
    assert stats["total"] == 4 and stats["closed"] == 2 and stats["open_blocking"] == 1
    assert stats["closure_rate"] == 50.0
    assert stats["by_severity"] == {"Major": 2, "Info": 1, "Critical": 1}


def test_targets_follow_sqap_section_7():
    """TC-145: hedefler SQAP bölüm 7 ile aynı; karşılaştırma yönü doğru."""
    targets = {k: (op, t) for k, _, _, _, op, t in km.TARGETS}
    assert targets == {"pass_rate": (">=", 100.0), "coverage_app": (">=", 80.0),
                       "open_blocking": ("==", 0), "closure_rate": (">=", 90.0),
                       "first_pass": (">=", 70.0)}
    assert km.meets(80.0, ">=", 80.0) and not km.meets(79.9, ">=", 80.0)
    assert km.meets(0, "==", 0) and not km.meets(1, "==", 0)


def test_table_puts_target_and_result_side_by_side():
    """TC-146: tabloda her metrik için hedef ve sonuç yan yana; karşılanmayan ✘ ile işaretli."""
    results = {"pass_rate": 100.0, "coverage_app": 98.9, "open_blocking": 0,
               "closure_rate": 100.0, "first_pass": 0}
    table = km.build_table(results, (175, 175, 0, 0),
                           {"total": 14, "by_severity": {"Major": 4}, "closed": 14,
                            "open_blocking": 0, "closure_rate": 100.0},
                           {"first_pass": 0, "passed": 3}, 99.6, "2026-12-21 22:00")
    assert "| Metrik | Tanım | Hedef | Sonuç | Durum |" in table
    assert table.count("✔ Karşılandı") == 4 and table.count("✘ Karşılanmadı") == 1
    assert "| İlk seferde geçme |" in table and "En az %70" in table


def test_project_defect_log_is_complete():
    """TC-147: Defect Log'daki her kayıtta önem, durum, düzeltme ve doğrulama bilgisi var."""
    rows = km.read_defects()
    assert len(rows) >= 14
    ids = [r["id"] for r in rows]
    assert len(ids) == len(set(ids))
    for r in rows:
        assert r["onem"] in ("Critical", "Major", "Minor", "Info"), r["id"]
        assert r["durum"] in ("Açık", "Kapandı"), r["id"]
        assert r["duzeltme"].strip() and r["dogrulama"].strip(), r["id"]
