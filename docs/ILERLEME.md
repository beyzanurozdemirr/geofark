# İlerleme günlüğü

**Tamamlanan son gün:** 1 / 28
**Sıradaki:** 2. gün, OSCD indirme betiği, doğrulama ve veri kartı

## 1. gün: depo iskeleti (28 Aralık 2026)

Yapılanlar:

- `src/` düzeninde kurulabilir `geofark` paketi, `pyproject.toml`, `.gitignore`
- 13 Sentinel-2 bandının sırası, çözünürlüğü ve dalga boyu (`geofark.bantlar`)
- `geofark` komutu ve ilk alt komutu `geofark bantlar`
- GitHub Actions: Python 3.11 ve 3.13 üzerinde ruff ve pytest
- Plan, deney kuralları, README, kod için MIT lisansı

Sonuç: yerelde Python 3.13 ile 19 test geçti, ruff temiz. Henüz model veya skor yok.

Not: Sentinel-2 bantları 10, 20 ve 60 m çözünürlükte gelir. Hepsini aynı modele verebilmek için 3. günde ortak 10 m ızgaraya taşınacaklar; `Bant.olcek` gereken büyütme katsayısını verir.
