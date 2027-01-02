# İlerleme günlüğü

**Tamamlanan son gün:** 7 / 28
**Sıradaki:** 8. gün, erken birleştirmeli U-Net

## 7. gün: PyTorch veri kümesi, veri artırma, hafta özeti (2 Ocak 2027)

Yapılanlar:

- `geofark.artirma`: 8 konum ve tarih değişimi; görüntü, etiket ve maske birlikte değişir
- `geofark.veri_kumesi`: eğitimde örtüşen ve artırılmış, doğrulamada her pikseli bir kez sayan parçalar
- `geofark.deneyler.veri_yukleme`: hız, bellek ve parti içeriği ölçümü
- GitHub testleri PyTorch'un işlemci sürümünü kuruyor
- [1. hafta özeti](HAFTA_1.md)

Sonuçlar: 16'lık parti 19 ms'de hazırlanıyor, eğitim verisi bellekte 572 MB tutuyor. 138 rastgele partinin hepsinde değişim var. Yerelde Python 3.13 ile 238 test geçti, ruff temiz. Henüz eğitilmiş model yok.

Sonraki günlere notlar:

- 8. gün: model girdisi iki tarihin kanal ekseninde birleşimi (26 kanal); çıktı parça boyutunda tek kanal.
- 9. gün: kayıp yalnızca `maske` içinde hesaplanmalı. `DataLoader` işçisiz (`num_workers=0`) kullanılmalı.
- 10. gün: aşılacak doğrulama F1'i 0,282. Artırmalı ve artırmasız eğitim karşılaştırılabilir.

## 6. gün: ölçütler ve temel çizgi (2 Ocak 2027)

Yapılanlar:

- `geofark.olcutler`: toplanabilir piksel sayımı; kesinlik, duyarlılık, F1, IoU
- `geofark.esikleme`: Otsu ve eğitimde F1'i en yüksek yapan eşik
- `geofark.temel_cizgi`: 13 bantlı farkın büyüklüğü ve tek eşik
- [Ölçütler ve temel çizgi belgesi](TEMEL_CIZGI.md), iki şehrin hata haritası

Sonuçlar (4 doğrulama şehri): yumuşatma + sabit eşik F1 0,282, IoU 0,164; yalnız Otsu F1 0,172. Ayarlar yalnızca eğitim şehirlerinde seçildi.

Not: `saclay_e` şehrinde F1 0,06; yanlış alarmların çoğu mevsimle değişen tarlalarda.

## 5. gün: veri keşfi (2 Ocak 2027)

Yapılanlar:

- `geofark.deneyler.sinif_dengesi`: değişim oranı, değişim alanlarının sayısı ve boyutu
- `geofark.deneyler.bant_ayirma`: 13 bandın ve dört bant grubunun ayırma gücü
- `geofark.deneyler.kesif_gorselleri`: iki grafik ve üç şehirden örnek parçalar
- [Parçalama ve veri keşfi belgesi](VERI_KESFI.md)

Sonuçlar (yalnızca 10 eğitim şehri):

- Değişen 1 piksele 42,8 değişmeyen düşüyor; 761 değişim alanının ortancası 55 piksel
- En güçlü tek bant B05 (AUC 0,801), en zayıfı B10 (0,528). RGB 0,814, 13 bant 0,836
- Yerelde Python 3.13 ile 185 test geçti, ruff temiz. Henüz model veya skor yok.

Sonraki günlere notlar:

- 6. gün: ölçüt `gecerli` ve `tekil_maskeler` ile hesaplanmalı; skor toplamda ve şehir bazında yazılmalı.
- 9. ve 13. gün: 42,8'lik tam ağırlık çok yanlış alarm üretebilir; daha küçük ağırlıklar da denenmeli.
- 15. gün: 60 m bantlar çıkarılmış 10 bantlı seçenek de karşılaştırılabilir.

## 4. gün: parçalama ve doğrulama ayrımı (2 Ocak 2027)

Yapılanlar:

- `geofark.ayrim`: 10 eğitim, 4 doğrulama şehri (`aguasclaras`, `hongkong`, `nantes`, `rennes`); 87 aday arasından model skoruna bakmadan seçildi
- `geofark.parcalama`: kenara yaslanan 96x96 pencereler, her pikseli bir kez saydıran maskeler
- `geofark.parcalar`: bütün görüntünün istatistiğiyle normallenmiş parçalar

Sonuç: 48 piksel adımla 2.211 eğitim, 96 adımla 144 doğrulama parçası. Kenara yaslama olmasa eğitimdeki değişen piksellerin %9,3'ü hiç görülmezdi.

Not: doğrulama şehirleri eğitimdekilerden biraz daha kolay (fark AUC'si 0,856 ve 0,836).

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
