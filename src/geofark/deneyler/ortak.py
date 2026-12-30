"""Deney betiklerinin ortak komut satırı ve sonuç yazma işlevleri."""

import argparse
import json
from collections.abc import Callable, Sequence
from pathlib import Path

from geofark.oscd import HF_DEPOSU, HF_SURUMU, OscdDizini


def deneyi_calistir(
    deney: Callable[[OscdDizini], dict], aciklama: str, argv: Sequence[str] | None = None
) -> int:
    """Deneyi `--veri` dizininde çalıştır, sonucu veri sürümüyle birlikte `--cikti`ya yaz."""
    p = argparse.ArgumentParser(description=aciklama)
    p.add_argument("--veri", type=Path, default=Path("data/oscd"), help="OSCD dizini")
    p.add_argument("--cikti", type=Path, required=True, help="yazılacak JSON dosyası")
    args = p.parse_args(argv)
    sonuc = {"veri": {"depo": HF_DEPOSU, "surum": HF_SURUMU}} | deney(OscdDizini(args.veri))
    args.cikti.parent.mkdir(parents=True, exist_ok=True)
    metin = json.dumps(sonuc, ensure_ascii=False, indent=2)
    args.cikti.write_text(metin + "\n", encoding="utf-8")
    print(f"Yazıldı: {args.cikti}")
    return 0
