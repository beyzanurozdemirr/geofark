"""Veri keşfi görsellerini üretir. matplotlib gerekir: `pip install -e ".[gorsel]"`.

Grafikler `results/` altındaki kayıtlı ölçümlerden, örnek parçalar verinin kendisinden çizilir:
`python -m geofark.deneyler.kesif_gorselleri --veri data/oscd`
"""

import argparse
import json
from collections.abc import Iterable, Sequence
from pathlib import Path

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from geofark.ayrim import EGITIM
from geofark.bantlar import BANTLAR, RGB
from geofark.okuma import SehirVerisi, sehir_oku
from geofark.oscd import OscdDizini
from geofark.parcalama import PARCA_BOYUTU, Pencere, pencereler

ORNEK_SEHIRLER = ("beirut", "cupertino", "pisa")
MAVI, MUREKKEP, SOLUK, IZGARA = "#257de0", "#191919", "#666666", "#e7e7e7"
ETIKET_RENGI = "#ffd400"


def _sade_eksen(ax: Axes) -> None:
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, labelsize=9, labelcolor=SOLUK)
    ax.grid(axis="x", color=IZGARA, linewidth=0.8)
    ax.set_axisbelow(True)


def baslik_ekle(fig: Figure, baslik: str, aciklama: str) -> None:
    fig.suptitle(baslik, x=0.02, ha="left", fontsize=12, fontweight="bold", color=MUREKKEP)
    fig.supxlabel(aciklama, x=0.02, ha="left", fontsize=8.5, color=SOLUK)


def ondalik_yaz(sayi: float, basamak: int) -> str:
    return f"{sayi:.{basamak}f}".replace(".", ",")


def sinif_dengesi_grafigi(sonuc: dict) -> Figure:
    """Şehirlerin değişen piksel yüzdesi, büyükten küçüğe."""
    sirali = sorted(sonuc["sehirler"].items(), key=lambda s: s[1]["degisim_orani"])
    yuzde = [100 * s["degisim_orani"] for _, s in sirali]
    fig = Figure(figsize=(7.5, 4.2), layout="constrained")
    ax = fig.subplots()
    ax.barh([ad for ad, _ in sirali], yuzde, height=0.55, color=MAVI)
    for i, deger in enumerate(yuzde):
        ax.text(deger + 0.05, i, ondalik_yaz(deger, 2), va="center", fontsize=9, color=MUREKKEP)
    _sade_eksen(ax)
    ax.grid(visible=False)
    ax.set_xticks([])
    baslik_ekle(
        fig,
        "Değişen piksel her şehirde azınlıkta (%)",
        "10 eğitim şehri. Kaynak: results/sinif_dengesi.json",
    )
    return fig


def bant_grafigi(sonuc: dict) -> Figure:
    """Bantların ortalama AUC değeri; çizgi en düşük ve en yüksek şehri birleştirir."""
    bantlar = list(reversed(BANTLAR))
    degerler = [sonuc["bantlar"][b.ad] for b in bantlar]
    ortalama = [d["auc_ortalama"] for d in degerler]
    y = range(len(bantlar))
    fig = Figure(figsize=(7.5, 5.2), layout="constrained")
    ax = fig.subplots()
    ax.hlines(
        y,
        [d["auc_en_dusuk"] for d in degerler],
        [d["auc_en_yuksek"] for d in degerler],
        color=MAVI,
        alpha=0.3,
        linewidth=4,
    )
    ax.scatter(ortalama, y, s=70, color=MAVI, edgecolor="white", linewidth=1.5, zorder=3)
    ax.set_yticks(y, [f"{b.ad}  {b.aciklama}, {b.cozunurluk_m} m" for b in bantlar])
    _sade_eksen(ax)
    ax.axvline(0.5, color=SOLUK, linewidth=1.5, linestyle=(0, (4, 3)))
    ax.text(0.505, len(bantlar) - 0.4, "0,5: yazı tura", fontsize=8.5, color=SOLUK)
    ax.set_xlim(0.44, 1.0)
    ax.set_ylim(-0.6, len(bantlar))
    isaretler = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
    ax.set_xticks(isaretler, [ondalik_yaz(i, 1) for i in isaretler])
    baslik_ekle(
        fig,
        "Tek bandın değişimi ayırma gücü (AUC)",
        "Nokta 10 eğitim şehrinin ortalaması, çizgi en düşük ve en yüksek şehir. "
        "Model skoru değildir.",
    )
    return fig


def en_degisen_pencere(degisim: np.ndarray, boyut: int = PARCA_BOYUTU) -> Pencere:
    """Örtüşmesiz parçalar arasında en çok değişen piksel içeren."""
    return max(pencereler(degisim.shape, boyut), key=lambda p: int(degisim[p.dilim].sum()))


def gosterim_icin_ger(goruntu: np.ndarray) -> np.ndarray:
    """RGB görüntüyü %2-%98 aralığında 0-1'e ger, kanalı sona al. Yalnızca göze göstermek için."""
    alt, ust = np.percentile(goruntu, [2, 98], axis=(1, 2))[:, :, None, None]
    return np.clip((goruntu - alt) / np.maximum(ust - alt, 1e-6), 0, 1).transpose(1, 2, 0)


def ornek_parcalar(
    sehirler: Sequence[tuple[SehirVerisi, tuple[str, str]]], boyut: int = PARCA_BOYUTU
) -> Figure:
    """Her satırda bir şehir: önce, sonra ve etiketin sınırı çizilmiş ikinci tarih."""
    fig = Figure(figsize=(8, 2.75 * len(sehirler) + 0.7), layout="constrained")
    eksenler = fig.subplots(len(sehirler), 3, squeeze=False)
    for satir, (v, tarihler) in zip(eksenler, sehirler, strict=True):
        p = en_degisen_pencere(v.degisim, boyut)
        ilk, son = (gosterim_icin_ger(g)[p.dilim] for g in (v.goruntu_1, v.goruntu_2))
        basliklar = (*tarihler, "etiketlenen değişim")
        for ax, resim, baslik in zip(satir, (ilk, son, son), basliklar, strict=True):
            ax.imshow(resim, interpolation="nearest")
            ax.set_title(baslik, fontsize=9, color=SOLUK)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines[:].set_visible(False)
        satir[2].contour(v.degisim[p.dilim], levels=[0.5], colors=ETIKET_RENGI, linewidths=1.6)
        satir[0].set_ylabel(v.sehir, fontsize=10, color=MUREKKEP)
    baslik_ekle(
        fig,
        "Modelin göreceği parçalardan örnekler",
        f"Her kare {boyut} x {boyut} piksel. Şehirlerin en çok değişim içeren parçaları.\n"
        "OSCD (Daudt ve ark. 2018), CC BY-NC-SA 4.0; işlenmiş Copernicus Sentinel verisi.",
    )
    return fig


def gorselleri_yaz(
    dizin: OscdDizini,
    sonuclar: Path,
    cikti: Path,
    sehirler: Iterable[str] = ORNEK_SEHIRLER,
    boyut: int = PARCA_BOYUTU,
) -> list[Path]:
    """Üç görseli PNG olarak yaz."""
    sehirler = tuple(sehirler)
    if disarida := set(sehirler) - set(EGITIM):
        raise ValueError(f"Keşifte yalnızca eğitim şehirleri kullanılır: {sorted(disarida)}")
    ornekler = [
        (sehir_oku(dizin, s, RGB), tuple(f"{t:%d.%m.%Y}" for t in dizin.tarihler(s)))
        for s in sehirler
    ]
    gorseller = {
        "sinif_dengesi.png": sinif_dengesi_grafigi(
            json.loads((sonuclar / "sinif_dengesi.json").read_text(encoding="utf-8"))
        ),
        "bant_ayirma.png": bant_grafigi(
            json.loads((sonuclar / "bant_ayirma.json").read_text(encoding="utf-8"))
        ),
        "ornek_parcalar.png": ornek_parcalar(ornekler, boyut),
    }
    cikti.mkdir(parents=True, exist_ok=True)
    for ad, fig in gorseller.items():
        fig.savefig(cikti / ad, dpi=130, facecolor="white")
    return [cikti / ad for ad in gorseller]


def main(argv: Sequence[str] | None = None) -> int:
    """Komut satırı girişi."""
    p = argparse.ArgumentParser(description="Veri keşfi görsellerini üret")
    p.add_argument("--veri", type=Path, default=Path("data/oscd"))
    p.add_argument("--sonuclar", type=Path, default=Path("results"))
    p.add_argument("--cikti", type=Path, default=Path("docs/gorseller"))
    args = p.parse_args(argv)
    for yol in gorselleri_yaz(OscdDizini(args.veri), args.sonuclar, args.cikti):
        print(f"Yazıldı: {yol}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
