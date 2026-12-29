# OSCD veri kartı

Bu projede yapılaşma modeli için kullanılan verinin kaynağı, içeriği ve bilinen sorunları.

## Kimlik

| | |
|---|---|
| Ad | Onera Satellite Change Detection (OSCD) |
| Hazırlayanlar | R. C. Daudt, B. Le Saux, A. Boulch, Y. Gousseau |
| İndirilen kopya | [hkristen/oscd](https://huggingface.co/datasets/hkristen/oscd), sürüm `4958d786c138` |
| Lisans | CC BY-NC-SA 4.0: atıf gerekir, ticari kullanım yasaktır, uyarlamalar aynı lisansla paylaşılır |
| Görüntüler | 2015-2018 tarihli, işlenmiş Copernicus Sentinel-2 L1C verisi |
| Boyut | İndirme 513 MB, açılmış hali yaklaşık 730 MB |

Veri bu depoda yer almaz. Atıf:

> R. C. Daudt, B. Le Saux, A. Boulch, Y. Gousseau. "Urban Change Detection for Multispectral Earth Observation Using Convolutional Neural Networks." IGARSS 2018, s. 2115-2118.

## İndirme ve denetim

```bash
geofark indir      # data/oscd altına indirir, sha256 özetini doğrular, açar
geofark dogrula    # 24 şehri denetler, sorun varsa hata koduyla biter
```

İndirme yarıda kesilirse aynı komut kaldığı yerden sürer. Zip dosyaları `data/oscd/arsiv/` altında kalır; yer açmak için silinebilir, ancak `geofark indir` yeniden çalıştırılırsa tekrar indirilir.

```
data/oscd/
  arsiv/                         indirilen zip dosyaları
  goruntuler/<şehir>/
    imgs_1/, imgs_2/             özgün çözünürlükte 13 bant (10, 20 ve 60 m)
    imgs_1_rect/, imgs_2_rect/   10 m ızgarada, iki tarihi çakıştırılmış 13 bant
    pair/                        iki tarihin önizleme görselleri
    dates.txt, <şehir>.geojson   tarihler ve alan sınırı
  etiketler/egitim/<şehir>/cm/   etiketler: <şehir>-cm.tif ve cm.png
  etiketler/test/<şehir>/cm/
```

Test etiketleri bilerek ayrı dizindedir: eğitim kodu yanlışlıkla okumasın diye.

## İçerik

Her örnek bir şehrin iki tarihli görüntüsü ve piksel bazında etiketidir. Etiket yalnızca **kentsel değişimi** gösterir (yeni bina, yol gibi); bitki örtüsü, su ve mevsim değişimi etiketlenmemiştir. Tuz Gölü bu yüzden OSCD ile eğitilen modelle ölçülmez.

### Eğitim: 14 şehir

| Şehir | Boyut (piksel) | 1. tarih | 2. tarih | Değişen piksel (%) |
|---|---|---|---|---|
| `abudhabi` | 799 x 785 | 2016-01-20 | 2018-03-28 | 3,76 |
| `aguasclaras` | 471 x 525 | 2015-09-16 | 2017-10-15 | 1,64 |
| `beihai` | 902 x 772 | 2016-12-09 | 2018-03-09 | 2,49 |
| `beirut` | 1180 x 1070 | 2015-08-20 | 2017-10-03 | 2,69 |
| `bercy` | 395 x 360 | 2016-11-30 | 2017-08-29 | 0,74 |
| `bordeaux` | 517 x 461 | 2016-05-04 | 2017-10-26 | 1,00 |
| `cupertino` | 1015 x 788 | 2015-09-18 | 2018-03-26 | 2,37 |
| `hongkong` | 695 x 540 | 2016-09-27 | 2018-03-23 | 3,56 |
| `mumbai` | 858 x 557 | 2015-11-30 | 2018-03-19 | 2,56 |
| `nantes` | 522 x 582 | 2015-08-21 | 2017-10-14 | 1,14 |
| `paris` | 408 x 390 | 2016-11-30 | 2017-11-07 | 0,29 |
| `pisa` | 776 x 718 | 2015-07-04 | 2018-02-11 | 1,64 |
| `rennes` | 339 x 563 | 2015-08-21 | 2017-06-21 | 2,58 |
| `saclay_e` | 639 x 688 | 2016-03-15 | 2017-08-29 | 0,99 |

Toplam 6.517.578 pikselin 149.190 tanesi, yani **%2,29** değişim. Her piksele "değişmedi" diyen bir model %97,71 doğruluk alır ama hiçbir şey bulmaz. Başarı bu yüzden değişim sınıfının F1 ve IoU değerleriyle ölçülür.

### Test: 10 şehir

| Şehir | Boyut (piksel) | 1. tarih | 2. tarih |
|---|---|---|---|
| `brasilia` | 433 x 469 | 2015-09-16 | 2017-10-17 |
| `chongqing` | 730 x 544 | 2017-04-14 | 2018-04-02 |
| `dubai` | 774 x 634 | 2015-12-11 | 2018-03-30 |
| `lasvegas` | 824 x 716 | 2015-08-20 | 2018-02-05 |
| `milano` | 545 x 558 | 2016-12-28 | 2018-01-22 |
| `montpellier` | 426 x 451 | 2015-08-12 | 2017-10-30 |
| `norcia` | 241 x 385 | 2015-07-11 | 2017-10-18 |
| `rio` | 353 x 426 | 2016-04-24 | 2017-10-11 |
| `saclay_w` | 639 x 688 | 2016-03-15 | 2017-08-29 |
| `valencia` | 458 x 476 | 2016-07-30 | 2017-11-07 |

Test etiketlerinin yalnızca okunabildiği, boyutu ve kodlaması denetlendi. Değişim oranı hesaplanıp yazılmadı; test ölçümü 20. günde bir kez yapılacak.

## Bilinen sorunlar

1. **Etiket kodu README'dekinden farklı.** Verinin kendi README dosyası TIF etiketlerini "0 değişmedi, 1 değişti" diye anlatır. Dosyalarda ise **1 = değişmedi, 2 = değişti** yazar. PNG etiketleriyle (0/255) karşılaştırma 24 şehirde de bunu doğruladı. README'ye uyup 1 değerini değişim sayan bir kod, sınıfları ters öğrenir.
2. **İki tarihin özgün boyutu bazı şehirlerde farklı.** Örneğin `saclay_e` için 10 m bantlar 639 x 688 ve 631 x 679 piksel. Hizalı (`_rect`) dosyalarda boyut aynıdır.
3. **Sıfır değerli pikseller var.** Hizalı `nantes` görüntüsünün son sütunu, iki tarihte de 60 m bantlarda (B01, B09, B10) sıfırdır. Diğer eğitim şehirlerinde sıfırların oranı %0,003'ün altındadır.
4. **10.000'in üstünde değerler var.** L1C verisinde 10.000, yansıtma 1,0 demektir. Eğitim şehirlerinde en yüksek değer 35.823; oranları her şehirde %0,01'in altında. Normalizasyon bu uç değerlere dayanıklı olmalı.
5. **Bazı şehirler birbirine çok yakın.** GeoJSON sınırlarına göre `saclay_e` (eğitim) ile `saclay_w` (test) ortak kenarlı, tarihleri de aynıdır. Resmî ayrım değiştirilmedi, ancak `saclay_w` skoru bağımsız bir şehirdeki başarıyı olduğundan iyi gösterebilir. `paris` ile `bercy` arasında da yaklaşık 300 m vardır; ikisi doğrulama ayrımında aynı tarafta tutulmalı.
6. **Veri küçük ve dengesiz.** Yalnızca 24 bölge var ve değişim oranı eğitim şehirleri arasında %0,29 ile %3,76 arasında oynuyor. Model, bu bölgelere benzemeyen yerlerde ayrıca sınanmadan güvenilir sayılmamalı.
