"""Issue #28-#35 için ekran görüntüsü üretir (demo verisiyle, gerçek uygulama + Chromium).

Kullanım:  python evidence/make_screenshots_v2.py
Çıktı:     evidence/screenshots_v2/*.png, evidence/mobil_tasma_olcumu_v2.json,
           evidence/ornek_defect_raporu.csv (demo verisi)
"""
import json
import os
import sqlite3
import subprocess
import sys
import time
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "evidence", "screenshots_v2")
DBF = "/tmp/taskflow_v2_demo.db"
PORT = 5056
BASE = f"http://127.0.0.1:{PORT}"

DIAGRAM = """<html><body style="font:15px system-ui;margin:20px;background:#fff;color:#172b4d">
<h2>Defect Yaşam Döngüsü</h2>
<svg width="1100" height="330" viewBox="0 0 1100 330" xmlns="http://www.w3.org/2000/svg">
<defs><marker id="a" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto">
<path d="M0,0 L10,4 L0,8 z" fill="#172b4d"/></marker></defs>
<g font-size="14" text-anchor="middle">
<rect x="20" y="120" width="130" height="50" rx="8" fill="#ffebe6" stroke="#de350b"/>
<text x="85" y="150">Açık</text>
<rect x="260" y="120" width="150" height="50" rx="8" fill="#deebff" stroke="#0052cc"/>
<text x="335" y="150">İnceleniyor</text>
<rect x="520" y="120" width="160" height="50" rx="8" fill="#fff0b3" stroke="#ff991f"/>
<text x="600" y="150">Test Bekliyor</text>
<rect x="800" y="40" width="130" height="50" rx="8" fill="#e3fcef" stroke="#36b37e"/>
<text x="865" y="70">Kapandı</text>
<rect x="800" y="210" width="150" height="50" rx="8" fill="#eae6ff" stroke="#6554c0"/>
<text x="875" y="240">Tekrar Açıldı</text>
<g stroke="#172b4d" stroke-width="1.6" fill="none" marker-end="url(#a)">
<path d="M150,145 L258,145"/><path d="M410,145 L518,145"/>
<path d="M680,135 L798,75"/><path d="M680,160 L798,225"/>
<path d="M875,260 C875,340 335,340 335,172"/></g>
<text x="204" y="132" font-size="12">Developer</text>
<text x="464" y="132" font-size="12">Developer</text>
<text x="742" y="92" font-size="12">QA</text><text x="742" y="212" font-size="12">QA</text>
<text x="600" y="318" font-size="12">Developer (tekrar incelemeye alır)</text>
</g></svg>
<ul><li>Yazılımcı bir defect'i doğrudan <b>Kapandı</b> yapamaz; kapatma yalnızca QA'dadır.</li>
<li>Developer yalnızca kendisine atanmış defect'i ilerletir.
Admin tanımlı tüm geçişleri yapabilir.</li>
<li>Task Fix→Retest olunca açık defect'ler otomatik <b>Test Bekliyor</b>, QA onayında
<b>Kapandı</b> olur.</li></ul></body></html>"""


def table_structure_html():
    """defects ve users tablosunun gerçek yapısını canlı veritabanından HTML'e döker."""
    con = sqlite3.connect(DBF)
    parts = ["<html><body style='font:14px system-ui;margin:20px'>"
             "<h2>Veritabanı tablo yapısı</h2>"]
    for table in ("defects", "modules", "test_scenarios", "roles"):
        parts.append(f"<h3>{table}</h3><table border=1 cellpadding=5 style='border-collapse:"
                     "collapse'><tr><th>Sütun</th><th>Tür</th><th>Zorunlu</th><th>Varsayılan</th>"
                     "</tr>")
        for _, name, typ, notnull, default, _pk in con.execute(
                "PRAGMA table_info(" + table + ")"):
            parts.append(f"<tr><td>{name}</td><td>{typ}</td><td>{'evet' if notnull else ''}</td>"
                         f"<td>{default or ''}</td></tr>")
        parts.append("</table>")
    con.close()
    return "".join(parts) + "</body></html>"


def prepare_db():
    """Demo veritabanını sıfırdan kurar ve örnek veriyi yükler."""
    if os.path.exists(DBF):
        os.remove(DBF)
    os.environ["TASKFLOW_DB"] = DBF
    sys.path.insert(0, ROOT)
    import app as A
    import seed
    A.init_db()
    con = sqlite3.connect(DBF)
    seed.seed_demo(con)
    con.commit()
    con.close()


def main():
    """Sunucuyu başlatır, rolleri değiştirerek ekranları çeker."""
    os.makedirs(OUT, exist_ok=True)
    prepare_db()
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    srv = subprocess.Popen([sys.executable, "-c", f"import app;app.app.run(port={PORT})"],
                           cwd=ROOT, env=env, stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL)
    time.sleep(2)
    from playwright.sync_api import sync_playwright
    week_ago = (date.today() - timedelta(days=7)).isoformat()
    overflow = {}
    with sync_playwright() as p:
        br = p.chromium.launch()
        ctx = br.new_context(viewport={"width": 1440, "height": 900}, locale="tr-TR",
                             color_scheme="light")
        pg = ctx.new_page()

        def login(user, pw):
            pg.goto(BASE + "/logout")
            pg.fill("[name=username]", user)
            pg.fill("[name=password]", pw)
            pg.click("button")

        def shot(name, url=None):
            if url:
                pg.goto(BASE + url)
            pg.wait_for_load_state()
            pg.screenshot(path=f"{OUT}/{name}.png", full_page=True)

        pg.goto(BASE + "/login")
        login("qa1", "qa123")
        shot("28_1_defect_kayit_formu", "/tasks/3")
        shot("28_2_qa_gecis_butonlari", "/defects/6")
        login("dev1", "dev123")
        shot("28_3_developer_kapat_butonu_yok", "/defects/6")
        pg.set_content(DIAGRAM)
        pg.screenshot(path=f"{OUT}/28_4_yasam_dongusu_semasi.png", full_page=True)
        pg.set_content(table_structure_html())
        pg.screenshot(path=f"{OUT}/28_5_veritabani_tablo_yapisi.png", full_page=True)

        login("admin", "admin123")
        shot("29_1_defect_listesi", "/defects")
        shot("29_2_coklu_filtre_5_parametre",
             "/defects?status=Açık&severity=Critical&priority=High&module=2&assignee=3")
        shot("29_3_sifir_sonuc", "/defects?q=yokboylebirsey")
        shot("29_4_sayfalama_sayfa2", "/defects?page=2")
        shot("30_1_rapor_ekrani", "/reports")
        shot("33_1_tarih_filtreli_rapor", f"/reports?start={week_ago}&end={date.today()}")
        shot("33_2_hatali_aralik_uyarisi", "/reports?start=2026-12-10&end=2026-12-01")
        pg.goto(f"{BASE}/reports?start={week_ago}&end={date.today()}")
        pg.pdf(path=os.path.join(ROOT, "evidence", "ornek_rapor_yazdirma.pdf"),
               format="A4", print_background=True)
        csv_resp = ctx.request.get(f"{BASE}/reports/export.csv?start={week_ago}")
        with open(os.path.join(ROOT, "evidence", "ornek_defect_raporu.csv"), "wb") as fh:
            fh.write(csv_resp.body())
        shot("34_1_sabit_proje_modul_senaryo", "/project")
        shot("35_1_defect_acik_detay", "/defects/4")
        shot("35_2_defect_test_bekliyor_detay", "/defects/6")
        shot("35_3_defect_tekrar_acildi_detay", "/defects/7")
        shot("35_4_defect_kapandi_detay", "/defects/1")
        shot("35_5_defect_inceleniyor_detay", "/defects/5")

        login("qa1", "qa123")
        pg.goto(BASE + "/defects/4")
        pg.click("text=AI ile analiz et")
        shot("31_1_ai_servis_hatasi_mesaji")

        login("ops1", "ops123")
        shot("32_1_operasyon_canli_defect_formu", "/defects/live")
        pg.select_option("[name=task_id]", index=0)
        pg.fill("[name=title]", "Canlıda ödeme sayfası açılmıyor")
        pg.fill("[name=description]", "1) Sepeti onayla 2) Ödemeye geç 3) Sayfa boş geliyor")
        pg.select_option("[name=severity]", "Critical")
        pg.select_option("[name=priority]", "Critical")
        pg.click("button")
        shot("32_2_canli_defect_kayit_detayi")
        shot("32_3_canli_ortam_filtreli_liste", "/defects?environment=Canlı Ortam")
        login("dev1", "dev123")
        pg.goto(BASE + "/defects/live")
        shot("32_4_yetkisiz_rol_403")
        ctx.close()

        mobile = br.new_context(viewport={"width": 375, "height": 800}, locale="tr-TR")
        mp = mobile.new_page()
        mp.goto(BASE + "/login")
        mp.fill("[name=username]", "admin")
        mp.fill("[name=password]", "admin123")
        mp.click("button")
        for key, url in (("defect_listesi", "/defects"), ("defect_detay", "/defects/6"),
                         ("rapor", "/reports"), ("proje", "/project"),
                         ("canli_defect", "/defects/live")):
            mp.goto(BASE + url)
            mp.wait_for_load_state()
            mp.screenshot(path=f"{OUT}/mobil_{key}.png", full_page=True)
            overflow[f"mobil_{key}_overflow"] = mp.evaluate(
                "document.documentElement.scrollWidth - window.innerWidth")
        mobile.close()
        br.close()
    srv.terminate()
    with open(os.path.join(ROOT, "evidence", "mobil_tasma_olcumu_v2.json"), "w") as fh:
        json.dump(overflow, fh, indent=2)
    print(json.dumps(overflow, indent=2))


if __name__ == "__main__":
    main()
