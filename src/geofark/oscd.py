"""OSCD veri kümesinin sabit bilgileri: arşivler, şehirler, etiket kodları, dizin düzeni.

Veri: Daudt ve ark., IGARSS 2018. Lisans: CC BY-NC-SA 4.0. Ayrıntı: docs/VERI_KARTI.md.
"""

from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote

from geofark.bantlar import bant

HF_DEPOSU = "hkristen/oscd"
# Sürüm sabittir: uzak depo değişse bile herkes aynı dosyaları indirir.
HF_SURUMU = "4958d786c1389ede1511d91a6ecf1a75c4074933"

# Verinin README dosyası etiketleri 0/1 diye anlatır, TIF dosyalarında ise 1/2 yazar.
ETIKET_DEGISMEDI = 1
ETIKET_DEGISTI = 2


@dataclass(frozen=True)
class Arsiv:
    """İndirilecek bir zip dosyası ve beklenen özeti."""

    ad: str
    uzak_ad: str
    boyut: int
    sha256: str
    hedef: str

    @property
    def url(self) -> str:
        """Dosyanın sabit sürüme bağlı indirme adresi."""
        kok = f"https://huggingface.co/datasets/{HF_DEPOSU}/resolve/{HF_SURUMU}"
        return f"{kok}/{quote(self.uzak_ad)}"


ARSIVLER: tuple[Arsiv, ...] = (
    Arsiv(
        ad="images.zip",
        uzak_ad="Onera Satellite Change Detection dataset - Images.zip",
        boyut=512_716_711,
        sha256="940b87887511058a933e67cd6d0e43e2eb825a55d8e79a50983dee7f23003656",
        hedef="goruntuler",
    ),
    Arsiv(
        ad="train_labels.zip",
        uzak_ad="Onera Satellite Change Detection dataset - Train Labels.zip",
        boyut=137_873,
        sha256="89fb54cd12ad0dbea6c447528139dec305b865294215434bf6dd170fb8fd3ca5",
        hedef="etiketler/egitim",
    ),
    Arsiv(
        ad="test_labels.zip",
        uzak_ad="Onera Satellite Change Detection dataset - Test Labels.zip",
        boyut=83_614,
        sha256="2e195eaa1b788b99fa93ea8073e3780bc0b763000b0c49dbf70548acf1e5d67d",
        hedef="etiketler/test",
    ),
)

# Ayrım, verinin kendi train.txt ve test.txt dosyalarından alınmıştır.
EGITIM_SEHIRLERI: tuple[str, ...] = (
    "abudhabi",
    "aguasclaras",
    "beihai",
    "beirut",
    "bercy",
    "bordeaux",
    "cupertino",
    "hongkong",
    "mumbai",
    "nantes",
    "paris",
    "pisa",
    "rennes",
    "saclay_e",
)
TEST_SEHIRLERI: tuple[str, ...] = (
    "brasilia",
    "chongqing",
    "dubai",
    "lasvegas",
    "milano",
    "montpellier",
    "norcia",
    "rio",
    "saclay_w",
    "valencia",
)
SEHIRLER: tuple[str, ...] = EGITIM_SEHIRLERI + TEST_SEHIRLERI


def bolum(sehir: str) -> str:
    """Şehrin resmî bölümünü döndür: "egitim" veya "test"."""
    if sehir in EGITIM_SEHIRLERI:
        return "egitim"
    if sehir in TEST_SEHIRLERI:
        return "test"
    raise ValueError(f"OSCD içinde olmayan şehir: {sehir!r}")


@dataclass(frozen=True)
class OscdDizini:
    """Açılmış OSCD verisinde dosya yollarını bulur."""

    kok: Path

    def sehir_dizini(self, sehir: str) -> Path:
        """Şehrin görüntü dizini."""
        bolum(sehir)
        return self.kok / "goruntuler" / sehir

    def etiket_yolu(self, sehir: str) -> Path:
        """1/2 kodlu etiket dosyası."""
        return self.kok / "etiketler" / bolum(sehir) / sehir / "cm" / f"{sehir}-cm.tif"

    def etiket_png_yolu(self, sehir: str) -> Path:
        """Aynı etiketin 0/255 kodlu görsel hali."""
        return self.etiket_yolu(sehir).with_name("cm.png")

    def bant_yolu(self, sehir: str, tarih_no: int, ad: str, *, hizali: bool = True) -> Path:
        """Tek bandın dosyası.

        `hizali=True` 10 m ızgaraya taşınmış, iki tarihi çakıştırılmış dosyayı verir;
        `hizali=False` bandın özgün çözünürlüğündeki dosyayı verir.
        """
        if tarih_no not in (1, 2):
            raise ValueError(f"Tarih numarası 1 veya 2 olmalı: {tarih_no!r}")
        ad = bant(ad).ad
        if hizali:
            return self.sehir_dizini(sehir) / f"imgs_{tarih_no}_rect" / f"{ad}.tif"
        dizin = self.sehir_dizini(sehir) / f"imgs_{tarih_no}"
        bulunan = sorted(dizin.glob(f"*_{ad}.tif"))
        if len(bulunan) != 1:
            raise FileNotFoundError(f"{dizin} içinde 1 adet {ad} beklendi, {len(bulunan)} bulundu")
        return bulunan[0]

    def tarihler(self, sehir: str) -> tuple[date, date]:
        """İki görüntünün çekim tarihleri."""
        metin = (self.sehir_dizini(sehir) / "dates.txt").read_text(encoding="utf-8")
        alanlar = dict(satir.split(":", 1) for satir in metin.splitlines() if ":" in satir)
        try:
            ilk, son = (
                datetime.strptime(alanlar[a].strip(), "%Y%m%d").date() for a in ("date_1", "date_2")
            )
        except (KeyError, ValueError) as hata:
            raise ValueError(f"{sehir}: dates.txt okunamadı ({hata})") from hata
        return ilk, son
