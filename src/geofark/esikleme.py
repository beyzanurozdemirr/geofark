"""Fark görüntüsünü değişti/değişmedi haritasına çeviren eşikler."""

from collections.abc import Iterable

import numpy as np

KUTU_SAYISI = 512


def otsu_esigi(skor: np.ndarray, kutu: int = KUTU_SAYISI) -> float:
    """Otsu eşiği: iki sınıfın ortalamaları arasındaki varyansı en büyük yapan değer.

    Etiket kullanmaz. Sınıflar çok dengesizse değişmeyen çoğunluğun kendi kuyruğunu bölebilir.
    """
    skor = np.asarray(skor)
    if skor.size == 0 or not np.isfinite(skor).all():
        raise ValueError("Otsu için sonlu ve boş olmayan skor gerekir")
    if skor.min() == skor.max():
        raise ValueError("Bütün skorlar aynı, eşik tanımsız")
    adet, kenar = np.histogram(skor, bins=kutu)
    orta = (kenar[:-1] + kenar[1:]) / 2
    alt_pay = np.cumsum(adet)[:-1] / adet.sum()
    alt_toplam = np.cumsum(adet * orta)[:-1] / adet.sum()
    genel = (adet * orta).sum() / adet.sum()
    varyans = (genel * alt_pay - alt_toplam) ** 2 / (alt_pay * (1 - alt_pay))
    # Arada boş kutular varsa en büyük değer bir düzlüktür; ortası alınır.
    en_iyi = np.flatnonzero(np.isclose(varyans, varyans.max(), rtol=1e-9))
    return float((kenar[en_iyi[0] + 1] + kenar[en_iyi[-1] + 1]) / 2)


def en_iyi_f1_esigi(
    skorlar: Iterable[tuple[np.ndarray, np.ndarray]], kutu: int = 2000
) -> tuple[float, float]:
    """(skor, etiket) çiftlerinin toplamında F1'i en büyük yapan eşik ve o F1.

    Etiket kullandığı için yalnızca eğitim şehirleriyle çağrılmalıdır.
    """
    ciftler = [(np.ravel(s), np.ravel(d)) for s, d in skorlar]
    ust = max(float(s.max()) for s, _ in ciftler)
    alt = min(float(s.min()) for s, _ in ciftler)
    kenar = np.linspace(alt, ust, kutu + 1)
    degisen = sum(np.histogram(s[d], kenar)[0] for s, d in ciftler)
    degismeyen = sum(np.histogram(s[~d], kenar)[0] for s, d in ciftler)
    # kenar[i] eşiğinde, i ve sonraki kutular "değişti" sayılır.
    dp = np.cumsum(degisen[::-1])[::-1]
    yp = np.cumsum(degismeyen[::-1])[::-1]
    f1 = 2 * dp / (dp + yp + degisen.sum())
    i = int(np.argmax(f1))
    return float(kenar[i]), float(f1[i])
