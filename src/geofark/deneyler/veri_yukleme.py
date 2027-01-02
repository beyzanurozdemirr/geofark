"""Partiler yeterince hızlı hazırlanıyor mu, partilerde yeterince değişim var mı?

Süreler çalıştığı bilgisayara bağlıdır. Parti içerikleri tohumla yinelenir.
"""

import os
import time
from collections.abc import Iterable

import numpy as np
import torch
from torch.utils.data import DataLoader

from geofark.ayrim import DOGRULAMA, EGITIM
from geofark.deneyler.ortak import deneyi_calistir
from geofark.oscd import OscdDizini
from geofark.parcalama import PARCA_BOYUTU
from geofark.parcalar import HazirSehir, sehir_hazirla
from geofark.veri_kumesi import ParcaKumesi

PARTI = 16
TOHUM = 0
ISCI_SAYILARI = (0, 2)


def bellek_mb(sehirler: Iterable[HazirSehir]) -> float:
    """Normallenmiş şehirlerin dizilerinin toplam boyutu."""
    return sum(d.nbytes for h in sehirler for d in (h.ilk, h.son, h.degisim, h.gecerli)) / 1e6


def tur_ozeti(kume: ParcaKumesi, parti: int, isci: int) -> tuple[float, np.ndarray]:
    """Bir turu dolaş; parti başına ortalama süreyi (ms) ve değişen piksel oranlarını döndür."""
    torch.manual_seed(TOHUM)
    yukleyici = DataLoader(kume, batch_size=parti, shuffle=True, drop_last=True, num_workers=isci)
    oranlar = []
    basla = time.perf_counter()
    for p in yukleyici:
        oranlar.append(float(p["degisim"][p["maske"]].mean()))
    sure = time.perf_counter() - basla
    if not oranlar:
        raise ValueError(f"{len(kume)} parçadan {parti}'lık parti çıkmıyor")
    return 1000 * sure / len(oranlar), np.array(oranlar)


def veri_yukleme_deneyi(
    dizin: OscdDizini,
    egitim: Iterable[str] = EGITIM,
    dogrulama: Iterable[str] = DOGRULAMA,
    boyut: int = PARCA_BOYUTU,
    parti: int = PARTI,
    isciler: Iterable[int] = ISCI_SAYILARI,
) -> dict:
    """Yükleme hızını, bellek kullanımını ve rastgele partilerin içeriğini ölç."""
    egitim_s = [sehir_hazirla(dizin, s) for s in egitim]
    dogrulama_s = [sehir_hazirla(dizin, s) for s in dogrulama]
    kume = ParcaKumesi(egitim_s, egitim=True, boyut=boyut)
    olcum = {isci: tur_ozeti(kume, parti, isci) for isci in isciler}
    oranlar = next(iter(olcum.values()))[1]
    return {
        "parca_boyutu": boyut,
        "parti_boyutu": parti,
        "tohum": TOHUM,
        "islemci_cekirdegi": os.cpu_count(),
        "egitim_parcasi": len(kume),
        "dogrulama_parcasi": len(ParcaKumesi(dogrulama_s, egitim=False, boyut=boyut)),
        "bellek_mb": {
            "egitim": round(bellek_mb(egitim_s)),
            "dogrulama": round(bellek_mb(dogrulama_s)),
        },
        "parti_hazirlama_ms": {str(isci): round(ms, 1) for isci, (ms, _) in olcum.items()},
        "partide_degisen_piksel_orani": {
            "parti_sayisi": len(oranlar),
            "en_dusuk": round(float(oranlar.min()), 5),
            "ortanca": round(float(np.median(oranlar)), 5),
            "en_yuksek": round(float(oranlar.max()), 5),
            "degisimsiz_parti": int((oranlar == 0).sum()),
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(veri_yukleme_deneyi, "Veri yüklemeyi ölç"))
