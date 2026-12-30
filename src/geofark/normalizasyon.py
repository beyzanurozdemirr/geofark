"""Bant değerlerini modele uygun ve iki tarih arasında karşılaştırılabilir hale getirir.

Her görüntü kendi ortalaması ve standart sapmasıyla normallenir (görüntü başına z-skoru).
Böylece mevsim, güneş açısı ve atmosfer yüzünden bütün görüntüyü birlikte açan veya koyultan
fark silinir. Başka yöntemlerle karşılaştırma: docs/ON_ISLEME.md.
"""

from dataclasses import dataclass

import numpy as np

# Tek tük parlak piksel (metal çatı, bulut) 100 standart sapmayı aşabiliyor.
KIRPMA = 5.0


@dataclass(frozen=True, eq=False)
class BantIstatistigi:
    """Her kanal için çıkarılacak merkez ve bölünecek yayılım."""

    merkez: np.ndarray
    yayilim: np.ndarray


def istatistik_hesapla(goruntu: np.ndarray, gecerli: np.ndarray | None = None) -> BantIstatistigi:
    """(kanal, yükseklik, genişlik) görüntünün bant ortalaması ve standart sapması."""
    if goruntu.ndim != 3:
        raise ValueError(f"(kanal, yükseklik, genişlik) beklendi, gelen boyut: {goruntu.shape}")
    pikseller = goruntu.reshape(len(goruntu), -1) if gecerli is None else goruntu[:, gecerli]
    if pikseller.shape[1] == 0:
        raise ValueError("Görüntüde geçerli piksel yok")
    # float32 ile milyonlarca değer toplanırken yuvarlama hatası birikir.
    merkez = pikseller.mean(axis=1, dtype=np.float64)
    yayilim = pikseller.std(axis=1, dtype=np.float64)
    # Sabit bantta yayılım sıfırdır; bölme hatası yerine sonuç sıfır olsun.
    return BantIstatistigi(merkez, np.where(yayilim > 0, yayilim, 1.0))


def normalle(
    goruntu: np.ndarray,
    istatistik: BantIstatistigi | None = None,
    *,
    gecerli: np.ndarray | None = None,
    kirpma: float = KIRPMA,
) -> np.ndarray:
    """Görüntüyü bant bant normalle, ±`kirpma` aralığına kırp; geçersiz pikseller 0 olur.

    Görüntüden kesilen bir parça normallenirken `istatistik` bütün görüntüden hesaplanıp
    verilmelidir. Yoksa aynı piksel, düştüğü parçaya göre farklı değer alır.
    """
    if istatistik is None:
        istatistik = istatistik_hesapla(goruntu, gecerli)
    if len(istatistik.merkez) != len(goruntu):
        raise ValueError(
            f"İstatistik {len(istatistik.merkez)} bant için, görüntüde {len(goruntu)} bant var"
        )
    merkez = istatistik.merkez[:, None, None].astype(np.float32)
    yayilim = istatistik.yayilim[:, None, None].astype(np.float32)
    sonuc = np.clip((goruntu.astype(np.float32) - merkez) / yayilim, -kirpma, kirpma)
    if gecerli is not None:
        sonuc[:, ~gecerli] = 0.0
    return sonuc
