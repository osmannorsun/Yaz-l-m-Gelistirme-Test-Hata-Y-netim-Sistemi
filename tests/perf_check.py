"""Issue #29 - Liste/filtre/rapor hız ölçümü (pytest toplamaz; elle çalıştırılır).

Kullanım:  python tests/perf_check.py [defect_sayisi]
Geçici veritabanına N defect yazar, filtreli liste ve rapor isteklerini ölçer.
"""
import os
import sqlite3
import statistics
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
FILTERS = "/defects?status=Açık&severity=Major&priority=High&module=2&assignee=3"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
DBF = os.path.join(tempfile.mkdtemp(), "perf.db")
os.environ["TASKFLOW_DB"] = DBF

import app as A  # noqa: E402
import security  # noqa: E402
import seed  # noqa: E402


def load():
    """Örnek veri + N adet ek defect yazar."""
    A.init_db()
    con = sqlite3.connect(DBF)
    seed.seed_demo(con)
    rows = [(1 + i % 7, f"Perf defect {i}", "adımlar", ("Minor", "Major", "Critical")[i % 3],
             ("Low", "Medium", "High", "Critical")[i % 4],
             ("Açık", "İnceleniyor", "Test Bekliyor", "Tekrar Açıldı", "Kapandı")[i % 5],
             1 + i % 4, 2 + i % 2) for i in range(N)]
    con.executemany("INSERT INTO defects(task_id,title,description,severity,priority,status,"
                    "module_id,assignee_id) VALUES(?,?,?,?,?,?,?,?)", rows)
    con.commit()
    con.close()


def measure(client, url, repeat=15):
    """Bir adresi tekrar tekrar isteyip süreleri (ms) döndürür."""
    times = []
    for _ in range(repeat):
        t0 = time.perf_counter()
        r = client.get(url)
        times.append((time.perf_counter() - t0) * 1000)
        assert r.status_code == 200, url
    return times


def main():
    """Ölçümleri çalıştırıp yazdırır."""
    load()
    A.app.config["TESTING"] = True
    c = A.app.test_client()
    with c.session_transaction() as sess:          # Issue #17 / B-04: CSRF jetonu
        token = sess[security.CSRF_SESSION_KEY] = security.new_token()
    c.post("/login", data={"username": "admin", "password": "admin123",
                           security.CSRF_FIELD: token})
    cases = {
        "Liste (filtresiz)": "/defects",
        "5 filtre birlikte": FILTERS,
        "Anahtar kelime": "/defects?q=Perf defect 19",
        "Rapor ekranı": "/reports",
    }
    print(f"Defect sayısı: {N + len(seed.DEFECTS)}")
    for name, url in cases.items():
        t = measure(c, url)
        print(f"{name:<22} ort={statistics.mean(t):6.1f} ms  en yavaş={max(t):6.1f} ms")


if __name__ == "__main__":
    main()
