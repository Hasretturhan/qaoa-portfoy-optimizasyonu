"""Portföy problemi -> QUBO -> Ising.

Amaç : f(x) = q * x'Σx - μ'x
QUBO : E(x) = f(x) + A * (Σx - K)^2 = x'Qx + sabit
"""
from itertools import product

import numpy as np


def tum_bitler(n):
    """2^n seçimin tamamı. Satır sırası PennyLane'in qml.probs sırasıyla aynıdır."""
    return np.array(list(product([0, 1], repeat=n)))


def amac(x, mu, sigma, q):
    """Cezasız amaç; tek seçim veya seçimlerden oluşan matris alır. Küçük = iyi."""
    x = np.atleast_2d(x)
    return q * np.einsum("bi,ij,bj->b", x, sigma, x) - x @ mu


def qubo_kur(mu, sigma, q, K, A):
    n = len(mu)
    Q = q * sigma + A * np.ones((n, n))        # x_i^2 = x_i olduğundan
    Q = Q + np.diag(-mu - 2 * A * K)           # doğrusal terimler köşegende
    return Q, A * K**2


def qubo_enerji(x, Q, sabit):
    x = np.atleast_2d(x)
    return np.einsum("bi,ij,bj->b", x, Q, x) + sabit


def isinge_cevir(Q, sabit):
    """x = (1 - z)/2 ile E = Σ h_i z_i + Σ_{i<j} J_ij z_i z_j + kayma."""
    S = (Q + Q.T) / 2
    h = -S.sum(axis=1) / 2
    J = np.triu(S, 1) / 2
    kayma = sabit + S.sum() / 4 + np.trace(S) / 4
    return h, J, kayma
