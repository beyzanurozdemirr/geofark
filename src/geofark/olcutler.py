"""Değişim sınıfının ölçütleri: kesinlik, duyarlılık, F1 ve IoU.

Önce piksel sayıları toplanır, ölçüt en son hesaplanır. Parçaların F1 değerlerini ortalamak
başka (ve değişim içermeyen parçalarda tanımsız) bir sonuç verir.
"""

from dataclasses import dataclass

import numpy as np


def _oran(pay: int, payda: int) -> float:
    return pay / payda if payda else 0.0


@dataclass(frozen=True)
class Sayim:
    """Karışıklık matrisi; "pozitif" değişti demektir. Sayımlar toplanabilir."""

    dogru_pozitif: int = 0
    yanlis_pozitif: int = 0
    yanlis_negatif: int = 0
    dogru_negatif: int = 0

    def __add__(self, diger: "Sayim") -> "Sayim":
        return Sayim(
            self.dogru_pozitif + diger.dogru_pozitif,
            self.yanlis_pozitif + diger.yanlis_pozitif,
            self.yanlis_negatif + diger.yanlis_negatif,
            self.dogru_negatif + diger.dogru_negatif,
        )

    @property
    def kesinlik(self) -> float:
        """Değişti denenlerin ne kadarı gerçekten değişmiş?"""
        return _oran(self.dogru_pozitif, self.dogru_pozitif + self.yanlis_pozitif)

    @property
    def duyarlilik(self) -> float:
        """Gerçekten değişenlerin ne kadarı bulunmuş?"""
        return _oran(self.dogru_pozitif, self.dogru_pozitif + self.yanlis_negatif)

    @property
    def f1(self) -> float:
        """Kesinlik ile duyarlılığın harmonik ortalaması."""
        hata = self.yanlis_pozitif + self.yanlis_negatif
        return _oran(2 * self.dogru_pozitif, 2 * self.dogru_pozitif + hata)

    @property
    def iou(self) -> float:
        """Tahmin ile etiketin kesişimi bölü birleşimi."""
        hata = self.yanlis_pozitif + self.yanlis_negatif
        return _oran(self.dogru_pozitif, self.dogru_pozitif + hata)

    def sozluk(self) -> dict[str, float]:
        """Sonuç dosyalarına yazılan ölçütler."""
        return {
            "f1": round(self.f1, 4),
            "iou": round(self.iou, 4),
            "kesinlik": round(self.kesinlik, 4),
            "duyarlilik": round(self.duyarlilik, 4),
        }


def say(tahmin: np.ndarray, degisim: np.ndarray, maske: np.ndarray | None = None) -> Sayim:
    """Bool tahmini etiketle karşılaştır; yalnızca `maske` içindeki pikseller sayılır."""
    for ad, dizi in (("tahmin", tahmin), ("etiket", degisim), ("maske", maske)):
        if dizi is not None and dizi.dtype != bool:
            # Olasılık veya 1/2 kodlu etiket sessizce yanlış sayılmasın.
            raise TypeError(f"{ad} bool olmalı, gelen tür: {dizi.dtype}")
    if tahmin.shape != degisim.shape or (maske is not None and maske.shape != degisim.shape):
        raise ValueError(f"Boyutlar farklı: tahmin {tahmin.shape}, etiket {degisim.shape}")
    if maske is not None:
        tahmin, degisim = tahmin[maske], degisim[maske]
    dp = int((tahmin & degisim).sum())
    yp, yn = int(tahmin.sum()) - dp, int(degisim.sum()) - dp
    return Sayim(dp, yp, yn, degisim.size - dp - yp - yn)
