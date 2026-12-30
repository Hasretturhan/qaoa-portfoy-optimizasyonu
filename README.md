# QAOA ile Portföy Optimizasyonu

6 hisseden 3'ünü seçme problemi QUBO olarak yazıldı, klasik yöntemlerle, QAOA ve CVaR-QAOA ile çözülüp karşılaştırıldı. Devreler ayrıca IBM Guadalupe cihazının kayıtlı hata verilerine dayanan gürültü modeliyle test edildi.

**Sonuç:** Bütün yöntemler aynı optimumu buldu (AAPL, JPM, WMT). Bu boyutta klasik yöntemler çok daha hızlıdır, kuantum üstünlüğü gözlenmedi.

## Problem

```
min  q·xᵀΣx − μᵀx + A·(Σx − K)²      x ∈ {0,1}⁶
```

- `μ`: yıllık getiri, `Σ`: kovaryans, `K = 3`, `q = 2.0`, `A = 0.5`
- Hisseler: AAPL, MSFT, JPM, XOM, JNJ, WMT
- Veri: Yahoo Finance, 03.01.2023 – 31.12.2024, 502 işlem günü

## Sonuçlar

### Klasik yöntemler

| Yöntem | Seçim | Süre (ms) |
|---|---|---|
| Kaba kuvvet | AAPL, JPM, WMT | 0,3 |
| SLSQP + yuvarlama | AAPL, JPM, WMT | 25,4 |
| Simulated annealing | AAPL, JPM, WMT | 57,6 |

### Optimumu bulma olasılığı (5 seed, ortalama ± standart sapma)

Rastgele seçimde bu olasılık 0,016'dır.

| Katman (P) | QAOA | CVaR-QAOA |
|---|---|---|
| 1 | 0,012 ± 0,015 | 0,085 ± 0,009 |
| 2 | 0,087 ± 0,059 | 0,158 ± 0,051 |
| 3 | 0,150 ± 0,097 | 0,191 ± 0,021 |

P = 3'te CVaR-QAOA'nın ortalaması daha yüksek ve oynaması daha azdır, ancak 5 seed ile fark kesin kabul edilemez.

![Tekrarlı deneyler](sonuclar/deneyler.png)

### Gürültünün etkisi (CVaR-QAOA, tek seed)

| Katman (P) | İdeal | Gürültülü | İki kübitlik kapı |
|---|---|---|---|
| 1 | 0,078 | 0,054 | 48 |
| 2 | 0,200 | 0,093 | 106 |
| 3 | 0,156 | 0,049 | 158 |

![Gürültünün etkisi](sonuclar/gurultu.png)

Raporun tamamı: `sonuclar/rapor.html` (indirip tarayıcıda açın).

## Yöntem

- **QAOA** ortalama enerjiyi, **CVaR-QAOA** en iyi %20'lik dilimin ortalamasını en aza indirir.
- Optimize edici: COBYLA, 5 rastgele başlangıç.
- İterasyon sınırı `04_qaoa` defterinde 200, `05_deneyler` ve `06_gurultu` defterlerinde 1000'dir.
- Parametreler ideal simülatörde bulundu, gürültü deneylerinde 8192 ölçüm kullanıldı.

## Dosya yapısı

```
├── config.py            # tüm ayarlar
├── main.py              # hızlı deneme (varsayılan: sentetik veri)
├── requirements.txt
├── notebooks/
│   ├── 00_kurulum.ipynb
│   ├── 01_veri.ipynb
│   ├── 02_qubo.ipynb
│   ├── 03_klasik.ipynb
│   ├── 04_qaoa.ipynb
│   ├── 05_deneyler.ipynb
│   ├── 06_gurultu.ipynb
│   └── 07_rapor.ipynb
├── portfoy/
│   ├── veri.py          # fiyatlar → getiri ve kovaryans
│   ├── qubo.py          # problem → QUBO → Ising
│   ├── klasik.py        # kaba kuvvet, SLSQP, simulated annealing
│   ├── kuantum.py       # QAOA, CVaR-QAOA (PennyLane)
│   ├── gurultu.py       # gürültülü simülasyon (Qiskit)
│   ├── metrik.py
│   ├── grafik.py
│   └── rapor.py         # HTML rapor
├── sonuclar/            # tablolar, grafikler, rapor
└── tests/
```

## Çalıştırma

```bash
pip install -r requirements.txt
python -m pytest
python main.py
```

`main.py` varsayılan olarak yapay veri kullanır, bu yüzden yukarıdaki sonuçları üretmez. Yukarıdaki sonuçlar defterlerden gelir.

**Defterler (Google Colab):** Proje klasörünü Drive'da `MyDrive/portfoy-qaoa` adıyla kaydedin, içinde boş bir `veri/` klasörü oluşturun ve defterleri `01_veri` ile başlayarak sırayla çalıştırın. `05_deneyler` kayıtlı sonuçları kullanır, baştan çalıştırmak için `sonuclar/deneyler.csv` dosyasını silin.

## Sınırlamalar

- Problem küçüktür: yalnızca 64 olası seçim vardır.
- Deneyler gerçek kuantum cihazında yapılmadı.
- Kuantum süreleri klasik bilgisayardaki simülasyon süresidir.
- Getiriler geçmiş veridir. Çalışma eğitim amaçlıdır, yatırım tavsiyesi değildir.

## Gelecek çalışma

VQE ile karşılaştırma, daha çok seed ve hisse, gerçek cihazda doğrulama.
