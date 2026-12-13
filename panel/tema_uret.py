"""Tema üreticisini (themes/gen4.py) sunucuda çalıştırır.
n* temaların HTML dosyaları depoda tutulmaz, sunucuda üretilir. Üretici kodu değiştiğinde (dağıtımdan sonra)
uygulama açılışında kendiliğinden yeniden üretilir; sahip panelindeki "Temaları yeniden üret" düğmesi de bunu çağırır."""
import glob
import hashlib
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GDIR = os.path.normpath(os.path.join(HERE, "..", "themes"))
STAMP = os.path.join(GDIR, "html", ".gen4-kaynak")


def kaynak_ozeti():
    """Üreticiyi etkileyen dosyaların özeti; değişirse temalar yeniden üretilir."""
    h = hashlib.sha1()
    for f in sorted(glob.glob(os.path.join(GDIR, "*.py")) + glob.glob(os.path.join(GDIR, "g3", "*.py")) + glob.glob(os.path.join(GDIR, "g3", "*.json"))):
        try:
            h.update(os.path.basename(f).encode() + open(f, "rb").read())
        except OSError:
            pass
    return h.hexdigest()


def guncel_mi():
    try:
        return open(STAMP, encoding="utf-8").read().strip() == kaynak_ozeti()
    except OSError:
        return False


def uret(zorla=False):
    """Gerekirse üretir. Aynı anda tek süreç çalışır (kilit dosyası). Dönen: {ok, ran, out, err}."""
    if not os.path.isfile(os.path.join(GDIR, "gen4.py")):
        return {"ok": False, "ran": False, "err": "Tema üreticisi sunucuda yok"}
    if not zorla and guncel_mi():
        return {"ok": True, "ran": False}
    os.makedirs(os.path.join(GDIR, "html"), exist_ok=True)
    lock = open(os.path.join(GDIR, "html", ".gen4-kilit"), "w")
    try:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except ImportError:
            pass
        except OSError:
            return {"ok": False, "ran": False, "err": "Üretim zaten sürüyor"}
        if not zorla and guncel_mi():                    # kilidi beklerken başka süreç üretmiş olabilir
            return {"ok": True, "ran": False}
        oz = kaynak_ozeti()
        r = subprocess.run([sys.executable, "gen4.py"], cwd=GDIR, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
                           env={**os.environ, "OK_APP_DIR": HERE, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
        if r.returncode == 0:
            with open(STAMP, "w", encoding="utf-8") as fh:
                fh.write(oz)
        return {"ok": r.returncode == 0, "ran": True, "out": (r.stdout or "")[-400:], "err": (r.stderr or "")[-800:]}
    finally:
        lock.close()
