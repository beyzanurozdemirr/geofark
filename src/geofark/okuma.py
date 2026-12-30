"""OSCD şehirlerini 10 m ızgarada, modele hazır diziler olarak okur."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import tifffile

from geofark.bantlar import BANT_ADLARI, bant
from geofark.hizalama import bantlari_hizala
from geofark.oscd import ETIKET_DEGISMEDI, ETIKET_DEGISTI, OscdDizini, bolum


class KorumaliEtiket(RuntimeError):
    """Test etiketi, son ölçüm dışında okunmak istendi."""


@dataclass(frozen=True, eq=False)
class SehirVerisi:
    """Bir şehrin iki görüntüsü, etiketi ve geçerli piksel maskesi."""

    sehir: str
    bantlar: tuple[str, ...]
    goruntu_1: np.ndarray  # (kanal, yükseklik, genişlik), float32, ham L1C değerleri
    goruntu_2: np.ndarray
    degisim: np.ndarray  # (yükseklik, genişlik), bool
    gecerli: np.ndarray  # (yükseklik, genişlik), bool


def bant_oku(yol: Path) -> np.ndarray:
    """Tek bantlı TIF dosyasını iki boyutlu dizi olarak oku."""
    dizi = tifffile.imread(yol)
    if dizi.ndim != 2:
        raise ValueError(f"{yol.name}: tek bant beklendi, boyut {dizi.shape}")
    return dizi


def goruntu_oku(
    dizin: OscdDizini,
    sehir: str,
    tarih_no: int,
    adlar: Iterable[str] = BANT_ADLARI,
    *,
    hizali: bool = True,
) -> np.ndarray:
    """Görüntüyü (kanal, yükseklik, genişlik) biçiminde float32 olarak oku.

    `hizali=True` verinin iki tarihi çakıştırılmış dosyalarını kullanır; eğitim bununla
    yapılır. `hizali=False` özgün bantları okuyup 10 m ızgaraya taşır, iki tarihi çakıştırmaz.
    """
    adlar = tuple(bant(ad).ad for ad in adlar)
    dosyalar = {ad: bant_oku(dizin.bant_yolu(sehir, tarih_no, ad, hizali=hizali)) for ad in adlar}
    if not hizali:
        boyut = bant_oku(dizin.bant_yolu(sehir, tarih_no, "B02", hizali=False)).shape
        return bantlari_hizala(dosyalar, adlar, hedef_boyut=boyut)
    boyutlar = {dizi.shape for dizi in dosyalar.values()}
    if len(boyutlar) != 1:
        raise ValueError(f"{sehir}, {tarih_no}. tarih: hizalı bantların boyutu farklı {boyutlar}")
    return np.stack(list(dosyalar.values())).astype(np.float32)


def etiket_oku(dizin: OscdDizini, sehir: str, *, test_izni: bool = False) -> np.ndarray:
    """Etiketi bool dizi olarak oku: True = değişti.

    Test şehirleri yalnızca son ölçümde kullanılır. Eğitim veya model seçimi sırasında
    yanlışlıkla okunmasınlar diye `test_izni=True` açıkça istenir.
    """
    if bolum(sehir) == "test" and not test_izni:
        raise KorumaliEtiket(f"{sehir} test şehri; etiketi için test_izni=True gerekir")
    etiket = bant_oku(dizin.etiket_yolu(sehir))
    if fazla := set(np.unique(etiket).tolist()) - {ETIKET_DEGISMEDI, ETIKET_DEGISTI}:
        raise ValueError(f"{sehir}: etikette beklenmeyen değer {sorted(fazla)}")
    return etiket == ETIKET_DEGISTI


def gecerli_maske(*goruntuler: np.ndarray) -> np.ndarray:
    """Bütün görüntülerin bütün bantlarında dolu pikseller (Sentinel-2'de 0 = veri yok)."""
    return np.logical_and.reduce([(g > 0).all(axis=0) for g in goruntuler])


def sehir_oku(
    dizin: OscdDizini,
    sehir: str,
    adlar: Iterable[str] = BANT_ADLARI,
    *,
    test_izni: bool = False,
) -> SehirVerisi:
    """Şehrin iki tarihini ve etiketini birlikte oku, boyutlarının tuttuğunu denetle."""
    adlar = tuple(bant(ad).ad for ad in adlar)
    degisim = etiket_oku(dizin, sehir, test_izni=test_izni)
    ilk, son = (goruntu_oku(dizin, sehir, no, adlar) for no in (1, 2))
    if not ilk.shape[1:] == son.shape[1:] == degisim.shape:
        raise ValueError(
            f"{sehir}: boyutlar farklı: {ilk.shape[1:]}, {son.shape[1:]}, etiket {degisim.shape}"
        )
    return SehirVerisi(sehir, adlar, ilk, son, degisim, gecerli_maske(ilk, son))
