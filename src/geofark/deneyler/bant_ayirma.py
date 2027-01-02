"""Hangi bantlar değişimi tek başına gösteriyor?

Her bantta normallenmiş iki tarihin mutlak farkı alınır, değişen pikselleri ayırma gücü (AUC)
ölçülür. Bant gruplarında farkın karekök ortalaması kullanılır. Yalnızca eğitimde kalan
şehirler kullanılır, hiçbir şey eğitilmez; sonuçlar model skoru değildir.
"""

from collections.abc import Iterable

import numpy as np

from geofark.ayrim import EGITIM
from geofark.bantlar import BANT_ADLARI, BANTLAR, RGB, kanal_indisleri
from geofark.deneyler.normalizasyon import ayirma_gucu
from geofark.deneyler.ortak import deneyi_calistir
from geofark.oscd import OscdDizini
from geofark.parcalar import HazirSehir, sehir_hazirla

GRUPLAR: dict[str, tuple[str, ...]] = {
    "RGB": RGB,
    "10 m bantlar": tuple(b.ad for b in BANTLAR if b.cozunurluk_m == 10),
    "10 ve 20 m bantlar": tuple(b.ad for b in BANTLAR if b.cozunurluk_m <= 20),
    "13 bant": BANT_ADLARI,
}


def sehir_bant_olcumu(h: HazirSehir) -> dict:
    """Bir şehirde bant ve grup AUC değerleri ile işaretli ortalama farklar."""
    fark = (h.son - h.ilk)[:, h.gecerli]
    degisim = h.degisim[h.gecerli]
    return {
        "bant_auc": [ayirma_gucu(np.abs(f), degisim) for f in fark],
        # Artı: değişen pikseller, sahnenin geri kalanına göre parlaklaşmış.
        "yon": (fark[:, degisim].mean(axis=1) - fark[:, ~degisim].mean(axis=1)).tolist(),
        "grup_auc": {
            ad: ayirma_gucu(
                np.sqrt(np.mean(fark[list(kanal_indisleri(bantlar))] ** 2, axis=0)), degisim
            )
            for ad, bantlar in GRUPLAR.items()
        },
    }


def bant_ayirma_deneyi(dizin: OscdDizini, sehirler: Iterable[str] = EGITIM) -> dict:
    """Bütün şehirleri ölç; ortalamada her şehrin ağırlığı eşittir."""
    olcum = {s: sehir_bant_olcumu(sehir_hazirla(dizin, s)) for s in sehirler}
    auc = np.array([o["bant_auc"] for o in olcum.values()])
    yon = np.array([o["yon"] for o in olcum.values()])
    return {
        "olcu": "normallenmiş mutlak fark için AUC (model skoru değildir)",
        "sehirler": list(olcum),
        "bantlar": {
            ad: {
                "auc_ortalama": round(float(auc[:, i].mean()), 4),
                "auc_en_dusuk": round(float(auc[:, i].min()), 4),
                "auc_en_yuksek": round(float(auc[:, i].max()), 4),
                "ortalama_yon": round(float(yon[:, i].mean()), 3),
                "parlaklasan_sehir": int((yon[:, i] > 0).sum()),
            }
            for i, ad in enumerate(BANT_ADLARI)
        },
        "gruplar": {
            ad: round(float(np.mean([o["grup_auc"][ad] for o in olcum.values()])), 4)
            for ad in GRUPLAR
        },
        "sehir_grup_auc": {
            s: {ad: round(x, 4) for ad, x in o["grup_auc"].items()} for s, o in olcum.items()
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(bant_ayirma_deneyi, "Bantların ayırma gücünü ölç"))
