import json
from importlib.metadata import version

import pytest

from conftest import MINI_SEHIRLER
from geofark import __version__, cli
from geofark.bantlar import BANT_ADLARI
from geofark.cli import main
from geofark.dogrulama import dogrula
from geofark.indirme import IndirmeHatasi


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


def test_indir_hatayi_kullaniciya_yazar(monkeypatch, capsys, tmp_path):
    def basarisiz(_):
        raise IndirmeHatasi("images.zip: sunucu 404 döndürdü")

    monkeypatch.setattr(cli, "oscd_indir", basarisiz)
    assert main(["indir", "--veri", str(tmp_path)]) == 1
    cikti = capsys.readouterr()
    assert "CC BY-NC-SA" in cikti.out
    assert "404" in cikti.err


def test_indir_verilen_dizini_kullanir(monkeypatch, tmp_path):
    dizinler = []
    monkeypatch.setattr(cli, "oscd_indir", dizinler.append)
    assert main(["indir", "--veri", str(tmp_path)]) == 0
    assert dizinler == [tmp_path]


def test_dogrula_rapor_yazar(monkeypatch, capsys, mini_oscd, tmp_path):
    monkeypatch.setattr(cli, "dogrula", lambda kok: dogrula(kok, MINI_SEHIRLER))
    rapor = tmp_path / "alt" / "rapor.json"
    assert main(["dogrula", "--veri", str(mini_oscd.kok), "--rapor", str(rapor)]) == 0
    assert "2 şehir denetlendi, 0 şehirde sorun var" in capsys.readouterr().out
    assert [s["sehir"] for s in json.loads(rapor.read_text())["sehirler"]] == list(MINI_SEHIRLER)


def test_dogrula_eksik_veride_basarisiz_olur(capsys, tmp_path):
    assert main(["dogrula", "--veri", str(tmp_path)]) == 1
    assert "24 şehirde sorun var" in capsys.readouterr().out
