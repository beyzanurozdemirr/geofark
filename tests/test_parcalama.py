import numpy as np
import pytest

from geofark.parcalama import Pencere, eksen_konumlari, pencereler, tekil_maskeler


@pytest.mark.parametrize(
    ("uzunluk", "adim", "beklenen"),
    [
        (96, 96, (0,)),
        (192, 96, (0, 96)),
        (200, 96, (0, 96, 104)),
        (200, 48, (0, 48, 96, 104)),
    ],
)
def test_son_parca_kenara_yaslanir(uzunluk, adim, beklenen):
    assert eksen_konumlari(uzunluk, 96, adim) == beklenen


def test_parcadan_kucuk_goruntu_reddedilir():
    with pytest.raises(ValueError, match="kısa"):
        eksen_konumlari(95, 96, 96)


@pytest.mark.parametrize("adim", [0, -1, 97])
def test_bosluk_birakan_adim_reddedilir(adim):
    with pytest.raises(ValueError, match="Adım"):
        eksen_konumlari(300, 96, adim)


def test_pencere_dilimi_kanal_eksenini_korur():
    parca = np.zeros((13, 40, 50))[..., *Pencere(4, 6, 8).dilim]
    assert parca.shape == (13, 8, 8)


@pytest.mark.parametrize("adim", [8, 5, 3])
@pytest.mark.parametrize("sekil", [(8, 8), (17, 24), (23, 31)])
def test_her_piksel_kapsanir_ve_tekil_maskede_bir_kez_sayilir(sekil, adim):
    parcalar = pencereler(sekil, 8, adim)
    sayim = np.zeros(sekil, dtype=int)
    for p, maske in zip(parcalar, tekil_maskeler(sekil, parcalar), strict=True):
        assert maske.shape == (8, 8)
        sayim[p.dilim] += maske
    assert (sayim == 1).all()
    assert len(set(parcalar)) == len(parcalar)


def test_adim_verilmezse_parca_boyutu_kullanilir():
    assert pencereler((16, 24), 8) == pencereler((16, 24), 8, 8)
    assert len(pencereler((16, 24), 8)) == 6
