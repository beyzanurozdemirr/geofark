# GeoFark

Aynı yerin iki tarihli Sentinel-2 uydu görüntüsünden değişim tespiti.

- **Yapılaşma:** PyTorch ile siyam U-Net, OSCD verisi
- **Su alanı:** Tuz Gölü için NDWI indeksi
- **Demo:** Streamlit ile değişim haritası

> **Durum:** geliştirme aşamasında. Veri hattı hazır ([1. hafta özeti](docs/HAFTA_1.md)); henüz eğitilmiş model yok. Öğrenmeyen [temel çizgi](docs/TEMEL_CIZGI.md) doğrulamada F1 0,282 alıyor, modeller bunu aşmaya çalışacak. Güncel durum: [docs/ILERLEME.md](docs/ILERLEME.md), plan: [docs/PLAN.md](docs/PLAN.md).

## Neden iki ayrı yöntem?

OSCD etiketleri yalnızca kentsel değişimi (yeni bina, yol gibi) gösterir. Bu veriyle eğitilen model su değişimini öğrenmez. Bu yüzden göl alanı, yeşil ve yakın kızılötesi bantlardan hesaplanan NDWI ile ölçülür.

## Kurulum

Python 3.11 veya üstü gerekir.

```bash
git clone https://github.com/beyzanurozdemirr/geofark.git
cd geofark
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
geofark bantlar
```

## Veriyi hazırlama

```bash
geofark indir      # OSCD'yi data/oscd altına indirir, sha256 özetini doğrular, açar
geofark dogrula    # 24 şehrin bantlarını, etiketlerini ve tarihlerini denetler
```

İndirme 513 MB'tır; zip ve açılmış dosyalar birlikte yaklaşık 1,3 GB yer tutar. İndirme yarıda kesilirse aynı komut kaldığı yerden sürer.

Bantların okunması, 10 m ızgaraya taşınması ve normalizasyonu Python'dan kullanılır. Örnek kod, kararlar ve ölçümler: [docs/ON_ISLEME.md](docs/ON_ISLEME.md).

Eğitim/doğrulama ayrımı, parçalama ve verinin özellikleri: [docs/VERI_KESFI.md](docs/VERI_KESFI.md).

![OSCD örnekleri: önce, sonra ve etiketlenen değişim](docs/gorseller/ornek_parcalar.png)

## Geliştirme

```bash
ruff check .
ruff format --check .
pytest
```

`dev` seçeneği PyTorch ve matplotlib de kurar. Linux'ta ekran kartı yoksa önce `pip install torch --index-url https://download.pytorch.org/whl/cpu` çalıştırmak indirmeyi çok küçültür.

Testler küçük sentetik veriyle çalışır, OSCD indirmesi istemez.

## Dizinler

| Dizin | İçerik |
|---|---|
| `src/geofark/` | Python paketi |
| `tests/` | Testler |
| `src/geofark/deneyler/` | Yeniden çalıştırılabilir ölçümler |
| `docs/` | Plan, veri kartı, ön işleme, veri keşfi ve ilerleme günlüğü |
| `results/` | Denetim ve deney sonuçları (JSON) |
| `models/` | Küçük model ağırlıkları |

## Veri ve lisans

Projede [OSCD](https://huggingface.co/datasets/hkristen/oscd) (Onera Satellite Change Detection) verisi kullanılıyor. Veri **CC BY-NC-SA 4.0** lisanslıdır: atıf gerekir, ticari kullanım yasaktır, uyarlamalar aynı lisansla paylaşılır. Veri bu depoda yer almaz. İçeriği ve bilinen sorunları: [docs/VERI_KARTI.md](docs/VERI_KARTI.md).

Depodaki kod [MIT](LICENSE) lisanslıdır. MIT lisansı OSCD verisini ve ondan uyarlanan [görselleri](docs/gorseller/README.md) kapsamaz.

> R. C. Daudt, B. Le Saux, A. Boulch, Y. Gousseau. "Urban Change Detection for Multispectral Earth Observation Using Convolutional Neural Networks." IGARSS 2018, s. 2115-2118.
