"""Sentinel-2 bant bilgileri ve projede kullanılan bant grupları.

Merkez dalga boyları Sentinel-2A için yaklaşık değerlerdir.
"""

from collections.abc import Iterable
from dataclasses import dataclass

HEDEF_COZUNURLUK_M = 10


@dataclass(frozen=True)
class Bant:
    """Tek bir Sentinel-2 bandı."""

    ad: str
    aciklama: str
    dalga_boyu_nm: int
    cozunurluk_m: int

    @property
    def olcek(self) -> int:
        """10 m ızgaraya geçerken her eksende gereken büyütme katsayısı."""
        return self.cozunurluk_m // HEDEF_COZUNURLUK_M


# Sıra önemlidir: model girdisindeki kanal sırası bu listeyi izler.
BANTLAR: tuple[Bant, ...] = (
    Bant("B01", "kıyı aerosolü", 443, 60),
    Bant("B02", "mavi", 490, 10),
    Bant("B03", "yeşil", 560, 10),
    Bant("B04", "kırmızı", 665, 10),
    Bant("B05", "kırmızı kenar 1", 705, 20),
    Bant("B06", "kırmızı kenar 2", 740, 20),
    Bant("B07", "kırmızı kenar 3", 783, 20),
    Bant("B08", "yakın kızılötesi", 842, 10),
    Bant("B8A", "dar yakın kızılötesi", 865, 20),
    Bant("B09", "su buharı", 945, 60),
    Bant("B10", "sirüs bulutu", 1375, 60),
    Bant("B11", "kısa dalga kızılötesi 1", 1610, 20),
    Bant("B12", "kısa dalga kızılötesi 2", 2190, 20),
)

BANT_ADLARI: tuple[str, ...] = tuple(b.ad for b in BANTLAR)
RGB: tuple[str, ...] = ("B04", "B03", "B02")
NDWI_BANTLARI: tuple[str, ...] = ("B03", "B08")

_ADA_GORE = {b.ad: b for b in BANTLAR}


def bant(ad: str) -> Bant:
    """Adı verilen bandı döndür; "b8a", "B8" ve "8" gibi yazımları da kabul et."""
    govde = ad.strip().upper().removeprefix("B")
    anahtar = "B" + (govde.zfill(2) if govde.isdigit() else govde)
    try:
        return _ADA_GORE[anahtar]
    except KeyError:
        raise ValueError(f"Bilinmeyen Sentinel-2 bandı: {ad!r}") from None


def kanal_indisleri(adlar: Iterable[str]) -> tuple[int, ...]:
    """Bant adlarını 13 kanallı dizideki sıralarına çevir (verilen sırayı koruyarak)."""
    return tuple(BANT_ADLARI.index(bant(ad).ad) for ad in adlar)
