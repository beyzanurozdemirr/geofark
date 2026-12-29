import hashlib
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from geofark.indirme import IndirmeHatasi, dosya_indir

ICERIK = bytes(range(256)) * 40
OZET = hashlib.sha256(ICERIK).hexdigest()


@pytest.fixture
def sunucu(monkeypatch):
    """Range destekleyen yerel sunucu; `kes` bayttan sonra bağlantıyı koparabilir."""
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")

    class Isleyici(BaseHTTPRequestHandler):
        def do_GET(self):
            s = self.server
            aralik = self.headers.get("Range")
            s.istekler.append(aralik)
            if s.durum != 200:
                self.send_error(s.durum)
                return
            bas = int(aralik.removeprefix("bytes=").rstrip("-")) if aralik and s.range_var else 0
            govde = s.icerik[bas:]
            self.send_response(206 if bas else 200)
            self.send_header("Content-Length", str(len(govde)))
            self.end_headers()
            self.wfile.write(govde[: s.kes] if s.kes else govde)

        def log_message(self, *_):
            pass

    s = ThreadingHTTPServer(("127.0.0.1", 0), Isleyici)
    s.icerik, s.istekler, s.durum, s.kes, s.range_var = ICERIK, [], 200, None, True
    s.url = f"http://127.0.0.1:{s.server_port}/veri.zip"
    is_parcacigi = threading.Thread(target=s.serve_forever, args=(0.01,), daemon=True)
    is_parcacigi.start()
    yield s
    s.shutdown()
    s.server_close()


def _indir(sunucu, hedef, **ek):
    ayar = {"boyut": len(ICERIK), "sha256": OZET, "bekleme": 0, "bildir": lambda _: None}
    return dosya_indir(sunucu.url, hedef, **(ayar | ek))


def test_indirir_ve_part_dosyasi_birakmaz(sunucu, tmp_path):
    hedef = _indir(sunucu, tmp_path / "alt" / "veri.zip")
    assert hedef.read_bytes() == ICERIK
    assert [p.name for p in hedef.parent.iterdir()] == ["veri.zip"]


def test_dogrulanmis_dosya_yeniden_indirilmez(sunucu, tmp_path):
    hedef = tmp_path / "veri.zip"
    hedef.write_bytes(ICERIK)
    _indir(sunucu, hedef)
    assert sunucu.istekler == []


def test_ayni_boyda_bozuk_dosya_yeniden_indirilir(sunucu, tmp_path):
    hedef = tmp_path / "veri.zip"
    hedef.write_bytes(b"\0" * len(ICERIK))
    assert _indir(sunucu, hedef).read_bytes() == ICERIK


def test_yarim_dosya_kaldigi_yerden_surer(sunucu, tmp_path):
    (tmp_path / "veri.zip.part").write_bytes(ICERIK[:1000])
    assert _indir(sunucu, tmp_path / "veri.zip").read_bytes() == ICERIK
    assert sunucu.istekler == ["bytes=1000-"]


def test_range_desteklenmezse_bastan_alir(sunucu, tmp_path):
    sunucu.range_var = False
    (tmp_path / "veri.zip.part").write_bytes(ICERIK[:1000])
    assert _indir(sunucu, tmp_path / "veri.zip").read_bytes() == ICERIK


def test_kopan_baglanti_surdurulur(sunucu, tmp_path):
    sunucu.kes = 4000
    assert _indir(sunucu, tmp_path / "veri.zip").read_bytes() == ICERIK
    assert sunucu.istekler == [None, "bytes=4000-", "bytes=8000-"]


def test_eksik_kalan_indirme_asil_adi_almaz(sunucu, tmp_path):
    sunucu.kes = 100
    with pytest.raises(IndirmeHatasi, match="200 bayt indi"):
        _indir(sunucu, tmp_path / "veri.zip", deneme=2)
    assert not (tmp_path / "veri.zip").exists()
    assert (tmp_path / "veri.zip.part").stat().st_size == 200


def test_ozet_tutmazsa_dosya_silinir(sunucu, tmp_path):
    with pytest.raises(IndirmeHatasi, match="sha256"):
        _indir(sunucu, tmp_path / "veri.zip", sha256="0" * 64)
    assert list(tmp_path.iterdir()) == []


def test_404_yeniden_denenmez(sunucu, tmp_path):
    sunucu.durum = 404
    with pytest.raises(IndirmeHatasi, match="404"):
        _indir(sunucu, tmp_path / "veri.zip")
    assert len(sunucu.istekler) == 1


def test_sunucu_hatasi_yeniden_denenir(sunucu, tmp_path):
    sunucu.durum = 503
    with pytest.raises(IndirmeHatasi):
        _indir(sunucu, tmp_path / "veri.zip", deneme=3)
    assert len(sunucu.istekler) == 3
