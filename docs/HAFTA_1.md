# 1. hafta özeti: veri

Ham uydu görüntüsünden, modele verilmeye hazır partilere kadar olan yol tamamlandı. Henüz eğitilmiş model yok.

## Görüntünün izlediği yol

| Adım | Ne yapılır | Modül |
|---|---|---|
| 1 | OSCD indirilir, özeti doğrulanır, 24 şehir denetlenir | `indirme`, `dogrulama` |
| 2 | 13 bant 10 m ızgarada okunur, boş pikseller işaretlenir | `okuma`, `hizalama` |
| 3 | Her tarih kendi ortalaması ve sapmasıyla normallenir | `normalizasyon` |
| 4 | Şehirler 10 eğitim ve 4 doğrulama olarak ayrılır | `ayrim` |
| 5 | 96 x 96 parçalar kesilir | `parcalama`, `parcalar` |
| 6 | Eğitim parçaları döndürülür, aynalanır, tarihleri değiştirilir | `artirma` |
| 7 | Parçalar PyTorch partisi olur | `veri_kumesi` |

10 test şehrinin etiketi koddaki kilitle korunuyor; 20. günde bir kez kullanılacak.

## Kararlar ve dayanakları

| Karar | Dayanağı |
|---|---|
| Kübik büyütme | Denenen üç yöntemin her ölçümde en iyisi |
| Görüntü başına z-skoru | Farkın ayırma gücü (AUC) 0,764'ten 0,842'ye çıktı |
| Dört doğrulama şehri | 87 aday arasında eğitime en çok benzeyen küme |
| Eğitimde 48 piksel adım | 2.211 parça; bir tur yaklaşık 1 dakika sürecek |
| Özel örnekleyici yok | 16'lık 138 rastgele partinin hepsinde değişim var (en düşük %0,70) |
| Veri yüklemede ek işçi yok | 2 çekirdekte işçisiz 19 ms, iki işçiyle 25 ms |

Hazırlama süresi, daha önce ölçülen 420 ms'lik eğitim adımının yanında küçük. Eğitimi yavaşlatan veri yükleme olmayacak.

## Aşılacak çıta

Öğrenmeyen temel çizgi, doğrulama şehirlerinde **F1 0,282, IoU 0,164** aldı ([ayrıntı](TEMEL_CIZGI.md)). Hatalarının önemli bölümü mevsimle değişen tarlalar.

## Bilinen sınırlar

- Doğrulama yalnızca dört şehir. Birkaç puanlık F1 farkı şehir seçiminden gelebilir.
- Veri artırmanın skora katkısı henüz ölçülmedi; döndürme ve aynalama yaygın bir başlangıç tercihi olarak seçildi.
- Etiketler bina değil alan sınırı çiziyor, kenarları da kesin değil.

## 2. hafta

Erken birleştirmeli U-Net, eğitim döngüsü ve ilk eğitim; ardından iki siyam mimari ve karşılaştırmaları. Hepsi aynı ayrım, bütçe ve tohumla eğitilecek.
