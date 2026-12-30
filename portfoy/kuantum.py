"""QAOA ve CVaR-QAOA (ideal simülatör)."""
import numpy as np
import pennylane as qml
from scipy.optimize import minimize


def qaoa_devresi(h, J, p):
    """Parametreler -> 2^n olasılık. params = [gamma_1..gamma_p, beta_1..beta_p]"""
    n = len(h)
    # Katsayıları ölçeklemek açıları makul aralıkta tutar, optimumu değiştirmez.
    olcek = max(np.abs(h).max(), np.abs(J).max())
    h, J = h / olcek, J / olcek

    @qml.qnode(qml.device("default.qubit", wires=n))
    def devre(params):
        gamma, beta = params[:p], params[p:]
        for i in range(n):
            qml.Hadamard(i)
        for g, b in zip(gamma, beta):
            for i in range(n):                      # problem katmanı: exp(-i g H)
                qml.RZ(2 * g * h[i], wires=i)
                for j in range(i + 1, n):
                    qml.IsingZZ(2 * g * J[i, j], wires=[i, j])
            for i in range(n):                      # mixer katmanı
                qml.RX(2 * b, wires=i)
        return qml.probs(wires=range(n))

    return devre


def cvar(olasilik, enerji, alpha):
    """En düşük enerjili alpha olasılık diliminin ortalaması. alpha=1 -> normal ortalama."""
    sira = np.argsort(enerji)
    p, e = olasilik[sira], enerji[sira]
    onceki = np.concatenate([[0.0], np.cumsum(p)[:-1]])
    agirlik = np.clip(alpha - onceki, 0, p)
    return float(agirlik @ e / alpha)


def qaoa_coz(h, J, enerjiler, p, alpha=1.0, deneme=5, maks_iter=200, seed=0):
    """Birden çok rastgele başlangıçla COBYLA; en iyi sonucu döndürür."""
    devre = qaoa_devresi(h, J, p)
    rng = np.random.default_rng(seed)
    en_iyi, cagri = None, 0
    for _ in range(deneme):
        s = minimize(
            lambda t: cvar(np.asarray(devre(t)), enerjiler, alpha),
            rng.uniform(0, np.pi, 2 * p),
            method="COBYLA",
            options={"maxiter": maks_iter, "rhobeg": 0.4},
        )
        cagri += s.nfev
        if en_iyi is None or s.fun < en_iyi.fun:
            en_iyi = s
    olasilik = np.asarray(devre(en_iyi.x))
    return {"params": en_iyi.x, "olasilik": olasilik / olasilik.sum(), "devre_cagrisi": cagri}
