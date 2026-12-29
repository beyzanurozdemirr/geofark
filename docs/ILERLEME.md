# İlerleme günlüğü

**Tamamlanan son gün:** 2 / 28
**Sıradaki:** 3. gün, bant okuma, 10 m ızgaraya hizalama ve normalizasyon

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
