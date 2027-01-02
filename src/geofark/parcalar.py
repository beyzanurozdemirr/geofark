"""Şehirleri modele hazır hale getirir ve parçalarını verir.

Normalizasyon istatistiği bütün görüntüden bir kez hesaplanır, parçalar sonra kesilir.
Aynı piksel böylece hangi parçaya düşerse düşsün aynı değeri alır.
"""

from collections.abc import Iterable
from dataclasses import dataclass

import numpy as np

from geofark.bantlar import BANT_ADLARI
from geofark.normalizasyon import normalle
from geofark.okuma import SehirVerisi, sehir_oku
from geofark.oscd import OscdDizini
from geofark.parcalama import Pencere


@dataclass(frozen=True, eq=False)
class Parca:
    """İki tarihin aynı alanı; diziler şehir dizisinin görünümüdür, kopya değildir."""

    sehir: str
    pencere: Pencere
    ilk: np.ndarray  # (kanal, boyut, boyut), normallenmiş
    son: np.ndarray
    degisim: np.ndarray  # (boyut, boyut), bool
    gecerli: np.ndarray  # False olan pikseller kayba ve ölçüte katılmamalı


@dataclass(frozen=True, eq=False)
class HazirSehir:
    """Bütün görüntü istatistiğiyle normallenmiş şehir."""

    sehir: str
    ilk: np.ndarray
    son: np.ndarray
    degisim: np.ndarray
    gecerli: np.ndarray

    def parca(self, pencere: Pencere) -> Parca:
        """Pencerenin gösterdiği alanı kes."""
        y, x = pencere.dilim
        yukseklik, genislik = self.degisim.shape
        if min(pencere.y, pencere.x) < 0 or y.stop > yukseklik or x.stop > genislik:
            raise ValueError(f"{self.sehir}: {pencere} görüntünün dışına taşıyor")
        return Parca(
            self.sehir,
            pencere,
            self.ilk[:, y, x],
            self.son[:, y, x],
            self.degisim[y, x],
            self.gecerli[y, x],
        )


def sehri_normalle(v: SehirVerisi) -> HazirSehir:
    """Her tarihi kendi istatistiğiyle normalle."""
    ilk, son = (normalle(g, gecerli=v.gecerli) for g in (v.goruntu_1, v.goruntu_2))
    return HazirSehir(v.sehir, ilk, son, v.degisim, v.gecerli)


def sehir_hazirla(
    dizin: OscdDizini,
    sehir: str,
    adlar: Iterable[str] = BANT_ADLARI,
    *,
    test_izni: bool = False,
) -> HazirSehir:
    """Şehri oku ve normalle."""
    return sehri_normalle(sehir_oku(dizin, sehir, adlar, test_izni=test_izni))
