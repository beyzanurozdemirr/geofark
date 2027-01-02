"""Değişim ne kadar seyrek, değişen alanlar ne kadar küçük?

Yalnızca eğitimde kalan şehirlere bakılır; doğrulama şehirleri model kararlarını etkilemesin.
Köşeden değen pikseller aynı alan sayılır (8 komşuluk). Bir piksel 10 x 10 m, yani 0,01 hektardır.
"""

from collections.abc import Iterable

import numpy as np
from scipy import ndimage

from geofark.ayrim import EGITIM
from geofark.deneyler.ortak import deneyi_calistir
from geofark.okuma import etiket_oku
from geofark.oscd import OscdDizini

KOMSULUK = np.ones((3, 3), dtype=bool)
KUCUK_ALAN = 10  # piksel; 0,1 hektar
ALAN_YUZDELIKLERI = (10, 25, 50, 75, 90)


def alan_boyutlari(degisim: np.ndarray) -> np.ndarray:
    """Birbirine bağlı her değişim alanının piksel sayısı."""
    etiketli, _ = ndimage.label(degisim, structure=KOMSULUK)
    return np.bincount(etiketli.ravel())[1:]


def sinir_orani(degisim: np.ndarray) -> float:
    """Değişen piksellerden, değişmeyen bir piksele komşu olanların oranı."""
    # Görüntü kenarı sınır sayılmaz: ötesinde ne olduğu bilinmiyor.
    ic = ndimage.binary_erosion(degisim, structure=KOMSULUK, border_value=1)
    return float(1 - ic.sum() / degisim.sum())


def sinif_dengesi_deneyi(dizin: OscdDizini, sehirler: Iterable[str] = EGITIM) -> dict:
    """Şehir bazında ve toplamda değişim oranı ile alan boyutları."""
    etiketler = {s: etiket_oku(dizin, s) for s in sehirler}
    alanlar = {s: alan_boyutlari(e) for s, e in etiketler.items()}
    hepsi = np.concatenate(list(alanlar.values()))
    piksel = sum(e.size for e in etiketler.values())
    degisen = int(hepsi.sum())
    kucuk = hepsi < KUCUK_ALAN
    sinirdaki = sum(sinir_orani(e) * e.sum() for e in etiketler.values() if e.any())
    return {
        "toplam": {
            "piksel": piksel,
            "degisen_piksel": degisen,
            "degisim_orani": round(degisen / piksel, 5),
            "degismeyen_bolu_degisen": round((piksel - degisen) / degisen, 1),
            "alan_sayisi": len(hepsi),
            "alan_yuzdelikleri": {
                str(y): round(float(np.percentile(hepsi, y)), 1) for y in ALAN_YUZDELIKLERI
            },
            "kucuk_alan_siniri": KUCUK_ALAN,
            "kucuk_alan_orani": round(float(kucuk.mean()), 4),
            "kucuk_alanlarin_piksel_payi": round(float(hepsi[kucuk].sum() / degisen), 4),
            "en_buyuk_yuzde_onun_piksel_payi": round(
                float(np.sort(hepsi)[-max(1, len(hepsi) // 10) :].sum() / degisen), 4
            ),
            "sinirdaki_degisen_piksel_orani": round(float(sinirdaki / degisen), 4),
        },
        "sehirler": {
            s: {
                "degisim_orani": round(float(e.mean()), 5),
                "alan_sayisi": len(alanlar[s]),
                "ortanca_alan": float(np.median(alanlar[s])),
                "en_buyuk_alan": int(alanlar[s].max()),
            }
            for s, e in etiketler.items()
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(sinif_dengesi_deneyi, "Sınıf dengesini ölç"))
