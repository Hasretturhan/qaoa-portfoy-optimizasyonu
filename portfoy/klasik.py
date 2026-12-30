"""Klasik yöntemler. Hepsi 0/1 seçim vektörü döndürür."""
import numpy as np
from scipy.optimize import minimize

from .qubo import amac, tum_bitler


def kaba_kuvvet(mu, sigma, q, K):
    """Kesin optimum: K hisseli tüm seçimleri dener."""
    X = tum_bitler(len(mu))
    X = X[X.sum(axis=1) == K]
    return X[np.argmin(amac(X, mu, sigma, q))]


def slsqp_yuvarla(mu, sigma, q, K):
    """0 <= x <= 1 sürekli problemi çözer, en büyük K değeri seçer."""
    n = len(mu)
    s = minimize(
        lambda x: q * x @ sigma @ x - mu @ x,
        np.full(n, K / n),
        jac=lambda x: 2 * q * sigma @ x - mu,
        bounds=[(0, 1)] * n,
        constraints={"type": "eq", "fun": lambda x: x.sum() - K},
        method="SLSQP",
    )
    if not s.success:
        raise RuntimeError(f"SLSQP başarısız: {s.message}")
    x = np.zeros(n, dtype=int)
    x[np.argsort(s.x)[-K:]] = 1
    return x


def tavlama(Q, seed, okuma=100):
    """QUBO üzerinde simulated annealing."""
    from dwave.samplers import SimulatedAnnealingSampler

    n = len(Q)
    sozluk = {(i, j): float(Q[i, j]) for i in range(n) for j in range(n)}
    en_iyi = SimulatedAnnealingSampler().sample_qubo(sozluk, num_reads=okuma, seed=seed).first.sample
    return np.array([en_iyi[i] for i in range(n)])
