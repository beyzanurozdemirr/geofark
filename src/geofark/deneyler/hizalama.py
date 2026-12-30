"""20 ve 60 m bantlar 10 m ızgaraya hangi yöntemle taşınmalı?

İki bağımsız ölçüm yapılır:

1. Geri kazanma: gerçek 10 m bant blok ortalamasıyla 20 veya 60 m'ye küçültülür, yeniden
   büyütülür ve aslıyla karşılaştırılır. Hata, bandın standart sapmasına bölünür (0 = kusursuz).
2. Verinin hizalı dosyalarıyla uyum: özgün 20 ve 60 m bantlar büyütülür, OSCD'nin kendi
   `_rect` dosyalarıyla ilgileşimine bakılır (1 = aynı). İkinci tarihin `_rect` dosyaları
   birinciye çakıştırılırken kaydırıldığı için yalnızca birinci tarih kullanılır.
"""

from collections.abc import Iterable

import numpy as np

from geofark.bantlar import BANTLAR
from geofark.deneyler.ortak import deneyi_calistir
from geofark.hizalama import YONTEMLER, izgaraya_tasi
from geofark.okuma import bant_oku
from geofark.oscd import EGITIM_SEHIRLERI, OscdDizini

ON_METRE = tuple(b for b in BANTLAR if b.olcek == 1)
KABA = tuple(b for b in BANTLAR if b.olcek > 1)


def blok_ortalamasi(dizi: np.ndarray, kat: int) -> tuple[np.ndarray, np.ndarray]:
    """Diziyi `kat` kat küçült; tam bloklara kırpılmış aslını ve küçüğünü döndür."""
    y, x = (n // kat for n in dizi.shape)
    asil = dizi[: y * kat, : x * kat].astype(np.float32)
    return asil, asil.reshape(y, kat, x, kat).mean(axis=(1, 3))


def geri_kazanma_hatasi(dizi: np.ndarray, kat: int, yontem: str) -> float:
    """Küçültülüp büyütülen bandın aslına göre göreli karekök ortalama hatası."""
    asil, kucuk = blok_ortalamasi(dizi, kat)
    fark = izgaraya_tasi(kucuk, kat, asil.shape, yontem=yontem) - asil
    return float(np.sqrt(np.mean(fark**2, dtype=np.float64)) / asil.std(dtype=np.float64))


def rect_uyumu(dizin: OscdDizini, sehir: str, ad: str, olcek: int, yontem: str) -> float:
    """Büyütülen özgün bant ile verinin hizalı bandı arasındaki ilgileşim."""
    hizali = bant_oku(dizin.bant_yolu(sehir, 1, ad)).astype(np.float64)
    ozgun = bant_oku(dizin.bant_yolu(sehir, 1, ad, hizali=False))
    buyuk = izgaraya_tasi(ozgun, olcek, hizali.shape, yontem=yontem)
    return float(np.corrcoef(buyuk.ravel(), hizali.ravel())[0, 1])


def hizalama_deneyi(dizin: OscdDizini, sehirler: Iterable[str] = EGITIM_SEHIRLERI) -> dict:
    """Her yöntemin iki ölçümdeki ortalamasını hesapla."""
    sehirler = tuple(sehirler)
    keskin = {
        s: [bant_oku(dizin.bant_yolu(s, 1, b.ad, hizali=False)) for b in ON_METRE] for s in sehirler
    }
    yontemler = {}
    for yontem in YONTEMLER:
        hata = {
            kat: np.mean([geri_kazanma_hatasi(g, kat, yontem) for s in sehirler for g in keskin[s]])
            for kat in (2, 6)
        }
        uyum = {
            olcek: np.mean(
                [
                    rect_uyumu(dizin, s, b.ad, olcek, yontem)
                    for s in sehirler
                    for b in KABA
                    if b.olcek == olcek
                ]
            )
            for olcek in (2, 6)
        }
        yontemler[yontem] = {
            "geri_kazanma_hatasi_20m": round(float(hata[2]), 4),
            "geri_kazanma_hatasi_60m": round(float(hata[6]), 4),
            "rect_uyumu_20m": round(float(uyum[2]), 4),
            "rect_uyumu_60m": round(float(uyum[6]), 4),
        }
    return {"sehirler": list(sehirler), "tarih_no": 1, "yontemler": yontemler}


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(hizalama_deneyi, "Büyütme yöntemlerini karşılaştır"))
