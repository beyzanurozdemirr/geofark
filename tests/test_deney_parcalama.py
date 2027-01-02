import numpy as np
import pytest

from geofark.deneyler.parcalama import adim_ozeti, parcalama_deneyi, yaslanmazsa_kayip
from geofark.okuma import KorumaliEtiket


def test_adim_ozeti_elle_sayimla_ayni():
    etiket = np.zeros((8, 8), dtype=bool)
    etiket[0, 0] = True
    assert adim_ozeti({"a": etiket}, 4, 4) == {
        "parca": 4,
        "degisim_iceren_parca_orani": 0.25,
        "degisen_piksel_orani": round(1 / 64, 5),
        "piksel_basina_ortalama_gorulme": 1.0,
    }
    assert adim_ozeti({"a": etiket}, 4, 2)["parca"] == 9


def test_sigmayan_kenar_kayip_sayilir():
    etiket = np.zeros((10, 8), dtype=bool)
    etiket[0, 0] = etiket[9, 0] = True
    assert yaslanmazsa_kayip({"a": etiket}, 4) == {"piksel": 0.2, "degisen_piksel": 0.5}


def test_deney_mini_veride_calisir(mini_oscd):
    sonuc = parcalama_deneyi(mini_oscd, ("paris",), ("paris",), boyut=12, adimlar=(12, 6))
    assert sonuc["egitim"]["12"] == sonuc["dogrulama"]["12"]
    assert sonuc["egitim"]["12"]["parca"] == 6
    assert sonuc["egitim"]["6"]["parca"] == 15


def test_deney_test_sehrini_kullanamaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        parcalama_deneyi(mini_oscd, ("paris",), ("rio",), boyut=12, adimlar=(12,))
