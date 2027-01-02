import numpy as np
import pytest
import torch
from torch.utils.data import DataLoader

from geofark.olcutler import Sayim, say
from geofark.parcalar import HazirSehir
from geofark.veri_kumesi import ParcaKumesi


@pytest.fixture
def sehirler():
    uretec = np.random.default_rng(0)
    sonuc = []
    for ad, sekil in (("a", (23, 31)), ("b", (16, 20))):
        ilk, son = uretec.normal(size=(2, 3, *sekil)).astype(np.float32)
        gecerli = np.ones(sekil, dtype=bool)
        gecerli[:, -1] = False
        sonuc.append(HazirSehir(ad, ilk, son, uretec.random(sekil) < 0.2, gecerli))
    return sonuc


def test_ornek_turleri_ve_boyutlari(sehirler):
    ornek = ParcaKumesi(sehirler, egitim=True, boyut=8)[0]
    assert ornek["ilk"].shape == ornek["son"].shape == (3, 8, 8)
    assert ornek["ilk"].dtype == ornek["degisim"].dtype == torch.float32
    assert ornek["maske"].dtype == torch.bool


def test_dogrulama_parcalarinin_skoru_butun_goruntuyle_ayni(sehirler):
    kume = ParcaKumesi(sehirler, egitim=False, boyut=8)
    toplam = Sayim()
    for parti in DataLoader(kume, batch_size=5):
        tahmin = (parti["son"] - parti["ilk"]).mean(dim=1) > 0.5
        toplam += say(tahmin.numpy(), parti["degisim"].numpy().astype(bool), parti["maske"].numpy())
    beklenen = sum(
        (say((h.son - h.ilk).mean(axis=0) > 0.5, h.degisim, h.gecerli) for h in sehirler),
        Sayim(),
    )
    assert toplam == beklenen


def test_dogrulamada_artirma_yok(sehirler):
    kume = ParcaKumesi(sehirler, egitim=False, boyut=8)
    for _ in range(3):
        np.testing.assert_array_equal(kume[0]["ilk"], sehirler[0].ilk[:, :8, :8])


def test_egitimde_artirma_degisir_ama_tohumla_yinelenir(sehirler):
    kume = ParcaKumesi(sehirler, egitim=True, boyut=8)

    def dizi(tohum):
        torch.manual_seed(tohum)
        return torch.stack([kume[0]["ilk"] for _ in range(12)])

    assert torch.equal(dizi(1), dizi(1))
    assert len({d.numpy().tobytes() for d in dizi(1)}) > 4


def test_ornek_degisirse_sehir_bozulmaz(sehirler):
    once = sehirler[0].ilk.copy()
    ParcaKumesi(sehirler, egitim=False, boyut=8)[0]["ilk"].zero_()
    np.testing.assert_array_equal(sehirler[0].ilk, once)


def test_sehir_sirasi_parcayla_gelir(sehirler):
    kume = ParcaKumesi(sehirler, egitim=False, boyut=8)
    sira = [kume[i]["sehir"] for i in range(len(kume))]
    assert sira == sorted(sira)
    assert set(sira) == {0, 1}
