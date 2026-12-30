"""Tüm akış: veri -> QUBO -> klasik + kuantum -> tablo ve grafik."""
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

import config as cfg
from portfoy import grafik, klasik, kuantum, metrik, qubo, veri


def main():
    cikti = Path(__file__).parent / "sonuclar"
    cikti.mkdir(exist_ok=True)

    # 1) Veri
    mu, sigma = veri.istatistikler(veri.fiyatlari_yukle(cfg))
    print(f"Veri kaynağı: {cfg.VERI_KAYNAGI}")
    print(pd.DataFrame({"getiri": mu, "oynaklik": np.sqrt(np.diag(sigma))},
                       index=cfg.HISSELER).round(3), "\n")

    # 2) QUBO
    q, K = cfg.RISK_KATSAYISI, cfg.K
    X = qubo.tum_bitler(len(mu))
    f = qubo.amac(X, mu, sigma, q)
    Q, sabit = qubo.qubo_kur(mu, sigma, q, K, cfg.CEZA)
    enerji = qubo.qubo_enerji(X, Q, sabit)
    h, J, _ = qubo.isinge_cevir(Q, sabit)
    if X[np.argmin(enerji)].sum() != K:
        raise ValueError("CEZA çok küçük: QUBO'nun en iyisi K hisse seçmiyor. CEZA'yı artırın.")

    satirlar, dagilimlar = [], {}
    f_gecerli = f[X.sum(axis=1) == K]

    def ekle(ad, x, sure, **ek):
        gecerli = x is not None and x.sum() == K
        satirlar.append({
            "yontem": ad,
            "secim": ",".join(s for s, b in zip(cfg.HISSELER, x) if b) if gecerli else "geçersiz",
            "kalite": metrik.kalite(qubo.amac(x, mu, sigma, q)[0], f_gecerli) if gecerli else np.nan,
            **ek, "sure_sn": sure})

    # 3) Klasik
    for ad, coz in {
        "Kaba kuvvet": lambda: klasik.kaba_kuvvet(mu, sigma, q, K),
        "SLSQP + yuvarlama": lambda: klasik.slsqp_yuvarla(mu, sigma, q, K),
        "Simulated annealing": lambda: klasik.tavlama(Q, cfg.SEED),
    }.items():
        t = perf_counter()
        x = coz()
        ekle(ad, x, perf_counter() - t)

    # 4) Rastgele örnekleme: kuantumun gerçekten bir şey kattığını sınamak için
    def dagilim_ekle(ad, p, sure):
        m = metrik.dagilim_metrikleri(p, X, f, K, cfg.SHOTS, cfg.SEED)
        ekle(ad, m.pop("x"), sure, **m)

    dagilim_ekle("Rastgele örnekleme", np.full(len(X), 1 / len(X)), 0.0)

    # 5) Kuantum
    for ad, alpha in {"QAOA": 1.0, "CVaR-QAOA": cfg.CVAR_ALPHA}.items():
        t = perf_counter()
        s = kuantum.qaoa_coz(h, J, enerji, cfg.P, alpha, cfg.DENEME, cfg.MAKS_ITER, cfg.SEED)
        dagilimlar[ad] = s["olasilik"]
        dagilim_ekle(ad, s["olasilik"], perf_counter() - t)

    # 6) Çıktı
    tablo = pd.DataFrame(satirlar)
    print(tablo.round(3).to_string(index=False, na_rep="-"))
    tablo.to_csv(cikti / "tablo.csv", index=False)
    grafik.olasilik_grafigi(dagilimlar, X, f, K, cikti / "olasiliklar.png")
    print(f"\nKaydedildi: {cikti}")


if __name__ == "__main__":
    main()
