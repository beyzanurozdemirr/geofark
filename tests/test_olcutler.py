import numpy as np
import pytest

from geofark.olcutler import Sayim, say
from geofark.parcalama import pencereler, tekil_maskeler

ETIKET = np.array([[1, 1, 0, 0], [1, 1, 0, 0]], dtype=bool)
TAHMIN = np.array([[1, 0, 1, 0], [1, 1, 0, 0]], dtype=bool)


def test_elle_hesaplanan_olcutler():
    s = say(TAHMIN, ETIKET)
    assert s == Sayim(3, 1, 1, 3)
    assert s.sozluk() == {"f1": 0.75, "iou": 0.6, "kesinlik": 0.75, "duyarlilik": 0.75}


def test_f1_ve_iou_ayni_bilgiyi_tasir():
    s = Sayim(7, 5, 2, 100)
    assert s.iou == pytest.approx(s.f1 / (2 - s.f1))
    assert s.f1 == pytest.approx(2 * s.kesinlik * s.duyarlilik / (s.kesinlik + s.duyarlilik))


def test_hicbir_sey_degismedi_diyen_sifir_alir():
    s = say(np.zeros_like(ETIKET), ETIKET)
    assert set(s.sozluk().values()) == {0.0}


def test_maske_disindaki_piksel_sayilmaz():
    maske = TAHMIN == ETIKET
    s = say(TAHMIN, ETIKET, maske)
    assert s.f1 == 1
    assert s == Sayim(3, 0, 0, 3)


def test_ortusen_parcalarin_toplami_butun_goruntuyle_ayni():
    uretec = np.random.default_rng(0)
    etiket, tahmin = uretec.random((2, 23, 31)) < 0.3
    pen = pencereler(etiket.shape, 8)
    toplam = sum(
        (
            say(tahmin[p.dilim], etiket[p.dilim], m)
            for p, m in zip(pen, tekil_maskeler(etiket.shape, pen), strict=True)
        ),
        Sayim(),
    )
    assert toplam == say(tahmin, etiket)


def test_bool_olmayan_girdi_reddedilir():
    with pytest.raises(TypeError, match="tahmin bool"):
        say(TAHMIN.astype(float), ETIKET)
    with pytest.raises(TypeError, match="etiket bool"):
        say(TAHMIN, ETIKET.astype(np.uint8) + 1)


def test_farkli_boyut_reddedilir():
    with pytest.raises(ValueError, match="Boyutlar"):
        say(TAHMIN[:1], ETIKET)
