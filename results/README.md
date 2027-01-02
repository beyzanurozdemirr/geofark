# Sonuçlar

Gerçekten çalıştırılmış denetim ve deneylerin JSON çıktıları burada durur. Eğitilmiş model skoru henüz yok; `temel_cizgi.json` öğrenmeyen yöntemlerin skorudur.

| Dosya | İçerik | Üreten komut |
|---|---|---|
| `oscd_dogrulama.json` | 24 şehrin denetim sonucu, eğitim şehirlerinde değişen piksel sayısı | `geofark dogrula --rapor results/oscd_dogrulama.json` |
| `hizalama.json` | 20 ve 60 m bantlar için üç büyütme yönteminin karşılaştırması | `python -m geofark.deneyler.hizalama --cikti results/hizalama.json` |
| `normalizasyon.json` | Beş normalizasyonun değişen pikselleri ayırma gücü (AUC), şehir bazında | `python -m geofark.deneyler.normalizasyon --cikti results/normalizasyon.json` |
| `ayrim.json` | Doğrulama şehirlerinin seçimi: koşullar, seçilen küme, sonraki adaylar | `python -m geofark.deneyler.ayrim --cikti results/ayrim.json` |
| `parcalama.json` | Üç adım için parça sayıları, kenara yaslanmazsa kaybolan pikseller | `python -m geofark.deneyler.parcalama --cikti results/parcalama.json` |
| `sinif_dengesi.json` | Değişim oranı ve değişim alanlarının boyutu (10 eğitim şehri) | `python -m geofark.deneyler.sinif_dengesi --cikti results/sinif_dengesi.json` |
| `bant_ayirma.json` | Bantların ve bant gruplarının ayırma gücü (AUC, 10 eğitim şehri) | `python -m geofark.deneyler.bant_ayirma --cikti results/bant_ayirma.json` |
| `temel_cizgi.json` | Öğrenmeyen dört yöntemin eğitim ve doğrulama skorları, seçilen eşik | `python -m geofark.deneyler.temel_cizgi --cikti results/temel_cizgi.json` |
| `veri_yukleme.json` | Parti hazırlama süresi, bellek, partilerdeki değişim oranı | `python -m geofark.deneyler.veri_yukleme --cikti results/veri_yukleme.json` |
