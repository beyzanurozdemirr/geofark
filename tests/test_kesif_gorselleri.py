from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from geofark.deneyler.kesif_gorselleri import (
    en_degisen_pencere,
    gorselleri_yaz,
    gosterim_icin_ger,
)
from geofark.parcalama import Pencere

SONUCLAR = Path(__file__).parents[1] / "results"


def test_en_degisen_pencere_bulunur():
    degisim = np.zeros((24, 24), dtype=bool)
    degisim[1, 1] = True
    degisim[10:14, 18:20] = True
    assert en_degisen_pencere(degisim, 8) == Pencere(8, 16, 8)


def test_gosterim_araligi_sifir_bir():
    goruntu = np.random.default_rng(0).normal(1000, 300, (3, 20, 30))
    resim = gosterim_icin_ger(goruntu)
    assert resim.shape == (20, 30, 3)
    assert (resim.min(), resim.max()) == (0, 1)
    assert np.isfinite(gosterim_icin_ger(np.ones((3, 4, 4)))).all()


def test_gorseller_yazilir(mini_oscd, tmp_path):
    yollar = gorselleri_yaz(mini_oscd, SONUCLAR, tmp_path / "g", ("paris",), boyut=12)
    assert len(yollar) == 3
    for yol in yollar:
        with Image.open(yol) as resim:
            assert min(resim.size) > 200


@pytest.mark.parametrize("sehir", ["rio", "nantes"])
def test_kesif_gorseline_test_ve_dogrulama_sehri_giremez(mini_oscd, tmp_path, sehir):
    with pytest.raises(ValueError, match="yalnızca eğitim"):
        gorselleri_yaz(mini_oscd, SONUCLAR, tmp_path, (sehir,))
