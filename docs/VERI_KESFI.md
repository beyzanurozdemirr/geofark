# Parçalama ve veri keşfi

Görüntülerin modele nasıl bölündüğü ve eğitim verisinin neye benzediği. Buradaki AUC değerleri **model skoru değildir**: hiçbir şey eğitilmedi, eşik seçilmedi.

## 1. Eğitim ve doğrulama ayrımı

| Küme | Şehirler | Piksel payı | Değişen piksel |
|---|---|---|---|
| Eğitim (10) | `abudhabi`, `beihai`, `beirut`, `bercy`, `bordeaux`, `cupertino`, `mumbai`, `paris`, `pisa`, `saclay_e` | %82,9 | %2,29 |
| Doğrulama (4) | `aguasclaras`, `hongkong`, `nantes`, `rennes` | %17,1 | %2,31 |

Ayrım şehir bazındadır. Aynı şehrin parçaları iki kümeye dağılsaydı model şehri tanır, doğrulama skoru olduğundan iyi görünürdü.

Dört şehirlik kümelerden piksel payı %17 ile %23 arasında olan ve birbirine çok yakın `paris` ile `bercy`yi ayırmayan 87 aday sayıldı. Değişim oranı, ortalama zorluğu ve zorluk yayılımı eğitimde kalanlara en yakın olan seçildi.

Sınırları:

- Dört şehir azdır. Modeller arasındaki küçük skor farkları şehir seçiminden kaynaklanabilir; skorlar şehir bazında da yazılmalı.
- Doğrulama şehirleri ortalama olarak biraz daha kolay (fark AUC'si 0,856; eğitimde 0,836).
- Eşitleme, etiketten hesaplanan değerlerle yapıldı. Doğrulama skoru bu yüzden test skorunun yerini tutmaz.

## 2. Parçalama

Parça 96 x 96 pikseldir, yani 960 x 960 m. Son satır ve sütundaki parçalar görüntü kenarına yaslanır. Yaslanmasa eğitimdeki değişen piksellerin %9,3'ü, doğrulamadakilerin %10,9'u hiç görülmezdi.

| Eğitimde adım | Parça | Değişim içeren parça | Bir pikselin ortalama görülme sayısı |
|---|---|---|---|
| 96 | 683 | %65,5 | 1,17 |
| **48** | **2.211** | **%64,7** | **3,77** |
| 24 | 7.968 | %65,4 | 13,60 |

**Karar: eğitimde 48, doğrulamada 96.** Adım küçüldükçe parça sayısı artar ama yeni bilgi gelmez, aynı pikseller başka konumlarda görülür. 48 adımda bir tur 16'lık partilerle 139 adımdır; daha önce ölçülen 0,42 sn/adım hızıyla yaklaşık 1 dakika sürer. 24 adımda yaklaşık 3,5 dakika olurdu.

Doğrulamada kenara yaslanan parçalar komşularıyla örtüşür. `tekil_maskeler` her pikselin skora bir kez girmesini sağlar.

```python
from pathlib import Path

from geofark.oscd import OscdDizini
from geofark.parcalama import pencereler
from geofark.parcalar import sehir_hazirla

sehir = sehir_hazirla(OscdDizini(Path("data/oscd")), "beirut")
parcalar = [sehir.parca(p) for p in pencereler(sehir.degisim.shape, adim=48)]
```

## 3. Sınıf dengesi

Bu bölümden sonrası yalnızca 10 eğitim şehrine dayanır.

![Şehirlerde değişen piksel yüzdesi](gorseller/sinif_dengesi.png)

- Değişen 1 piksele 42,8 değişmeyen piksel düşer. Kayıp fonksiyonu bunu hesaba katmazsa model "hiçbir şey değişmedi" demeye yönelir.
- 761 ayrı değişim alanı var; ortancası 55 piksel (0,55 hektar). 10 pikselden küçük alanlar sayıca %4,1, piksel olarak yalnızca %0,2.
- En büyük %10'luk dilimdeki alanlar değişen piksellerin %62'sini taşır. Piksel bazlı F1'i büyük inşaat alanları belirler; küçük alanların kaçırılması skorda az görünür.
- Değişen piksellerin %34'ü alan sınırındadır. Etiket çizgisindeki 1 piksellik (10 m) belirsizlik bile skoru belirgin etkileyebilir.

## 4. Bantlar

![Bantların ayırma gücü](gorseller/bant_ayirma.png)

Her bantta iki tarihin normallenmiş farkının değişimi ne kadar ayırdığı ölçüldü.

- En güçlü tek bant B05 (0,801). Görünür bantlar çok yakın: B04 0,795, B03 0,794, B02 0,788.
- B10 neredeyse bilgi taşımıyor (0,528). Bu bant sirüs bulutlarını görmek içindir, yer yüzeyini pek görmez.
- Yakın kızılötesinde şehirler arası fark büyük: B08 için 0,532 ile 0,864 arası. Bitki örtüsünün mevsimle değişmesi olası bir neden; burada ayrıca sınanmadı.
- Değişim tek yönlü değil: görünür bantlarda değişen alanlar 10 şehrin 6'sında parlaklaşmış, 4'ünde koyulaşmış. "Parlaklaşan yer binadır" gibi bir kural yetmez.

| Bant grubu | Ortalama AUC |
|---|---|
| RGB | 0,814 |
| 10 m bantlar (4) | 0,814 |
| 10 ve 20 m bantlar (10) | 0,839 |
| 13 bant | 0,836 |

20 m bantlar katkı veriyor, 60 m bantlar ortalamayı artırmıyor. Son iki satır arasındaki fark 10 şehirle sonuç çıkarmak için çok küçük. `pisa` ve `saclay_e` şehirlerinde RGB, 13 banttan iyi. Bu ölçüm bantları eşit ağırlıkla toplar; bir model ağırlıkları öğrenebilir. Asıl karar 15. gündeki eğitimli karşılaştırmaya kalıyor.

## 5. Örnekler

![Önce, sonra ve etiket](gorseller/ornek_parcalar.png)

- `beirut`: denize dolgu yapılmış.
- `cupertino`: ilk tarihte şantiye var, ikincide bina bitmiş. Alanın tamamı değişim sayılmış, içindeki yeşil alan da.
- `pisa`: yeni çatıların yanında açılan toprak alan da etiketli.

Etiketler bina değil **alan** sınırı çiziyor. Modelden bina kenarı hassasiyeti beklenmemeli.

## Ölçümleri yineleme

```bash
python -m geofark.deneyler.ayrim --cikti results/ayrim.json
python -m geofark.deneyler.parcalama --cikti results/parcalama.json
python -m geofark.deneyler.sinif_dengesi --cikti results/sinif_dengesi.json
python -m geofark.deneyler.bant_ayirma --cikti results/bant_ayirma.json
python -m geofark.deneyler.kesif_gorselleri
```
