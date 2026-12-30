# Sonuçlar

Gerçekten çalıştırılmış denetim ve deneylerin JSON çıktıları burada durur. Henüz model skoru yok.

| Dosya | İçerik | Üreten komut |
|---|---|---|
| `oscd_dogrulama.json` | 24 şehrin denetim sonucu, eğitim şehirlerinde değişen piksel sayısı | `geofark dogrula --rapor results/oscd_dogrulama.json` |
| `hizalama.json` | 20 ve 60 m bantlar için üç büyütme yönteminin karşılaştırması | `python -m geofark.deneyler.hizalama --cikti results/hizalama.json` |
| `normalizasyon.json` | Beş normalizasyonun değişen pikselleri ayırma gücü (AUC), şehir bazında | `python -m geofark.deneyler.normalizasyon --cikti results/normalizasyon.json` |
