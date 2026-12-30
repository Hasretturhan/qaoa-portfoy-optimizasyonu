"""sonuclar/ klasöründeki tablo ve grafikleri tek bir HTML raporda toplar."""
import base64
from pathlib import Path

import pandas as pd

STIL = """
body{font-family:Arial,sans-serif;max-width:820px;margin:40px auto;padding:0 20px;line-height:1.55;color:#222}
h1,h2{color:#1f3f6e} table{border-collapse:collapse;margin:14px 0;font-size:14px}
th,td{border-bottom:1px solid #ddd;padding:6px 12px;text-align:left} th{background:#eef4fc}
img{max-width:100%}
"""


def _tablo(df):
    return df.to_html(index=False, border=0, na_rep="-",
                      float_format=lambda v: f"{v:.0f}" if v == int(v) else f"{v:.3f}")


def _resim(yol):
    veri = base64.b64encode(Path(yol).read_bytes()).decode()
    return f'<img src="data:image/png;base64,{veri}" alt="{Path(yol).stem} grafiği">'


def _deney_ozeti(deneyler):
    """Her ölçü için 'ortalama ± standart sapma' metni."""
    grup = deneyler.groupby(["P", "yöntem"])
    ozet = pd.DataFrame({
        s: grup[s].mean().map("{:.3f}".format) + " ± " + grup[s].std().map("{:.3f}".format)
        for s in ["P(geçerli)", "P(optimum)", "ortalama enerji"]
    })
    return ozet.reset_index()


def olustur(cfg, yorumlar, klasor="sonuclar", fiyat_dosyasi="veri/fiyatlar.csv"):
    """yorumlar: {'ozet', 'klasik', 'qaoa', 'deneyler', 'gurultu', 'sonuc'} -> HTML metin."""
    k = Path(klasor)
    beklenen = ["klasik.csv", "qaoa.csv", "deneyler.csv", "gurultu.csv",
                "qaoa.png", "deneyler.png", "gurultu.png"]
    eksik = [d for d in beklenen if not (k / d).exists()]
    if eksik:
        raise FileNotFoundError(f"Önce ilgili defteri çalıştırın, eksik dosyalar: {eksik}")

    fiyat = pd.read_csv(fiyat_dosyasi, index_col=0, parse_dates=True)
    deneyler = pd.read_csv(k / "deneyler.csv")
    bolumler = [
        ("Özet", yorumlar["ozet"]),
        ("Problem ve veri",
         f"<p>{len(cfg.HISSELER)} hisseden ({', '.join(cfg.HISSELER)}) {cfg.K} tanesi seçilir. "
         f"Amaç: <i>q·xᵀΣx − μᵀx + A·(Σx − K)²</i>, q = {cfg.RISK_KATSAYISI}, A = {cfg.CEZA}. "
         f"Veri: Yahoo Finance, {fiyat.index[0]:%d.%m.%Y} – {fiyat.index[-1]:%d.%m.%Y}, "
         f"{len(fiyat)} işlem günü.</p>"),
        ("Klasik yöntemler", _tablo(pd.read_csv(k / "klasik.csv")) + yorumlar["klasik"]),
        (f"QAOA ve CVaR-QAOA (P = {cfg.P}, tek seed)",
         _tablo(pd.read_csv(k / "qaoa.csv")) + _resim(k / "qaoa.png") + yorumlar["qaoa"]),
        (f"Tekrarlı deneyler ({deneyler['seed'].nunique()} seed)",
         _tablo(_deney_ozeti(deneyler)) + _resim(k / "deneyler.png") + yorumlar["deneyler"]),
        ("Gürültünün etkisi",
         _tablo(pd.read_csv(k / "gurultu.csv")) + _resim(k / "gurultu.png") + yorumlar["gurultu"]),
        ("Sonuç ve sınırlamalar", yorumlar["sonuc"]),
    ]
    govde = "".join(f"<h2>{b}</h2>{icerik}" for b, icerik in bolumler)
    dosya = k / "rapor.html"
    dosya.write_text(
        f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title>Portföy Optimizasyonu</title>'
        f"<style>{STIL}</style></head><body><h1>QAOA ile Portföy Optimizasyonu</h1>{govde}</body></html>",
        encoding="utf-8")
    return dosya
