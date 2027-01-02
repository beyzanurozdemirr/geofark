"""Doğrulama kümesi hangi eğitim şehirlerinden oluşmalı?

Doğrulama şehirleri eğitimde kalanlara üç bakımdan benzemeli: değişen piksel oranı, ortalama
zorluk ve zorluğun şehirler arasındaki yayılımı. Zorluk, normallenmiş iki görüntü farkının
değişimi ayırma gücüyle (AUC) ölçülür; düşük AUC zor şehir demektir.

Koşulları sağlayan bütün dörtlüler sayılır, toplam dengesizliği en küçük olan seçilir. Seçim
model skoruna bakmadan, hiçbir model eğitilmeden yapılır.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from itertools import combinations

import numpy as np

from geofark.deneyler.normalizasyon import ayirma_gucu
from geofark.deneyler.ortak import deneyi_calistir
from geofark.normalizasyon import normalle
from geofark.okuma import SehirVerisi, sehir_oku
from geofark.oscd import EGITIM_SEHIRLERI, OscdDizini

SEHIR_SAYISI = 4
PIKSEL_PAYI = (0.17, 0.23)
# Aralarında yaklaşık 300 m var; ayrı kümelere düşerlerse doğrulama bağımsız olmaz.
BIRLIKTE_KALACAKLAR: tuple[tuple[str, ...], ...] = (("paris", "bercy"),)
AUC_OLCEGI = 0.1  # 0,1'lik AUC farkı, değişim oranındaki yaklaşık e katlık farka denk sayılır


@dataclass(frozen=True)
class SehirOzeti:
    """Seçimde kullanılan şehir büyüklükleri."""

    piksel: int
    degisen: int
    auc: float


def sehir_ozeti(v: SehirVerisi) -> SehirOzeti:
    """Şehrin piksel sayısını, değişen piksel sayısını ve fark AUC değerini hesapla."""
    ilk, son = (normalle(g, gecerli=v.gecerli) for g in (v.goruntu_1, v.goruntu_2))
    fark = np.sqrt(np.mean((son - ilk) ** 2, axis=0))
    auc = ayirma_gucu(fark[v.gecerli], v.degisim[v.gecerli])
    return SehirOzeti(v.degisim.size, int(v.degisim.sum()), auc)


def _degisim_orani(ozetler: Sequence[SehirOzeti]) -> float:
    return sum(o.degisen for o in ozetler) / sum(o.piksel for o in ozetler)


def dengesizlik(dogrulama: Sequence[SehirOzeti], egitim: Sequence[SehirOzeti]) -> dict[str, float]:
    """İki kümenin üç bakımdan farkı; hepsi 0 ise kümeler aynı görünür."""
    d, e = (np.array([o.auc for o in kume]) for kume in (dogrulama, egitim))
    return {
        "degisim_orani": abs(float(np.log(_degisim_orani(dogrulama) / _degisim_orani(egitim)))),
        "auc_ortalama": abs(float(d.mean() - e.mean())) / AUC_OLCEGI,
        "auc_yayilim": abs(float(d.std() - e.std())) / AUC_OLCEGI,
    }


def adaylar(ozetler: Mapping[str, SehirOzeti], adet: int = SEHIR_SAYISI) -> list[dict]:
    """Koşulları sağlayan bütün doğrulama kümeleri, en dengelisi başta."""
    toplam = sum(o.piksel for o in ozetler.values())
    sonuc = []
    for secim in combinations(ozetler, adet):
        if any(0 < len(set(grup) & set(secim)) < len(grup) for grup in BIRLIKTE_KALACAKLAR):
            continue
        pay = sum(ozetler[s].piksel for s in secim) / toplam
        if not PIKSEL_PAYI[0] <= pay <= PIKSEL_PAYI[1]:
            continue
        dogrulama = [ozetler[s] for s in secim]
        egitim = [o for s, o in ozetler.items() if s not in secim]
        fark = dengesizlik(dogrulama, egitim)
        sonuc.append(
            {
                "sehirler": list(secim),
                "piksel_payi": round(pay, 4),
                "degisim_orani": round(_degisim_orani(dogrulama), 5),
                "egitim_degisim_orani": round(_degisim_orani(egitim), 5),
                "dengesizlik": {ad: round(x, 4) for ad, x in fark.items()},
                "toplam": round(sum(fark.values()), 4),
            }
        )
    return sorted(sonuc, key=lambda a: (a["toplam"], a["sehirler"]))


def ayrim_deneyi(dizin: OscdDizini, sehirler: Iterable[str] = EGITIM_SEHIRLERI) -> dict:
    """Şehirleri ölç, adayları sırala, en dengelisini seç."""
    ozetler = {s: sehir_ozeti(sehir_oku(dizin, s)) for s in sehirler}
    liste = adaylar(ozetler)
    if not liste:
        raise ValueError("Koşulları sağlayan doğrulama kümesi yok")
    return {
        "kosullar": {
            "sehir_sayisi": SEHIR_SAYISI,
            "piksel_payi": list(PIKSEL_PAYI),
            "birlikte_kalacaklar": [list(g) for g in BIRLIKTE_KALACAKLAR],
        },
        "aday_sayisi": len(liste),
        "secilen": liste[0],
        "sonraki_adaylar": liste[1:5],
        "sehirler": {
            s: {"piksel": o.piksel, "degisen": o.degisen, "auc": round(o.auc, 4)}
            for s, o in ozetler.items()
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(ayrim_deneyi, "Dengeli doğrulama kümesini seç"))
