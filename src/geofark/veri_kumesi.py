"""Şehir parçalarını PyTorch'a veren veri kümesi. torch gerekir: `pip install -e ".[egitim]"`."""

from collections.abc import Sequence
from typing import TypedDict

import numpy as np
import torch
from torch.utils.data import Dataset

from geofark.artirma import Artirma
from geofark.parcalama import PARCA_BOYUTU, Pencere, pencereler, tekil_maskeler
from geofark.parcalar import HazirSehir

EGITIM_ADIMI = 48  # seçimi: docs/VERI_KESFI.md


class Ornek(TypedDict):
    """Modele giden bir parça."""

    ilk: torch.Tensor  # (kanal, boyut, boyut), float32
    son: torch.Tensor
    degisim: torch.Tensor  # (boyut, boyut), float32, 1 = değişti
    maske: torch.Tensor  # (boyut, boyut), bool; yalnızca True olanlar kayba ve skora girer
    sehir: int  # `sehirler` listesindeki sıra


class ParcaKumesi(Dataset[Ornek]):
    """Bellekteki şehirlerden istendikçe parça keser.

    `egitim=True`: örtüşen parçalar, rastgele artırma. `egitim=False`: örtüşmesiz parçalar,
    artırma yok ve maske her pikseli bir kez saydırır; skorlar bütün görüntüyle aynı çıkar.
    """

    def __init__(
        self, sehirler: Sequence[HazirSehir], *, egitim: bool, boyut: int = PARCA_BOYUTU
    ) -> None:
        self.sehirler = tuple(sehirler)
        self.egitim = egitim
        self._parcalar: list[tuple[int, Pencere, np.ndarray | None]] = []
        adim = min(EGITIM_ADIMI, boyut) if egitim else boyut
        for i, h in enumerate(self.sehirler):
            pen = pencereler(h.degisim.shape, boyut, adim)
            maskeler = [None] * len(pen) if egitim else tekil_maskeler(h.degisim.shape, pen)
            self._parcalar += [(i, p, m) for p, m in zip(pen, maskeler, strict=True)]

    def __len__(self) -> int:
        return len(self._parcalar)

    def __getitem__(self, sira: int) -> Ornek:
        sehir, pencere, tekil = self._parcalar[sira]
        p = self.sehirler[sehir].parca(pencere)
        maske = p.gecerli if tekil is None else p.gecerli & tekil
        diziler = (p.ilk, p.son, p.degisim, maske)
        if self.egitim:
            # Tohum torch'tan gelir: her DataLoader işçisi farklı, aynı manual_seed aynı sonuç.
            tohum = int(torch.randint(2**63 - 1, ()))
            diziler = Artirma.sec(np.random.default_rng(tohum)).uygula(*diziler)
        # Kopya gerekli: torch ters adımlı numpy görünümlerini kabul etmez.
        ilk, son, degisim, maske = (torch.from_numpy(d.copy()) for d in diziler)
        return Ornek(ilk=ilk, son=son, degisim=degisim.float(), maske=maske, sehir=sehir)
