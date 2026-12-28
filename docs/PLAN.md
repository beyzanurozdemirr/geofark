# GeoFark: 28 günlük plan

Amaç: aynı yerin iki tarihli Sentinel-2 görüntüsünden değişimi bulmak.

- **Yapılaşma:** OSCD verisiyle eğitilen PyTorch siyam U-Net.
- **Tuz Gölü su alanı:** NDWI indeksi. OSCD yalnızca kentsel değişimi etiketlediği için göl bu modelle ölçülmez.
- **Çıktı:** Streamlit demosu ve teknik rapor.

## 1. hafta: veri

1. Depo iskeleti, README, plan, GitHub Actions
2. OSCD indirme betiği, doğrulama, veri kartı
3. Bant okuma, 10 m ızgaraya hizalama, normalizasyon
4. 96x96 parçalama, şehir bazında eğitim/doğrulama ayrımı
5. Veri keşfi: sınıf dengesi, bant dağılımları, örnek görseller
6. Ölçütler; fark + Otsu temel çizgisi
7. PyTorch Dataset, veri artırma, hafta özeti

## 2. hafta: modeller

8. Erken birleştirmeli U-Net
9. Eğitim döngüsü, yapılandırma, kayıt noktaları
10. İlk eğitim, temel çizgiyle karşılaştırma
11. Siyam U-Net, fark birleştirmeli
12. Siyam U-Net, ardışık birleştirmeli
13. Dice, focal, ağırlıklı BCE karşılaştırması
14. Üç mimarinin karşılaştırması, hafta özeti

## 3. hafta: iyileştirme ve ölçüm

15. RGB ve 13 bant karşılaştırması
16. Dikkat modülü denemesi
17. Eşik seçimi, kalibrasyon
18. Şehir bazında hata analizi (doğrulama şehirleri)
19. Kayan pencereyle büyük görüntüde tahmin
20. Son model, testte tek seferlik ölçüm, model kartı
21. ONNX aktarımı, hız ölçümü, hafta özeti

## 4. hafta: uygulama ve rapor

22. NDWI ve su maskesi modülü, Tuz Gölü için Colab defteri
23. Tuz Gölü su alanı zaman serisi
24. Streamlit demosu: iki görüntü yükleme, değişim haritası
25. Demoya harita, alan hesabı, dışa aktarma
26. Docker, uçtan uca testler
27. Teknik rapor, sonuç görselleri
28. Son README, CHANGELOG 1.0, kapanış kontrolü

## Deney kuralları

- Doğrulama kümesi 14 eğitim şehrinden, **şehir bazında** ayrılır. Aynı şehrin parçaları iki kümeye birden düşerse skor olduğundan iyi görünür.
- 10 test şehrine 20. güne kadar model seçimi için bakılmaz; test ölçümü bir kez yapılır.
- Karşılaştırılan modeller aynı bütçe ve tohumla eğitilir. Eğitim yalnızca CPU ile yapılır, günde en fazla yaklaşık 40 dakika.
- Yalnızca çalıştırılmış deneylerin skoru yazılır; düşük skor da olduğu gibi yazılır.
- Ana ölçütler değişim sınıfında F1, IoU, kesinlik ve duyarlılıktır. Değişen piksel az olduğu için genel doğruluk yanıltıcıdır.
