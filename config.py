"""Tüm ayarlar burada. Deney yaparken yalnızca bu dosyayı değiştirin."""

# --- Veri ---
VERI_KAYNAGI = "sentetik"  # "sentetik" (internetsiz) veya "yfinance" (gerçek fiyatlar)
HISSELER = ["AAPL", "MSFT", "JPM", "XOM", "JNJ", "WMT"]  # hisse sayısı = kübit sayısı
BASLANGIC = "2023-01-01"
BITIS = "2025-01-01"

# --- Problem ---
K = 3               # seçilecek hisse sayısı
RISK_KATSAYISI = 2.0  # q: büyüdükçe riskten daha çok kaçınılır
CEZA = 0.5          # A: "tam K hisse" kısıtının cezası

# --- QAOA ---
P = 2               # katman sayısı (2*P parametre)
CVAR_ALPHA = 0.2    # CVaR-QAOA için en iyi dilim
DENEME = 5          # rastgele başlangıç sayısı
MAKS_ITER = 200
SHOTS = 1024

SEED = 42
