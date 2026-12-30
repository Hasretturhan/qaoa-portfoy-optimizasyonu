# Portföy Optimizasyonu: QAOA ve klasik yöntemler

6 hisseden 3'ünü seçer: `min q·xᵀΣx − μᵀx`, kısıt `Σx = K`.

## Çalıştırma
**Colab:** `colab.ipynb` dosyasını açın, ilk hücrede `portfoy-qaoa.zip` dosyasını yükleyin.

**Yerel:**

    pip install -r requirements.txt
    python main.py
    python -m pytest

## Yapı
| Dosya | Görevi |
|---|---|
| `config.py` | Tüm ayarlar |
| `main.py` | Akışı baştan sona çalıştırır |
| `portfoy/veri.py` | Fiyatlar → getiri ve kovaryans |
| `portfoy/qubo.py` | Problem → QUBO → Ising |
| `portfoy/klasik.py` | Kaba kuvvet, SLSQP, simulated annealing |
| `portfoy/kuantum.py` | QAOA, CVaR-QAOA |
| `portfoy/metrik.py` | Kalite, P(geçerli), P(optimum) |
| `portfoy/grafik.py` | Olasılık grafiği |
| `tests/` | Formül ve bit sırası testleri |

## Notlar
- `sentetik` veri yapaydır, hisse adları yalnızca etikettir. Raporda `yfinance` kullanın.
- `kalite`: 1 = optimum, 0 = kısıtı sağlayan en kötü seçim.
- Eğitim amaçlıdır, yatırım tavsiyesi değildir.
