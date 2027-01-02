"""Eğitim parçaları hangi adımla kesilmeli?

Her adım için parça sayısı, değişim içeren parça oranı ve parçalardaki değişen piksel oranı
sayılır. Ayrıca kenara yaslama yapılmasaydı kaç pikselin hiç görülmeyeceği hesaplanır.
"""

from collections.abc import Iterable, Mapping

import numpy as np

from geofark.ayrim import DOGRULAMA, EGITIM
from geofark.deneyler.ortak import deneyi_calistir
from geofark.okuma import etiket_oku
from geofark.oscd import OscdDizini
from geofark.parcalama import PARCA_BOYUTU, pencereler

ADIMLAR = (96, 48, 24)


def adim_ozeti(etiketler: Mapping[str, np.ndarray], boyut: int, adim: int) -> dict:
    """Bir adımla kesilen bütün parçaların sayımı."""
    degisen = np.array(
        [e[p.dilim].sum() for e in etiketler.values() for p in pencereler(e.shape, boyut, adim)]
    )
    piksel = sum(e.size for e in etiketler.values())
    return {
        "parca": len(degisen),
        "degisim_iceren_parca_orani": round(float((degisen > 0).mean()), 4),
        "degisen_piksel_orani": round(float(degisen.sum() / (len(degisen) * boyut**2)), 5),
        "piksel_basina_ortalama_gorulme": round(len(degisen) * boyut**2 / piksel, 2),
    }


def yaslanmazsa_kayip(etiketler: Mapping[str, np.ndarray], boyut: int) -> dict:
    """Yalnızca tam sığan, örtüşmeyen parçalar alınsa dışarıda kalan piksel oranları."""
    kalan = {
        ad: e[: e.shape[0] // boyut * boyut, : e.shape[1] // boyut * boyut]
        for ad, e in etiketler.items()
    }
    return {
        "piksel": round(
            1 - sum(e.size for e in kalan.values()) / sum(e.size for e in etiketler.values()), 4
        ),
        "degisen_piksel": round(
            1
            - float(
                sum(e.sum() for e in kalan.values()) / sum(e.sum() for e in etiketler.values())
            ),
            4,
        ),
    }


def parcalama_deneyi(
    dizin: OscdDizini,
    egitim: Iterable[str] = EGITIM,
    dogrulama: Iterable[str] = DOGRULAMA,
    boyut: int = PARCA_BOYUTU,
    adimlar: Iterable[int] = ADIMLAR,
) -> dict:
    """Eğitimi bütün adımlarla, doğrulamayı örtüşmesiz adımla say."""
    egitim_etiketleri = {s: etiket_oku(dizin, s) for s in egitim}
    dogrulama_etiketleri = {s: etiket_oku(dizin, s) for s in dogrulama}
    return {
        "parca_boyutu": boyut,
        "egitim": {str(a): adim_ozeti(egitim_etiketleri, boyut, a) for a in adimlar},
        "dogrulama": {str(boyut): adim_ozeti(dogrulama_etiketleri, boyut, boyut)},
        "kenara_yaslanmazsa_kayip": {
            "egitim": yaslanmazsa_kayip(egitim_etiketleri, boyut),
            "dogrulama": yaslanmazsa_kayip(dogrulama_etiketleri, boyut),
        },
    }


if __name__ == "__main__":
    raise SystemExit(deneyi_calistir(parcalama_deneyi, "Parçalama adımlarını karşılaştır"))
