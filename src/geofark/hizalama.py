"""Sentinel-2 bantlarını ortak 10 m ızgaraya taşır.

OSCD'nin `_rect` dosyaları zaten 10 m ızgaradadır. Bu modül özgün çözünürlükteki bantlar
içindir: demoya yüklenen görüntüler ve OSCD dışındaki veriler. Ayrıntı: docs/ON_ISLEME.md.
"""

from collections.abc import Iterable, Mapping

import numpy as np
from PIL import Image

from geofark.bantlar import BANT_ADLARI, bant

YONTEMLER: dict[str, Image.Resampling] = {
    "en_yakin": Image.Resampling.NEAREST,
    "dogrusal": Image.Resampling.BILINEAR,
    "kubik": Image.Resampling.BICUBIC,
}
VARSAYILAN_YONTEM = "kubik"
# Kesim sınırı kaba piksele denk gelmeyince bant bir satır veya sütun eksik/fazla olabilir.
BOYUT_PAYI = 1


def izgaraya_tasi(
    dizi: np.ndarray,
    olcek: int,
    hedef_boyut: tuple[int, int],
    *,
    yontem: str = VARSAYILAN_YONTEM,
) -> np.ndarray:
    """Tek bandı `olcek` kat büyütüp `hedef_boyut` (yükseklik, genişlik) olarak döndür.

    Sol üst köşeler çakışık kabul edilir ve katsayı tam sayıdır. Bandı doğrudan hedef boyuta
    esnetmek tek sayılı boyutlarda görüntüyü kaydırır; fazlalık bu yüzden sağdan ve alttan
    kesilir, en çok bir kaba piksellik eksik ise kenar değeriyle tamamlanır.
    """
    if yontem not in YONTEMLER:
        raise ValueError(f"Bilinmeyen yöntem: {yontem!r}. Seçenekler: {', '.join(YONTEMLER)}")
    if dizi.ndim != 2 or dizi.size == 0:
        raise ValueError(f"Bant iki boyutlu ve dolu olmalı, gelen boyut: {dizi.shape}")
    gereken = tuple(-(-h // olcek) for h in hedef_boyut)
    farklar = [v - g for v, g in zip(dizi.shape, gereken, strict=True)]
    if any(abs(f) > BOYUT_PAYI for f in farklar):
        raise ValueError(
            f"Bant boyutu {dizi.shape}, {olcek} kat büyütmede {hedef_boyut} için "
            f"{gereken} olmalı: bant aynı alanı kapsamıyor"
        )
    kaynak = dizi.astype(np.float32)
    eksik = [(0, max(0, -f)) for f in farklar]
    kaynak = np.pad(kaynak, eksik, mode="edge")
    y, x = hedef_boyut
    if olcek == 1:
        return kaynak[:y, :x]
    buyuk = Image.fromarray(kaynak).resize(
        (x, y), YONTEMLER[yontem], box=(0, 0, x / olcek, y / olcek)
    )
    # Kübik yöntem keskin kenarlarda taşar; sıfır altı değer "veri yok" sanılabilir.
    return np.clip(np.asarray(buyuk), kaynak.min(), kaynak.max())


def bantlari_hizala(
    bantlar: Mapping[str, np.ndarray],
    adlar: Iterable[str] = BANT_ADLARI,
    *,
    hedef_boyut: tuple[int, int] | None = None,
    yontem: str = VARSAYILAN_YONTEM,
) -> np.ndarray:
    """Farklı çözünürlükteki bantları (kanal, yükseklik, genişlik) dizisinde topla.

    Kanal sırası `adlar` sırasıdır. `hedef_boyut` verilmezse 10 m bir bandın boyutu kullanılır.
    """
    kaynak = {bant(ad).ad: dizi for ad, dizi in bantlar.items()}
    istenen = [bant(ad) for ad in adlar]
    if eksik := [b.ad for b in istenen if b.ad not in kaynak]:
        raise ValueError(f"Eksik bant: {', '.join(eksik)}")
    if hedef_boyut is None:
        on_metre = [dizi.shape for ad, dizi in kaynak.items() if bant(ad).olcek == 1]
        if not on_metre:
            raise ValueError("10 m bant yok; hedef_boyut verilmeli")
        hedef_boyut = on_metre[0]
    return np.stack(
        [izgaraya_tasi(kaynak[b.ad], b.olcek, hedef_boyut, yontem=yontem) for b in istenen]
    )
