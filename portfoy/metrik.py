"""Karşılaştırma metrikleri."""
import numpy as np


def kalite(f, f_gecerli):
    """1 = optimum, 0 = kısıtı sağlayan en kötü seçim."""
    return float((f_gecerli.max() - f) / (f_gecerli.max() - f_gecerli.min()))


def dagilim_metrikleri(olasilik, X, f, K, shots, seed):
    """Bir olasılık dağılımını değerlendirir; en iyi seçim yalnızca örneklenenlerden alınır."""
    gecerli = X.sum(axis=1) == K
    optimum = np.flatnonzero(gecerli)[np.argmin(f[gecerli])]
    ornek = np.random.default_rng(seed).choice(len(X), size=shots, p=olasilik)
    aday = np.unique(ornek[gecerli[ornek]])
    x = X[aday[np.argmin(f[aday])]] if len(aday) else None
    return {
        "x": x,
        "P(gecerli)": float(olasilik[gecerli].sum()),
        "P(optimum)": float(olasilik[optimum]),
    }
