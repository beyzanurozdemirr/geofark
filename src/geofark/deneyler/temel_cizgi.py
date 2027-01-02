"""Öğrenmeyen yöntemler doğrulama şehirlerinde ne kadar başarılı?

Eşik ve yumuşatma miktarı yalnızca eğitim şehirlerinde seçilir, doğrulama şehirlerine
olduğu gibi uygulanır. Otsu eşiği her görüntünün kendisinden, etiketsiz bulunur.
"""

from collections.abc import Callable, Iterable

import numpy as np

from geofark.ayrim import DOGRULAMA, EGITIM
from geofark.deneyler.ortak import deneyi_calistir
from geofark.esikleme import en_iyi_f1_esigi
from geofark.olcutler import Sayim, say
from geofark.oscd import OscdDizini
from geofark.parcalar import HazirSehir, sehir_hazirla
from geofark.temel_cizgi import fark_skoru, tahmin_et

YUMUSATMALAR = (0.0, 0.5, 1.0, 1.5, 2.0, 3.0, 4.0)

Tahminci = Callable[[HazirSehir], np.ndarray]


def degerlendir(sehirler: Iterable[HazirSehir], tahminci: Tahminci) -> dict:
    """Toplamdaki ve şehir bazındaki ölçütler ile şehir F1'lerinin ortalaması."""
    sayimlar = {h.sehir: say(tahminci(h), h.degisim, h.gecerli) for h in sehirler}
    return {
        "toplam": sum(sayimlar.values(), Sayim()).sozluk(),
        "sehir_f1_ortalama": round(float(np.mean([s.f1 for s in sayimlar.values()])), 4),
        "sehirler": {ad: s.sozluk() for ad, s in sayimlar.items()},
    }


def yumusatma_tara(
    sehirler: Iterable[HazirSehir], yumusatmalar: Iterable[float] = YUMUSATMALAR
) -> list[dict]:
    """Her yumuşatma için eğitimde en iyi sabit eşik ve F1."""
    sehirler = list(sehirler)
    sonuc = []
    for y in yumusatmalar:
        esik, f1 = en_iyi_f1_esigi(
            [(fark_skoru(h, y)[h.gecerli], h.degisim[h.gecerli]) for h in sehirler]
        )
        sonuc.append({"yumusatma": y, "esik": round(esik, 4), "egitim_f1": round(f1, 4)})
    return sonuc


def temel_cizgi_deneyi(
    dizin: OscdDizini,
    egitim: Iterable[str] = EGITIM,
    dogrulama: Iterable[str] = DOGRULAMA,
) -> dict:
    """Ayarları eğitimde seç, dört yöntemi iki kümede ölç."""
    egitim_s = [sehir_hazirla(dizin, s) for s in egitim]
    dogrulama_s = [sehir_hazirla(dizin, s) for s in dogrulama]
    tarama = yumusatma_tara(egitim_s)
    ham = next(t for t in tarama if t["yumusatma"] == 0)
    secilen = max(tarama, key=lambda t: t["egitim_f1"])
    yontemler: dict[str, Tahminci] = {
        "hepsi_degisti": lambda h: h.gecerli.copy(),
        "otsu": tahmin_et,
        "sabit_esik": lambda h: tahmin_et(h, ham["esik"]),
        "yumusatma_sabit_esik": lambda h: tahmin_et(h, secilen["esik"], secilen["yumusatma"]),
    }
    return {
        "ayar_secimi": {"kume": "egitim", "tarama": tarama, "secilen": secilen},
        "yontemler": {
            ad: {"egitim": degerlendir(egitim_s, t), "dogrulama": degerlendir(dogrulama_s, t)}
            for ad, t in yontemler.items()
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(temel_cizgi_deneyi, "Temel çizgiyi ölç"))
