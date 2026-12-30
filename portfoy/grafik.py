import matplotlib.pyplot as plt
import numpy as np


def olasilik_grafigi(dagilimlar, X, f, K, dosya):
    """Kısıtı sağlayan seçimlerin olasılığı, en iyiden en kötüye."""
    gecerli = np.flatnonzero(X.sum(axis=1) == K)
    sira = gecerli[np.argsort(f[gecerli])][:20]
    etiket = ["".join(map(str, X[i])) for i in sira]
    fig, eksenler = plt.subplots(len(dagilimlar), 1, figsize=(9, 2.4 * len(dagilimlar)),
                                 sharex=True, sharey=True, squeeze=False)
    for ax, (ad, p) in zip(eksenler[:, 0], dagilimlar.items()):
        ax.bar(etiket, p[sira], color="#3b6fb6")
        ax.axhline(1 / len(X), color="#888", ls="--", lw=1, label="Rastgele")
        ax.set_title(ad, loc="left")
        ax.set_ylabel("Olasılık")
        ax.spines[["top", "right"]].set_visible(False)
    eksenler[0, 0].legend(frameon=False)
    eksenler[-1, 0].tick_params(axis="x", rotation=60)
    eksenler[-1, 0].set_xlabel("Seçim (soldan sağa: en iyi → en kötü)")
    fig.tight_layout()
    fig.savefig(dosya, dpi=150)
    plt.close(fig)
