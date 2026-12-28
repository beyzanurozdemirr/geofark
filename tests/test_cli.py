from importlib.metadata import version

import pytest

from geofark import __version__
from geofark.bantlar import BANT_ADLARI
from geofark.cli import main


def test_surum_paket_bilgisiyle_ayni():
    assert version("geofark") == __version__


def test_surum_secenegi(capsys):
    with pytest.raises(SystemExit) as cikis:
        main(["--version"])
    assert cikis.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_bantlar_komutu_tum_bantlari_listeler(capsys):
    assert main(["bantlar"]) == 0
    satirlar = capsys.readouterr().out.splitlines()
    assert [s.split()[0] for s in satirlar[1:]] == list(BANT_ADLARI)


def test_komutsuz_cagri_kullanim_hatasi_verir():
    with pytest.raises(SystemExit) as cikis:
        main([])
    assert cikis.value.code == 2
