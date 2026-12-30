# Ön işleme: hizalama ve normalizasyon

Ham bantların modele girene kadar geçtiği adımlar ve her kararın dayandığı ölçüm. Bütün ölçümler yalnızca 14 eğitim şehriyle yapıldı.

```python
from pathlib import Path

from geofark.normalizasyon import normalle
from geofark.okuma import sehir_oku
from geofark.oscd import OscdDizini

v = sehir_oku(OscdDizini(Path("data/oscd")), "paris")
ilk = normalle(v.goruntu_1, gecerli=v.gecerli)  # (13, yükseklik, genişlik), float32
son = normalle(v.goruntu_2, gecerli=v.gecerli)
```

## 1. Okuma

- Kanal sırası her yerde `geofark.bantlar.BANT_ADLARI` sırasıdır.
- Eğitim, OSCD'nin iki tarihi çakıştırılmış `_rect` dosyalarını kullanır.
- Etikette 2 = değişti; başka kod görülürse okuma durur.
- Test şehirlerinin etiketi `test_izni=True` verilmeden okunamaz. Amaç, 20. günden önce yanlışlıkla kullanılmalarını önlemek.
- Sentinel-2'de 0, "veri yok" demektir. Herhangi bir bandı 0 olan piksel `gecerli` maskesinde False olur. Eğitim şehirlerinde 6.517.578 pikselin 886'sı böyledir; 572'si `nantes` görüntüsündedir.

## 2. 10 m ızgaraya hizalama

`_rect` dosyaları zaten 10 m olduğu için bu adım OSCD eğitiminde gerekmez. Özgün 10, 20 ve 60 m bantlarla gelen görüntüler (24. gündeki demo gibi) için yazıldı.

**Büyütme katsayısı tam sayıdır (2 veya 6), sol üst köşeler çakışır.** 471 satırlık bir görüntünün 60 m bandı 79 satırdır ve aslında 474 satırlık alanı kaplar. Bu bant doğrudan 471 satıra sıkıştırılırsa alt kenara doğru 3 piksele (30 m) varan kayma oluşur. Bunun yerine 6 kat büyütülür, fazla 3 satır kesilir.

**Yöntem: kübik.** İki ölçümde de en iyi sonucu verdi:

| Yöntem | Geri kazanma hatası, 20 m | Geri kazanma hatası, 60 m | `_rect` ile uyum, 20 m | `_rect` ile uyum, 60 m |
|---|---|---|---|---|
| En yakın komşu | 0,373 | 0,638 | 0,969 | 0,916 |
| Doğrusal | 0,369 | 0,629 | 0,988 | 0,957 |
| **Kübik** | **0,328** | **0,611** | **0,991** | **0,959** |

- *Geri kazanma hatası:* gerçek 10 m bant küçültülüp yeniden büyütüldü ve aslıyla karşılaştırıldı. Düşük olan iyi, 0 kusursuz.
- *Uyum:* büyütülen özgün bant ile verinin kendi hizalı dosyası arasındaki ilgileşim. Yüksek olan iyi.

60 m sütunundaki 0,61'lik hata şunu gösterir: büyütme, uydunun görmediği ayrıntıyı geri getirmez. 60 m bantlar 10 m ızgarada yer alsa da 10 m bilgi taşımaz.

Kübik yöntem keskin kenarlarda gerçek aralığın dışına taşar. Sonuç bu yüzden bandın kendi en küçük ve en büyük değeriyle sınırlanır.

## 3. Normalizasyon

**Karar: görüntü başına z-skoru, ±5'te kırpma.** Her bandın ortalaması o görüntünün kendi piksellerinden çıkarılır, standart sapmasına bölünür.

İki tarih arasında güneş açısı, mevsim ve atmosfer bütün görüntüyü birlikte değiştirir. Örneğin `bercy` şehrinde ikinci tarihin ortalama B08 değeri birincinin 1,65 katıdır, oysa piksellerin yalnızca %0,74'ü değişim etiketlidir. Bu ortak fark silinmezse model onu değişim sanabilir.

Beş yöntem, iki görüntü arasındaki farkın değişen pikselleri ne kadar ayırdığıyla (AUC) karşılaştırıldı. AUC, rastgele bir değişen pikselin rastgele bir değişmeyenden daha yüksek fark alma olasılığıdır: 0,5 yazı tura, 1,0 kusursuz.

| Yöntem | Ortalama AUC | En düşük şehir | Ham yansıtmadan iyi olduğu şehir | Değişen piksellerde kırpılan değer |
|---|---|---|---|---|
| Ham yansıtma (değer / 10.000) | 0,764 | 0,512 | | |
| Genel z-skoru (bütün şehirlerin ortak istatistiği) | 0,773 | 0,455 | 9 / 14 | %0,2 |
| %2-%98 aralığına germe | 0,812 | 0,644 | 12 / 14 | %11,8 |
| Medyan ve çeyrekler açıklığı | 0,844 | 0,722 | 12 / 14 | %4,0 |
| **Görüntü başına z-skoru** | **0,842** | **0,706** | **12 / 14** | **%1,4** |

En yüksek ortalama medyan yönteminde. Aradaki 0,002'lik fark 14 şehirle anlamlı sayılamayacak kadar küçük. Seçimi son sütun belirledi: medyan yöntemi değişen piksellerdeki değerlerin yaklaşık üç katını kırpıyor. Parlak pikseller yeni bina veya çıplak toprak olabilir, yani kırpılan değer aradığımız bilgiyi taşıyabilir.

Yöntem her şehirde üstün değil: `cupertino` ve `mumbai` şehirlerinde ham yansıtma çok az farkla daha iyi (0,954 ve 0,950; 0,849 ve 0,843).

**Bu tablo model skoru değildir.** Hiçbir şey eğitilmedi, eşik seçilmedi. Karşılaştırmada, 4. günde doğrulamaya ayrılacak şehirler de kullanıldı; öğrenilen bir parametre olmadığı için etkisi küçüktür ama sıfır değildir.

### Kullanırken dikkat

- **Parçalar bütün görüntünün istatistiğiyle normallenmeli.** 96x96'lık parça kendi ortalamasıyla normallenirse aynı piksel, düştüğü parçaya göre farklı değer alır. `istatistik_hesapla` bütün görüntüye bir kez uygulanır, sonucu parçalara verilir.
- **Mutlak yansıtma kaybolur.** NDWI gibi indeksler normallenmiş değerle hesaplanmaz.
- **Sahnenin çoğu değişmişse veya bulutluysa** ortalama da kayar, değişim olduğundan küçük görünebilir.
- 25 Ocak 2022'den sonraki Sentinel-2 ürünlerinde değerlere 1000 eklenir. Z-skoru bu sabit kaymayı siler; NDWI'de ayrıca çıkarılması gerekir.

## Ölçümleri yineleme

```bash
python -m geofark.deneyler.hizalama --veri data/oscd --cikti results/hizalama.json
python -m geofark.deneyler.normalizasyon --veri data/oscd --cikti results/normalizasyon.json
```

Ham sonuçlar: [hizalama.json](../results/hizalama.json), [normalizasyon.json](../results/normalizasyon.json).
