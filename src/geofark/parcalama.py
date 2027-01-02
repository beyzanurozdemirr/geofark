"""Şehir görüntülerini modele verilecek sabit boyutlu kare parçalara böler."""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

PARCA_BOYUTU = 96


@dataclass(frozen=True)
class Pencere:
    """Görüntüde sol üst köşesi (y, x) olan kare alan."""

    y: int
    x: int
    boyut: int = PARCA_BOYUTU

    @property
    def dilim(self) -> tuple[slice, slice]:
        """Son iki ekseni (yükseklik, genişlik) kesen dilim."""
        return slice(self.y, self.y + self.boyut), slice(self.x, self.x + self.boyut)


def eksen_konumlari(uzunluk: int, boyut: int, adim: int) -> tuple[int, ...]:
    """Tek eksende parça başlangıçları; son parça gerekirse geri çekilip kenara yaslanır."""
    if not 0 < adim <= boyut:
        raise ValueError(f"Adım 1 ile {boyut} arasında olmalı, yoksa arada boşluk kalır: {adim}")
    if uzunluk < boyut:
        raise ValueError(f"Görüntü kenarı ({uzunluk}) parçadan ({boyut}) kısa")
    son = uzunluk - boyut
    konumlar = tuple(range(0, son + 1, adim))
    return konumlar if konumlar[-1] == son else (*konumlar, son)


def pencereler(
    sekil: tuple[int, int], boyut: int = PARCA_BOYUTU, adim: int | None = None
) -> tuple[Pencere, ...]:
    """Görüntünün her pikselini en az bir kez kapsayan parçalar, satır satır.

    Adım verilmezse parça boyutuna eşittir; yalnızca kenara yaslananlar örtüşür.
    """
    adim = boyut if adim is None else adim
    return tuple(
        Pencere(y, x, boyut)
        for y in eksen_konumlari(sekil[0], boyut, adim)
        for x in eksen_konumlari(sekil[1], boyut, adim)
    )


def tekil_maskeler(sekil: tuple[int, int], parcalar: Sequence[Pencere]) -> list[np.ndarray]:
    """Her parçada, önceki parçaların kapsamadığı pikseller.

    Kenara yaslanan parçalar komşusuyla örtüşür. Ölçüt hesabında yalnızca bu maske
    sayılırsa her piksel skora tam bir kez girer.
    """
    gorulen = np.zeros(sekil, dtype=bool)
    maskeler = []
    for p in parcalar:
        maskeler.append(~gorulen[p.dilim])
        gorulen[p.dilim] = True
    return maskeler
