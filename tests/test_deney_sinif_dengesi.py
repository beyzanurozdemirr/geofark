import numpy as np
import pytest

from geofark.deneyler.sinif_dengesi import alan_boyutlari, sinif_dengesi_deneyi, sinir_orani
from geofark.okuma import KorumaliEtiket


def test_koseden_degen_pikseller_tek_alandir():
    degisim = np.array([[1, 0, 0, 1], [0, 1, 0, 1], [0, 0, 0, 0]], dtype=bool)
    assert sorted(alan_boyutlari(degisim)) == [2, 2]


def test_degisimsiz_goruntude_alan_yok():
    assert alan_boyutlari(np.zeros((4, 4), dtype=bool)).size == 0


def test_sinir_orani_ic_pikselleri_ayirir():
    degisim = np.zeros((9, 9), dtype=bool)
    degisim[2:7, 2:7] = True  # 25 piksel, 9 tanesi içeride
    assert sinir_orani(degisim) == pytest.approx(16 / 25)
    assert sinir_orani(np.ones((5, 5), dtype=bool)) == 0


def test_mini_veride_tek_alan_bulunur(mini_oscd):
    toplam = sinif_dengesi_deneyi(mini_oscd, ("paris",))["toplam"]
    assert (toplam["alan_sayisi"], toplam["degisen_piksel"]) == (1, 36)
    assert toplam["degismeyen_bolu_degisen"] == 23
    assert toplam["sinirdaki_degisen_piksel_orani"] == pytest.approx(20 / 36, abs=1e-4)


def test_deney_test_sehrini_kullanamaz(mini_oscd):
    with pytest.raises(KorumaliEtiket):
        sinif_dengesi_deneyi(mini_oscd, ("rio",))
