"""Testlerde kullanılan küçük, sentetik OSCD kopyası."""

import numpy as np
import pytest
import tifffile
from PIL import Image

from geofark.bantlar import BANTLAR
from geofark.oscd import ETIKET_DEGISMEDI, ETIKET_DEGISTI, OscdDizini

MINI_BOYUT = (24, 36)
MINI_SEHIRLER = ("paris", "rio")


@pytest.fixture
def mini_oscd(tmp_path):
    """Bir eğitim, bir test şehri içeren 24x36 piksellik veri; gerçek dizin düzeniyle aynı."""
    uretec = np.random.default_rng(0)
    dizin = OscdDizini(tmp_path / "oscd")
    y, x = MINI_BOYUT
    degisim = np.zeros(MINI_BOYUT, dtype=bool)
    degisim[4:10, 6:12] = True
    for sehir in MINI_SEHIRLER:
        gorsel_dizini = dizin.sehir_dizini(sehir)
        for no in (1, 2):
            (gorsel_dizini / f"imgs_{no}").mkdir(parents=True)
            (gorsel_dizini / f"imgs_{no}_rect").mkdir()
            for b in BANTLAR:
                ozgun = uretec.integers(500, 4000, (y // b.olcek, x // b.olcek), dtype=np.uint16)
                tifffile.imwrite(gorsel_dizini / f"imgs_{no}" / f"S2A_T31_{b.ad}.tif", ozgun)
                hizali = ozgun.repeat(b.olcek, axis=0).repeat(b.olcek, axis=1)
                tifffile.imwrite(dizin.bant_yolu(sehir, no, b.ad), hizali)
        (gorsel_dizini / "dates.txt").write_text("date_1: 20160101\ndate_2: 20180101\n")
        etiket = np.where(degisim, ETIKET_DEGISTI, ETIKET_DEGISMEDI).astype(np.uint8)
        dizin.etiket_yolu(sehir).parent.mkdir(parents=True)
        tifffile.imwrite(dizin.etiket_yolu(sehir), etiket)
        Image.fromarray(degisim.astype(np.uint8) * 255).save(dizin.etiket_png_yolu(sehir))
    return dizin
