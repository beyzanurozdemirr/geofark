"""Eğitim parçalarını, etiketi bozmadan çeşitlendirir.

Uydu görüntüsünde "yukarı" yönü anlam taşımaz; döndürülmüş veya aynalanmış bir sahne de
geçerlidir. Değişim etiketi yönsüz olduğu için iki tarih de yer değiştirebilir.
"""

from dataclasses import dataclass

import numpy as np

KONUM_SAYISI = 8  # 4 dönüş x 2 ayna


def konum_degistir(dizi: np.ndarray, kod: int) -> np.ndarray:
    """Son iki ekseni kareye özgü 8 konumdan birine getir; 0 hiçbir şey yapmaz."""
    if not 0 <= kod < KONUM_SAYISI:
        raise ValueError(f"Konum kodu 0 ile {KONUM_SAYISI - 1} arasında olmalı: {kod}")
    if kod >= 4:
        dizi = dizi[..., ::-1]
    return np.rot90(dizi, kod % 4, axes=(-2, -1))


@dataclass(frozen=True)
class Artirma:
    """Bir parçaya uygulanacak değişiklik; iki tarihe ve etikete birlikte uygulanır."""

    konum: int = 0
    tarih_degis: bool = False

    @classmethod
    def sec(cls, uretec: np.random.Generator) -> "Artirma":
        """16 seçenekten birini eşit olasılıkla seç."""
        return cls(int(uretec.integers(KONUM_SAYISI)), bool(uretec.integers(2)))

    def uygula(
        self, ilk: np.ndarray, son: np.ndarray, degisim: np.ndarray, maske: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """Dört diziyi aynı konuma getir, gerekiyorsa tarihleri değiştir."""
        if self.tarih_degis:
            ilk, son = son, ilk
        ilk, son, degisim, maske = (
            konum_degistir(d, self.konum) for d in (ilk, son, degisim, maske)
        )
        return ilk, son, degisim, maske
