"""Temel çizginin nerede yanıldığını harita olarak çizer. matplotlib gerekir.

Ayarlar `results/temel_cizgi.json` dosyasından okunur. Yalnızca eğitim şehirleri çizilir;
doğrulama şehirlerine bakıp yöntem değiştirmek, onları da eğitime katmak olurdu.
`python -m geofark.deneyler.hata_haritasi --veri data/oscd`
"""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from geofark.ayrim import EGITIM
from geofark.bantlar import RGB, kanal_indisleri
from geofark.deneyler.kesif_gorselleri import (
    MUREKKEP,
    SOLUK,
    baslik_ekle,
    gosterim_icin_ger,
    ondalik_yaz,
)
from geofark.okuma import sehir_oku
from geofark.olcutler import say
from geofark.oscd import OscdDizini
from geofark.parcalar import sehri_normalle
from geofark.temel_cizgi import tahmin_et

VARSAYILAN_SEHIRLER = ("cupertino", "saclay_e")
# Ad ve renk; sıra hata_siniflari kodlarıyla aynı.
SINIFLAR = (
    ("doğru bulunan", "#257de0"),
    ("yanlış alarm", "#f47230"),
    ("kaçırılan", "#00b894"),
)


def hata_siniflari(tahmin: np.ndarray, degisim: np.ndarray, gecerli: np.ndarray) -> np.ndarray:
    """0 = doğru "değişmedi" veya geçersiz, 1 = doğru bulunan, 2 = yanlış alarm, 3 = kaçırılan."""
    kod = np.zeros(degisim.shape, dtype=np.uint8)
    kod[tahmin & degisim] = 1
    kod[tahmin & ~degisim] = 2
    kod[~tahmin & degisim] = 3
    kod[~gecerli] = 0
    return kod


def hatayi_boya(resim: np.ndarray, kod: np.ndarray) -> np.ndarray:
    """RGB görüntüyü açık griye çevir, üç sınıfı üstüne boya."""
    gri = 0.55 + 0.45 * resim.mean(axis=2, keepdims=True)
    boyali = np.repeat(gri, 3, axis=2)
    for i, (_, renk) in enumerate(SINIFLAR, start=1):
        boyali[kod == i] = [int(renk[j : j + 2], 16) / 255 for j in (1, 3, 5)]
    return boyali


def hata_haritasi(dizin: OscdDizini, sehirler: Sequence[str], ayar: dict) -> Figure:
    """Her satırda bir şehir: iki tarih ve hata haritası."""
    if disarida := set(sehirler) - set(EGITIM):
        raise ValueError(f"Yalnızca eğitim şehirleri çizilir: {sorted(disarida)}")
    fig = Figure(figsize=(9, 3.5 * len(sehirler) + 0.9), layout="constrained")
    eksenler = fig.subplots(len(sehirler), 3, squeeze=False)
    for satir, sehir in zip(eksenler, sehirler, strict=True):
        v = sehir_oku(dizin, sehir)
        rgb = list(kanal_indisleri(RGB))
        ilk, son = (gosterim_icin_ger(g[rgb]) for g in (v.goruntu_1, v.goruntu_2))
        tahmin = tahmin_et(sehri_normalle(v), ayar["esik"], ayar["yumusatma"])
        harita = hatayi_boya(son, hata_siniflari(tahmin, v.degisim, v.gecerli))
        f1 = say(tahmin, v.degisim, v.gecerli).f1
        basliklar = [f"{t:%d.%m.%Y}" for t in dizin.tarihler(sehir)]
        basliklar.append(f"hatalar (F1 {ondalik_yaz(f1, 2)})")
        for ax, resim, baslik in zip(satir, (ilk, son, harita), basliklar, strict=True):
            ax.imshow(resim, interpolation="nearest")
            ax.set_title(baslik, fontsize=9, color=SOLUK)
            ax.set_xticks([])
            ax.set_yticks([])
            ax.spines[:].set_visible(False)
        satir[0].set_ylabel(sehir, fontsize=10, color=MUREKKEP)
    fig.legend(
        handles=[Patch(color=renk, label=ad) for ad, renk in SINIFLAR],
        loc="outside upper right",
        ncols=3,
        frameon=False,
        fontsize=9,
    )
    baslik_ekle(
        fig,
        "Temel çizgi nerede yanılıyor?",
        "Eğitim şehirleri; eşik de bu kümede seçildi, skorlar doğrulama skoru değildir.\n"
        "OSCD (Daudt ve ark. 2018), CC BY-NC-SA 4.0; işlenmiş Copernicus Sentinel verisi.",
    )
    return fig


def main(argv: Sequence[str] | None = None) -> int:
    """Komut satırı girişi."""
    p = argparse.ArgumentParser(description="Temel çizginin hata haritasını çiz")
    p.add_argument("--veri", type=Path, default=Path("data/oscd"))
    p.add_argument("--sonuc", type=Path, default=Path("results/temel_cizgi.json"))
    p.add_argument("--cikti", type=Path, default=Path("docs/gorseller/temel_cizgi_hatalari.png"))
    p.add_argument("--sehirler", nargs="+", default=VARSAYILAN_SEHIRLER)
    args = p.parse_args(argv)
    ayar = json.loads(args.sonuc.read_text(encoding="utf-8"))["ayar_secimi"]["secilen"]
    fig = hata_haritasi(OscdDizini(args.veri), args.sehirler, ayar)
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.cikti, dpi=100, facecolor="white")
    print(f"Yazıldı: {args.cikti}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
