import numpy as np
import pytest

from geofark.deneyler.veri_yukleme import tur_ozeti, veri_yukleme_deneyi
from geofark.parcalar import sehir_hazirla
from geofark.veri_kumesi import ParcaKumesi


def test_deney_mini_veride_calisir(mini_oscd):
    sonuc = veri_yukleme_deneyi(mini_oscd, ("paris",), ("paris",), boyut=12, parti=2, isciler=(0,))
    assert sonuc["egitim_parcasi"] == sonuc["dogrulama_parcasi"] == 6
    oran = sonuc["partide_degisen_piksel_orani"]
    assert oran["parti_sayisi"] == 3
    assert 0 <= oran["en_dusuk"] <= oran["ortanca"] <= oran["en_yuksek"] <= 1


def test_parti_icerigi_yinelenir(mini_oscd):
    kume = ParcaKumesi([sehir_hazirla(mini_oscd, "paris")], egitim=True, boyut=12)
    np.testing.assert_array_equal(tur_ozeti(kume, 2, 0)[1], tur_ozeti(kume, 2, 0)[1])


def test_partiye_yetmeyen_veri_hata_verir(mini_oscd):
    kume = ParcaKumesi([sehir_hazirla(mini_oscd, "paris")], egitim=True, boyut=12)
    with pytest.raises(ValueError, match="parti çıkmıyor"):
        tur_ozeti(kume, 100, 0)
