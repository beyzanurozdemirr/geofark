# GeoFark

Aynı yerin iki tarihli Sentinel-2 uydu görüntüsünden değişim tespiti.

- **Yapılaşma:** PyTorch ile siyam U-Net, OSCD verisi
- **Su alanı:** Tuz Gölü için NDWI indeksi
- **Demo:** Streamlit ile değişim haritası

> **Durum:** geliştirme aşamasında. Şu an paket iskeleti ve bant tanımları hazır; henüz eğitilmiş model veya sonuç yok. Güncel durum: [docs/ILERLEME.md](docs/ILERLEME.md), plan: [docs/PLAN.md](docs/PLAN.md).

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

## Geliştirme

```bash
ruff check .
ruff format --check .
pytest
```

Testler küçük sentetik veriyle çalışır, OSCD indirmesi istemez.

## Dizinler

| Dizin | İçerik |
|---|---|
| `src/geofark/` | Python paketi |
| `tests/` | Testler |
| `docs/` | Plan ve ilerleme günlüğü |
| `results/` | Deney sonuçları (JSON) |
| `models/` | Küçük model ağırlıkları |

## Veri ve lisans

Projede [OSCD](https://huggingface.co/datasets/hkristen/oscd) (Onera Satellite Change Detection) verisi kullanılacak. Veri **CC BY-NC-SA 4.0** lisanslıdır: atıf gerekir, ticari kullanım yasaktır, uyarlamalar aynı lisansla paylaşılır. Veri bu depoda yer almaz.

Depodaki kod [MIT](LICENSE) lisanslıdır. MIT lisansı OSCD verisini kapsamaz.

> R. C. Daudt, B. Le Saux, A. Boulch, Y. Gousseau. "Urban Change Detection for Multispectral Earth Observation Using Convolutional Neural Networks." IGARSS 2018, s. 2115-2118.
