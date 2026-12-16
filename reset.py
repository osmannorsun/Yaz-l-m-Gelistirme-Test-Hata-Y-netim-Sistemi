"""Task, defect, retest ve geçmiş kayıtlarını siler; kullanıcılar ve proje verisi kalır.

Issue #17 / B-09: Silmeden önce onay ister. Onaysız çalıştırma için ``--yes`` verilir.
Kullanım:
    python reset.py          # "EVET" yazılırsa siler
    python reset.py --yes    # sormadan siler
"""
import os
import sqlite3
import sys

CONFIRM_WORD = "EVET"
TABLES = ("history", "retests", "defects", "tasks")


def db_path(environ, base):
    """Veritabanı yolunu döndürür (TASKFLOW_DB yoksa proje klasöründeki jira-demo.db)."""
    return environ.get("TASKFLOW_DB", os.path.join(base, "jira-demo.db"))


def confirmed(argv, ask):
    """--yes verildiyse ya da kullanıcı onay kelimesini yazdıysa True döner."""
    if "--yes" in argv:
        return True
    answer = ask(f"Tüm task/defect kayıtları silinecek. Onaylıyorsanız {CONFIRM_WORD} yazın: ")
    return answer.strip().upper() == CONFIRM_WORD


def clear_tasks(con):
    """Task'ları ve onlara bağlı kayıtları siler (tablo adları sabittir)."""
    existing = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    for table in TABLES:
        if table in existing:
            con.execute("DELETE FROM " + table)          # sabit tablo adı, kullanıcı girdisi yok
    if "sqlite_sequence" in existing:
        con.execute("DELETE FROM sqlite_sequence WHERE name IN (?,?,?,?)", TABLES)
    con.commit()


def main(argv, ask=input, environ=None):
    """Komut satırı girişi; onay yoksa hiçbir şey silmeden 1 döner."""
    environ = os.environ if environ is None else environ
    if not confirmed(argv, ask):
        print("İptal edildi, hiçbir kayıt silinmedi.")
        return 1
    con = sqlite3.connect(db_path(environ, os.path.dirname(os.path.abspath(__file__))))
    try:
        clear_tasks(con)
    finally:
        con.close()
    print("Task'lar silindi.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
