# İlerleme günlüğü

**Tamamlanan son gün:** 3 / 28
**Sıradaki:** 4. gün, 96x96 parçalama ve şehir bazında eğitim/doğrulama ayrımı

## 3. gün: bant okuma, hizalama, normalizasyon (30 Aralık 2026)

Yapılanlar:

- `geofark.okuma`: şehrin iki tarihini, etiketini ve geçerli piksel maskesini okur; test etiketini açık izin olmadan vermez
- `geofark.hizalama`: 20 ve 60 m bantları kaydırmadan 10 m ızgaraya taşır
- `geofark.normalizasyon`: görüntü başına z-skoru, ±5'te kırpma; parça için bütün görüntünün istatistiği verilebilir
- `geofark.deneyler`: iki kararın dayandığı, yeniden çalıştırılabilir ölçümler
- [Ön işleme belgesi](ON_ISLEME.md); paket lisansı SPDX biçimine geçti (eski biçim setuptools'tan kaldırılacak)

Sonuçlar (14 eğitim şehri):

- Büyütmede kübik yöntem iki ölçümde de en iyi: 20 m için geri kazanma hatası 0,328 (en yakın komşu 0,373), `_rect` ile uyum 0,991
- Görüntü başına z-skoru, iki tarih farkının değişimi ayırma gücünü (AUC) ortalama 0,764'ten 0,842'ye çıkardı; 12 şehirde iyileşme, `cupertino` ve `mumbai`de çok küçük düşüş var
- Okuyucu 24 şehrin tümünde çalıştı. Yerelde Python 3.13 ile 120 test geçti, ruff temiz. Henüz model veya skor yok.

Sonraki günlere notlar:

- 4. gün: istatistik parçadan değil bütün görüntüden hesaplanmalı (`istatistik_hesapla`, sonra `normalle(parca, istatistik)`). Parçalarda `gecerli` maskesi de taşınmalı.
- 6. gün: `ayirma_gucu` (AUC) hazır; fark + Otsu temel çizgisi normallenmiş görüntüyle kurulmalı. `saclay_e` ve `pisa` en zor şehirler (AUC 0,71).
- 22. gün: NDWI ham yansıtmadan hesaplanmalı; 25 Ocak 2022 sonrası ürünlerde önce 1000 çıkarılmalı.

## 2. gün: OSCD verisi (29 Aralık 2026)

Yapılanlar:

- `geofark indir`: üç arşivi sabit sürümden indirir, kopan bağlantıyı kaldığı yerden sürdürür, sha256 özetini doğrular, güvenli biçimde açar
- `geofark dogrula`: 24 şehirde 13 bandın iki tarihini, etiketleri ve tarih dosyasını denetler; istenirse JSON rapor yazar
- `geofark.oscd`: resmî eğitim/test ayrımı, etiket kodları ve dosya yolları
- Testler için 24x36 piksellik sentetik mini OSCD
- [Veri kartı](VERI_KARTI.md)

Sonuç: gerçek veride 24 şehrin tümü sağlam çıktı ([rapor](../results/oscd_dogrulama.json)). Eğitim şehirlerinde 6.517.578 pikselin 149.190 tanesi (%2,29) değişim. Yerelde Python 3.13 ile 65 test geçti, ruff temiz. Henüz model veya skor yok.

Sonraki günlere notlar:

- TIF etiketlerinde 1 = değişmedi, 2 = değişti. Verinin README dosyası 0/1 diyor; kod `ETIKET_DEGISTI` sabitini kullanmalı.
- 3. gün: `nantes` son sütunu 60 m bantlarda sıfır; bazı değerler 10.000'i aşıyor (en yüksek 35.823). Normalizasyon uç değerlere dayanıklı olmalı.
- 4. gün: `paris` ile `bercy` arasında yaklaşık 300 m var, ikisi doğrulama ayrımında aynı tarafta kalmalı.
- 20. gün: `saclay_w` (test), `saclay_e` (eğitim) ile ortak kenarlı. Test skoru `saclay_w` dahil ve hariç yazılmalı.

## 1. gün: depo iskeleti (28 Aralık 2026)

Yapılanlar:

- `src/` düzeninde kurulabilir `geofark` paketi, `pyproject.toml`, `.gitignore`
- 13 Sentinel-2 bandının sırası, çözünürlüğü ve dalga boyu (`geofark.bantlar`)
- `geofark` komutu ve ilk alt komutu `geofark bantlar`
- GitHub Actions: Python 3.11 ve 3.13 üzerinde ruff ve pytest
- Plan, deney kuralları, README, kod için MIT lisansı

Sonuç: yerelde Python 3.13 ile 19 test geçti, ruff temiz. Henüz model veya skor yok.

Not: Sentinel-2 bantları 10, 20 ve 60 m çözünürlükte gelir. Hepsini aynı modele verebilmek için 3. günde ortak 10 m ızgaraya taşınacaklar; `Bant.olcek` gereken büyütme katsayısını verir.
