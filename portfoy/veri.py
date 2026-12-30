"""Fiyat verisi -> yıllık beklenen getiri (mu) ve kovaryans (sigma)."""
import numpy as np
import pandas as pd

ISLEM_GUNU = 252


def sentetik_fiyatlar(hisseler, seed, gun=500):
    """Ortak piyasa faktörü içeren yapay fiyatlar. Gerçek hisseleri TEMSİL ETMEZ."""
    rng = np.random.default_rng(seed)
    n = len(hisseler)
    piyasa = rng.normal(0.0004, 0.008, size=(gun, 1))
    beta = rng.uniform(0.5, 1.5, size=n)
    ozel = rng.normal(rng.uniform(-0.0002, 0.0006, n), rng.uniform(0.006, 0.016, n), (gun, n))
    getiri = piyasa * beta + ozel
    return pd.DataFrame(100 * np.cumprod(1 + getiri, axis=0), columns=hisseler)


def yfinance_fiyatlar(hisseler, baslangic, bitis):
    import yfinance as yf

    df = yf.download(hisseler, start=baslangic, end=bitis, auto_adjust=True, progress=False)
    if df is None or df.empty:
        raise RuntimeError("yfinance veri döndürmedi. Biraz sonra tekrar deneyin.")
    fiyat = df["Close"].reindex(columns=hisseler)
    eksik = fiyat.columns[fiyat.isna().all()].tolist()
    if eksik:
        raise RuntimeError(f"Verisi alınamayan hisseler: {eksik}")
    return fiyat.dropna()


def fiyatlari_yukle(cfg):
    if cfg.VERI_KAYNAGI == "sentetik":
        return sentetik_fiyatlar(cfg.HISSELER, cfg.SEED)
    if cfg.VERI_KAYNAGI == "yfinance":
        return yfinance_fiyatlar(cfg.HISSELER, cfg.BASLANGIC, cfg.BITIS)
    raise ValueError(f"Bilinmeyen VERI_KAYNAGI: {cfg.VERI_KAYNAGI}")


def istatistikler(fiyatlar):
    getiri = fiyatlar.pct_change().dropna()
    return getiri.mean().to_numpy() * ISLEM_GUNU, getiri.cov().to_numpy() * ISLEM_GUNU
