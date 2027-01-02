# Ölçütler ve temel çizgi

Modeller eğitilmeden önce, öğrenmeyen basit bir yöntemin ne kadar başarılı olduğu ölçüldü. Eğitilen bir model bu çıtayı aşamıyorsa karmaşıklığına değmez.

## Ölçütler

| Ölçüt | Sorduğu soru |
|---|---|
| Kesinlik | "Değişti" denen piksellerin ne kadarı gerçekten değişmiş? |
| Duyarlılık | Gerçekten değişen piksellerin ne kadarı bulunmuş? |
| F1 | İkisinin harmonik ortalaması; biri düşükse F1 de düşük kalır |
| IoU | Tahmin ile etiketin kesişimi bölü birleşimi |

Hepsi yalnızca **değişim sınıfı** için hesaplanır. Genel doğruluk kullanılmaz: her piksele "değişmedi" demek %97'den fazla doğruluk alır ama hiçbir şey bulmaz.

Ana skor, kümedeki bütün piksellerin sayımından hesaplanır. Büyük şehirler burada daha ağırdır; bu yüzden şehir F1'lerinin ortalaması da yazılır. Boş pikseller sayılmaz.

## Yöntem

1. İki tarih ayrı ayrı normallenir ([ön işleme](ON_ISLEME.md)).
2. Her pikselde 13 bandın farkının karekök ortalaması alınır.
3. Fark bir eşiği aşıyorsa "değişti" denir.

Eşik için iki yol denendi. **Otsu**, eşiği görüntünün kendisinden etiketsiz bulur. **Sabit eşik**, 10 eğitim şehrinde F1'i en yüksek yapan değerdir ve doğrulama şehirlerine değiştirilmeden uygulanır. Yumuşatma, tek tük parlak pikselleri bastıran Gauss süzgecidir; miktarı da eğitimde seçildi (1 piksel).

## Doğrulama sonuçları

4 şehir: `aguasclaras`, `hongkong`, `nantes`, `rennes`.

| Yöntem | F1 | IoU | Kesinlik | Duyarlılık | Şehir F1 ortalaması |
|---|---|---|---|---|---|
| Her piksele "değişti" de | 0,045 | 0,023 | 0,023 | 1,000 | 0,044 |
| Otsu | 0,172 | 0,094 | 0,099 | 0,657 | 0,186 |
| Sabit eşik | 0,258 | 0,148 | 0,379 | 0,195 | 0,280 |
| **Yumuşatma + sabit eşik** | **0,282** | **0,164** | **0,431** | **0,210** | **0,301** |

**Aşılması gereken çıta: doğrulamada F1 0,282.** Seçim eğitimdeki F1'e göre yapıldı (0,242). Doğrulama F1'inin eğitimden yüksek çıkması yöntemin iyi genellediğini göstermez; doğrulama şehirleri biraz daha kolay.

Şehir bazında F1 (yumuşatma + sabit eşik): `nantes` 0,431, `rennes` 0,328, `hongkong` 0,260, `aguasclaras` 0,184.

## Neden Otsu yetmiyor?

Otsu değişen piksellerin %66'sını buluyor ama "değişti" dediği her 10 pikselden yaklaşık 9'u yanlış. Yöntem iki sınıfın belirgin iki tepe oluşturduğunu varsayar. Burada değişim piksellerin yalnızca %2'si; eşik, değişmeyen çoğunluğun kendi içindeki farkları da bölüyor.

## Hatalar nerede?

![Temel çizginin hataları](gorseller/temel_cizgi_hatalari.png)

- `cupertino` (F1 0,49): sahne yoğun yapılaşmış, mevsim farkı az. Büyük şantiye kısmen bulunuyor.
- `saclay_e` (F1 0,06): yanlış alarmların çoğu tarlalarda. Mart ile ağustos arasında ekin değişmiş; fark gerçek ama kentsel değil, bu yüzden etiketli değil.

Yöntem "fark var mı?" sorusunu yanıtlıyor, "bu fark yapılaşma mı?" sorusunu yanıtlayamıyor. Bunun için pikselin çevresine ve bantların birlikte nasıl değiştiğine bakmak gerekir. Siyam U-Net'ten beklenen budur.

## Yineleme

```bash
python -m geofark.deneyler.temel_cizgi --cikti results/temel_cizgi.json
python -m geofark.deneyler.hata_haritasi
```

Ham sonuçlar: [temel_cizgi.json](../results/temel_cizgi.json).
