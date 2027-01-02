import json

import numpy as np
import pytest
from PIL import Image

from geofark.deneyler.hata_haritasi import hata_haritasi, hata_siniflari, hatayi_boya, main


def test_dort_durum_dogru_kodlanir():
    tahmin = np.array([True, True, False, False, True])
    degisim = np.array([True, False, True, False, False])
    gecerli = np.array([True, True, True, True, False])
    assert hata_siniflari(tahmin, degisim, gecerli).tolist() == [1, 2, 3, 0, 0]


def test_boyama_yalnizca_kodlu_pikselleri_renklendirir():
    resim = np.full((1, 4, 3), 0.5)
    boyali = hatayi_boya(resim, np.array([[0, 1, 2, 3]]))
    assert np.ptp(boyali[0, 0]) == 0
    assert len({tuple(p) for p in boyali[0]}) == 4


def test_harita_dosyasi_yazilir(mini_oscd, tmp_path):
    sonuc = tmp_path / "s.json"
    sonuc.write_text(json.dumps({"ayar_secimi": {"secilen": {"esik": 1.5, "yumusatma": 1.0}}}))
    cikti = tmp_path / "alt" / "h.png"
    argv = [f"--veri={mini_oscd.kok}", f"--sonuc={sonuc}", f"--cikti={cikti}"]
    assert main([*argv, "--sehirler", "paris"]) == 0
    with Image.open(cikti) as resim:
        assert min(resim.size) > 300


@pytest.mark.parametrize("sehir", ["rio", "rennes"])
def test_dogrulama_ve_test_sehri_cizilmez(mini_oscd, sehir):
    with pytest.raises(ValueError, match="eğitim şehirleri"):
        hata_haritasi(mini_oscd, (sehir,), {"esik": 1.0, "yumusatma": 0.0})
