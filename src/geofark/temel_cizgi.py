"""Öğrenmeyen temel çizgi: normallenmiş iki tarihin farkı ve tek bir eşik.

Eğitilen modellerin aşması gereken en düşük çıtayı belirler.
"""

import numpy as np
from scipy import ndimage

from geofark.esikleme import otsu_esigi
from geofark.parcalar import HazirSehir


def fark_skoru(h: HazirSehir, yumusatma: float = 0.0) -> np.ndarray:
    """Bantlardaki farkın karekök ortalaması; yüksekse değişim olasılığı fazladır.

    `yumusatma` Gauss süzgecinin piksel cinsinden standart sapmasıdır. Tek tük parlak
    pikselleri bastırır, buna karşılık küçük alanları siler.
    """
    if yumusatma < 0:
        raise ValueError(f"Yumuşatma negatif olamaz: {yumusatma}")
    skor = np.sqrt(np.mean((h.son - h.ilk) ** 2, axis=0))
    return ndimage.gaussian_filter(skor, yumusatma) if yumusatma else skor


def tahmin_et(h: HazirSehir, esik: float | None = None, yumusatma: float = 0.0) -> np.ndarray:
    """Değişim haritası. Eşik verilmezse görüntünün kendisinden Otsu ile bulunur."""
    skor = fark_skoru(h, yumusatma)
    if esik is None:
        esik = otsu_esigi(skor[h.gecerli])
    return (skor >= esik) & h.gecerli
