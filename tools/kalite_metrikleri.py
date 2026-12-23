"""Kalite metriklerinin ölçümü (Issue #18) - SQAP bölüm 7'deki metrikleri gerçek ölçümle hesaplar.

Kullanım (proje klasöründe):
    python tools/kalite_metrikleri.py            # testleri çalıştırır, tabloyu yazar
Çıktı: evidence/METRIK_TABLOSU.md (hedef ve sonuç yan yana).

Kaynaklar:
  - Test başarı oranı ve kapsam: pytest --junitxml + pytest-cov JSON raporu (bu betik çalıştırır)
  - Defect sayısı ve kapanış oranı: evidence/proje_defect_log.csv (projenin Defect Log'u)
  - İlk seferde geçme: uygulamanın kendi rapor hesabı (reporting.collect), örnek veri üzerinde
"""
import csv
import json
import os
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFECT_LOG = ROOT / "evidence" / "proje_defect_log.csv"
OUTPUT = ROOT / "evidence" / "METRIK_TABLOSU.md"
CLOSED = "Kapandı"
BLOCKING = ("Critical", "Major")

# SQAP bölüm 7 hedefleri: (anahtar, metrik, tanım, hedef metni, karşılaştırma, hedef değer)
TARGETS = [
    ("pass_rate", "Test başarı oranı", "Geçen test / toplam test", "%100", ">=", 100.0),
    ("coverage_app", "Kod kapsamı (app.py)", "pytest-cov ile app.py satır kapsamı",
     "En az %80", ">=", 80.0),
    ("open_blocking", "Defect sayısı", "Bulunan toplam defect, önem dağılımıyla",
     "Yayında açık Critical/Major = 0", "==", 0),
    ("closure_rate", "Defect kapanış oranı", "Kapanan defect / toplam defect",
     "En az %90", ">=", 90.0),
    ("first_pass", "İlk seferde geçme", "Defect'siz onaylanan task oranı (uygulama raporu)",
     "En az %70", ">=", 70.0),
]


def junit_summary(path):
    """JUnit XML'den (toplam, geçen, başarısız, atlanan) sayılarını döndürür."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    total = sum(int(s.get("tests", 0)) for s in suites)
    failed = sum(int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites)
    skipped = sum(int(s.get("skipped", 0)) for s in suites)
    return total, total - failed - skipped, failed, skipped


def pass_rate(total, passed, skipped):
    """Çalışan testler içinde geçenlerin yüzdesi (atlananlar paydaya girmez)."""
    ran = total - skipped
    return round(100.0 * passed / ran, 1) if ran else 0.0


def coverage_of(cov_json, filename=None):
    """pytest-cov JSON raporundan dosya ya da toplam satır kapsamı (%) döndürür."""
    if filename is None:
        return round(cov_json["totals"]["percent_covered"], 1)
    for name, data in cov_json["files"].items():
        if Path(name).as_posix().endswith(filename):
            return round(data["summary"]["percent_covered"], 1)
    raise KeyError(filename)


def read_defects(path=DEFECT_LOG):
    """Defect Log CSV'sini sözlük listesi olarak okur."""
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter=";"))


def defect_stats(rows):
    """Toplam, önem dağılımı, kapanan, açık Critical/Major ve kapanış oranını hesaplar."""
    total = len(rows)
    closed = sum(1 for r in rows if r["durum"] == CLOSED)
    open_blocking = sum(1 for r in rows if r["durum"] != CLOSED and r["onem"] in BLOCKING)
    return {"total": total, "by_severity": dict(Counter(r["onem"] for r in rows)),
            "closed": closed, "open_blocking": open_blocking,
            "closure_rate": round(100.0 * closed / total, 1) if total else 0.0}


def meets(value, op, target):
    """Sonucun hedefi karşılayıp karşılamadığını döndürür."""
    return value >= target if op == ">=" else value == target


def first_pass_on_demo():
    """Uygulamanın rapor hesabını örnek veriyle kurulan geçici veritabanında çalıştırır."""
    with tempfile.TemporaryDirectory() as tmp:
        code = ("import app, sqlite3, reporting, json;"
                "app.init_db(with_demo=True);"
                "con=sqlite3.connect(app.DB);"
                "kpi=reporting.collect(con, None, None)['kpi'];"
                "kpi['passed']=con.execute(\"SELECT COUNT(*) FROM tasks "
                "WHERE status IN ('QA Approved','Live')\").fetchone()[0];"
                "print(json.dumps(kpi))")
        env = dict(os.environ, TASKFLOW_DB=os.path.join(tmp, "olcum.db"))
        out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, env=env,
                             capture_output=True, text=True, check=True)
        return json.loads(out.stdout.strip().splitlines()[-1])


def run_tests(tmp):
    """pytest'i JUnit ve kapsam JSON raporuyla çalıştırır; rapor yollarını döndürür."""
    junit, cov = os.path.join(tmp, "junit.xml"), os.path.join(tmp, "cov.json")
    subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    f"--junitxml={junit}", "--cov=.", f"--cov-report=json:{cov}"],
                   cwd=ROOT, capture_output=True, text=True)
    return junit, cov


def build_table(results, tests, defects, kpi, coverage_total, when):
    """Hedef ve sonucu yan yana gösteren Markdown metrik tablosunu üretir."""
    total, passed, failed, skipped = tests
    detail = {
        "pass_rate": f"%{results['pass_rate']} ({passed}/{total - skipped} geçti, "
                     f"{failed} başarısız, {skipped} atlandı)",
        "coverage_app": f"%{results['coverage_app']} (proje toplamı %{coverage_total})",
        "open_blocking": (f"Toplam {defects['total']} defect ("
                          + ", ".join(f"{k} {v}" for k, v in sorted(defects['by_severity'].items()))
                          + f"); açık Critical/Major = {defects['open_blocking']}"),
        "closure_rate": f"%{defects['closure_rate']} ({defects['closed']}/{defects['total']})",
        "first_pass": f"%{kpi['first_pass']} (örnek veri, uygulama rapor ekranı hesabı)",
    }
    lines = ["# Metrik Tablosu (Issue #18)", "",
             f"Ölçüm zamanı: {when} · Komut: `python tools/kalite_metrikleri.py` · "
             "Hedefler: SQAP bölüm 7", "",
             "| Metrik | Tanım | Hedef | Sonuç | Durum |", "|---|---|---|---|---|"]
    for key, name, definition, target_text, op, target in TARGETS:
        ok = meets(results[key], op, target)
        lines.append(f"| {name} | {definition} | {target_text} | {detail[key]} | "
                     f"{'✔ Karşılandı' if ok else '✘ Karşılanmadı'} |")
    lines += ["", "## Kaynaklar ve notlar",
              "- Test ve kapsam: betik `pytest --junitxml --cov=. --cov-report=json` çalıştırır.",
              "- Defect: `evidence/proje_defect_log.csv` (kod inceleme B-01…B-10 ve Hafta 8'de "
              "testlerle/gerçek servis denemesiyle bulunan D-11…D-14).",
              "- İlk seferde geçme uygulamanın örnek verisi üzerinden ölçülür; uygulamanın "
              "kendi rapor ekranındaki KPI ile aynı hesaptır.",
              "- Atlanan testler başarı oranının paydasına girmez.",
              f"- İlk seferde geçme: örnek veride onaylanan/canlıya alınan {kpi['passed']} "
              "task'ın hepsinde bilerek defect var (Issue #35, defect ekranlarını göstermek "
              "için). Sonuç gerçek ölçümdür ama gerçek kullanım verisi olmadığı için kalite "
              "göstergesi olarak anlamlı değildir; örnek veri hedefe uydurulmak için "
              "değiştirilmedi. Bkz. evidence/AUDIT_RAPORU.md (U-01)."]
    return "\n".join(lines) + "\n"


def main():
    """Ölçümleri yapar, tabloyu evidence/METRIK_TABLOSU.md dosyasına yazar ve ekrana basar."""
    with tempfile.TemporaryDirectory() as tmp:
        junit, cov_path = run_tests(tmp)
        tests = junit_summary(junit)
        with open(cov_path, encoding="utf-8") as fh:
            cov = json.load(fh)
    defects = defect_stats(read_defects())
    kpi = first_pass_on_demo()
    results = {"pass_rate": pass_rate(tests[0], tests[1], tests[3]),
               "coverage_app": coverage_of(cov, "app.py"),
               "open_blocking": defects["open_blocking"],
               "closure_rate": defects["closure_rate"],
               "first_pass": kpi["first_pass"]}
    when = datetime.now().strftime("%Y-%m-%d %H:%M")
    table = build_table(results, tests, defects, kpi, coverage_of(cov), when)
    OUTPUT.write_text(table, encoding="utf-8")
    print(table)
    return 0 if all(meets(results[k], op, t) for k, _, _, _, op, t in TARGETS) else 1


if __name__ == "__main__":
    sys.exit(main())
