import numpy as np
import pennylane as qml
import pytest

from portfoy import klasik, kuantum, qubo, veri

q, K, A = 2.0, 3, 0.5


@pytest.fixture
def problem():
    return veri.istatistikler(veri.sentetik_fiyatlar(list("ABCDEF"), seed=1))


def test_qubo_amac_arti_cezaya_esit(problem):
    mu, sigma = problem
    X = qubo.tum_bitler(6)
    Q, c = qubo.qubo_kur(mu, sigma, q, K, A)
    beklenen = qubo.amac(X, mu, sigma, q) + A * (X.sum(axis=1) - K) ** 2
    assert np.allclose(qubo.qubo_enerji(X, Q, c), beklenen)


def test_ising_quboya_esit(problem):
    X = qubo.tum_bitler(6)
    Q, c = qubo.qubo_kur(*problem, q, K, A)
    h, J, kayma = qubo.isinge_cevir(Q, c)
    Z = 1 - 2 * X
    ising = Z @ h + np.einsum("bi,ij,bj->b", Z, J, Z) + kayma
    assert np.allclose(ising, qubo.qubo_enerji(X, Q, c))


def test_bit_sirasi_pennylane_ile_ayni():
    @qml.qnode(qml.device("default.qubit", wires=3))
    def devre():
        qml.PauliX(0)
        return qml.probs(wires=range(3))

    assert qubo.tum_bitler(3)[np.argmax(devre())].tolist() == [1, 0, 0]


def test_cvar():
    p, e = np.array([0.5, 0.25, 0.25]), np.array([4.0, 0.0, 2.0])
    assert kuantum.cvar(p, e, 1.0) == pytest.approx(2.5)
    assert kuantum.cvar(p, e, 0.25) == pytest.approx(0.0)
    assert kuantum.cvar(p, e, 0.5) == pytest.approx(1.0)


def test_klasikler_k_hisse_secer(problem):
    mu, sigma = problem
    Q, _ = qubo.qubo_kur(mu, sigma, q, K, A)
    kesin = klasik.kaba_kuvvet(mu, sigma, q, K)
    assert kesin.sum() == klasik.slsqp_yuvarla(mu, sigma, q, K).sum() == K
    assert klasik.tavlama(Q, seed=1).tolist() == kesin.tolist()


def test_qaoa_rastgeleden_iyi(problem):
    Q, c = qubo.qubo_kur(*problem, q, K, A)
    e = qubo.qubo_enerji(qubo.tum_bitler(6), Q, c)
    h, J, _ = qubo.isinge_cevir(Q, c)
    s = kuantum.qaoa_coz(h, J, e, p=1, deneme=3, seed=1)
    assert s["olasilik"] @ e < e.mean()
