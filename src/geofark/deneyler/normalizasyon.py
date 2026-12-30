"""Hangi normalizasyon iki tarihi en iyi karşılaştırılabilir hale getirir?

Her yöntemle normallenen iki görüntünün 13 bantlı farkının büyüklüğü alınır ve bu tek
sayının değişen pikselleri değişmeyenlerden ne kadar ayırdığı ölçülür. Ölçü ROC eğrisi altında
kalan alandır (AUC): rastgele bir değişen pikselin, rastgele bir değişmeyen pikselden daha
yüksek fark alma olasılığı. 0,5 yazı tura, 1,0 kusursuz ayrım demektir.

Bu bir model skoru değildir: eşik seçilmez, hiçbir şey eğitilmez.
"""

from collections.abc import Callable, Iterable

import numpy as np

from geofark.deneyler.ortak import deneyi_calistir
from geofark.normalizasyon import KIRPMA, BantIstatistigi, normalle
from geofark.okuma import SehirVerisi, sehir_oku
from geofark.oscd import EGITIM_SEHIRLERI, OscdDizini

L1C_OLCEGI = 10_000  # bu değer yansıtma 1,0 demektir
IQR_SAPMA_ORANI = 1.349  # normal dağılımda çeyrekler açıklığı / standart sapma

Yontem = Callable[[np.ndarray, np.ndarray], np.ndarray]


def ayirma_gucu(skor: np.ndarray, degisim: np.ndarray) -> float:
    """Skorun değişen pikselleri ayırma gücü (AUC); eşit skorlar yarım sayılır."""
    pozitif = int(degisim.sum())
    negatif = degisim.size - pozitif
    if not pozitif or not negatif:
        raise ValueError("AUC için hem değişen hem değişmeyen piksel gerekir")
    _, yer, adet = np.unique(skor, return_inverse=True, return_counts=True)
    sira = np.cumsum(adet) - (adet - 1) / 2
    toplam = sira[yer.reshape(degisim.shape)][degisim].sum()
    return float((toplam - pozitif * (pozitif + 1) / 2) / (pozitif * negatif))


def genel_istatistik(dizin: OscdDizini, sehirler: Iterable[str]) -> BantIstatistigi:
    """Bütün şehirlerin iki tarihindeki geçerli piksellerin ortak istatistiği."""
    adet, toplam, kareler = 0, 0.0, 0.0
    for s in sehirler:
        v = sehir_oku(dizin, s)
        for g in (v.goruntu_1, v.goruntu_2):
            x = g[:, v.gecerli].astype(np.float64)
            adet += x.shape[1]
            toplam = toplam + x.sum(axis=1)
            kareler = kareler + (x**2).sum(axis=1)
    merkez = toplam / adet
    return BantIstatistigi(merkez, np.sqrt(kareler / adet - merkez**2))


def medyan_iqr(goruntu: np.ndarray, gecerli: np.ndarray) -> np.ndarray:
    """Medyanı çıkar, çeyrekler açıklığına böl; uç değerlerden etkilenmeyen z-skoru."""
    c1, orta, c3 = np.percentile(goruntu[:, gecerli], [25, 50, 75], axis=1)
    yayilim = np.maximum((c3 - c1) / IQR_SAPMA_ORANI, 1e-6)
    return normalle(goruntu, BantIstatistigi(orta, yayilim), gecerli=gecerli)


def yuzdelik_2_98(goruntu: np.ndarray, gecerli: np.ndarray) -> np.ndarray:
    """%2 ve %98 değerlerini 0 ve 1'e taşı, dışını kırp (görüntü gösteriminde yaygın)."""
    alt, ust = np.percentile(goruntu[:, gecerli], [2, 98], axis=1)[:, :, None, None]
    return np.clip((goruntu - alt) / np.maximum(ust - alt, 1e-6), 0, 1)


def yontemleri_kur(genel: BantIstatistigi) -> dict[str, Yontem]:
    """Karşılaştırılan yöntemler; her biri (görüntü, geçerli maske) alır."""
    return {
        "yansitma": lambda g, _: g / L1C_OLCEGI,
        "genel_z": lambda g, m: normalle(g, genel, gecerli=m),
        "yuzdelik_2_98": yuzdelik_2_98,
        "medyan_iqr": medyan_iqr,
        "goruntu_z": lambda g, m: normalle(g, gecerli=m),
    }


def _sinirda_kalan(goruntu: np.ndarray, sinirlar: tuple[float, float], maske: np.ndarray) -> float:
    x = goruntu[:, maske]
    return float(((x <= sinirlar[0]) | (x >= sinirlar[1])).mean())


def sehir_olcumu(v: SehirVerisi, yontemler: dict[str, Yontem]) -> dict[str, dict[str, float]]:
    """Şehirde her yöntemin AUC değeri ve değişen piksellerde kırpılan değer oranı."""
    degisen = v.degisim & v.gecerli
    sonuc = {}
    for ad, yontem in yontemler.items():
        ilk, son = yontem(v.goruntu_1, v.gecerli), yontem(v.goruntu_2, v.gecerli)
        fark = np.sqrt(np.mean((son - ilk) ** 2, axis=0))
        sonuc[ad] = {"auc": ayirma_gucu(fark[v.gecerli], v.degisim[v.gecerli])}
        if ad != "yansitma":
            sinirlar = (0.0, 1.0) if ad == "yuzdelik_2_98" else (-KIRPMA, KIRPMA)
            sonuc[ad]["kirpilan"] = np.mean(
                [_sinirda_kalan(g, sinirlar, degisen) for g in (ilk, son)]
            )
    return sonuc


def normalizasyon_deneyi(dizin: OscdDizini, sehirler: Iterable[str] = EGITIM_SEHIRLERI) -> dict:
    """Bütün yöntemleri bütün şehirlerde ölç; ortalamada her şehrin ağırlığı eşittir."""
    sehirler = tuple(sehirler)
    yontemler = yontemleri_kur(genel_istatistik(dizin, sehirler))
    olcum = {s: sehir_olcumu(sehir_oku(dizin, s), yontemler) for s in sehirler}
    ozet = {}
    for ad in yontemler:
        auc = [olcum[s][ad]["auc"] for s in sehirler]
        ozet[ad] = {
            "auc_ortalama": round(float(np.mean(auc)), 4),
            "auc_en_dusuk": round(float(np.min(auc)), 4),
            "yansitmadan_iyi_sehir": sum(
                olcum[s][ad]["auc"] > olcum[s]["yansitma"]["auc"] for s in sehirler
            ),
        }
        if ad != "yansitma":
            oran = np.mean([olcum[s][ad]["kirpilan"] for s in sehirler])
            ozet[ad]["degisende_kirpilan_oran"] = round(float(oran), 5)
    return {
        "olcu": "13 bantlı farkın büyüklüğü için AUC (model skoru değildir)",
        "kirpma": KIRPMA,
        "yontemler": ozet,
        "sehir_auc": {s: {ad: round(olcum[s][ad]["auc"], 4) for ad in yontemler} for s in sehirler},
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(normalizasyon_deneyi, "Normalizasyonları karşılaştır"))
