"""QAOA devresini IBM cihaz gürültüsüyle çalıştırır (yerel, hesap gerekmez)."""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime.fake_provider import FakeGuadalupeV2


def qiskit_devresi(h, J, params):
    """kuantum.qaoa_devresi ile aynı devrenin Qiskit karşılığı."""
    n, p = len(h), len(params) // 2
    olcek = max(np.abs(h).max(), np.abs(J).max())
    h, J = h / olcek, J / olcek
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for g, b in zip(params[:p], params[p:]):
        for i in range(n):
            qc.rz(2 * g * h[i], i)
            for j in range(i + 1, n):
                qc.rzz(2 * g * J[i, j], i, j)
        qc.rx(2 * b, range(n))
    qc.measure_all()
    return qc


def calistir(qc, shots, seed, gurultulu):
    """Olasılıkları qubo.tum_bitler sırasıyla ve devre boyutunu döndürür."""
    sim = AerSimulator.from_backend(FakeGuadalupeV2()) if gurultulu else AerSimulator()
    t = transpile(qc, sim, optimization_level=3, seed_transpiler=seed)
    sayim = sim.run(t, shots=shots, seed_simulator=seed).result().get_counts()
    olasilik = np.zeros(2 ** qc.num_qubits)
    for bitler, adet in sayim.items():
        olasilik[int(bitler[::-1], 2)] = adet / shots  # Qiskit bitleri ters yazar
    return olasilik, {"iki kübitlik kapı": t.num_nonlocal_gates(), "derinlik": t.depth()}
