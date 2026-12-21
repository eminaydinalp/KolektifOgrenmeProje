# Proje 1: SFT Ensembles — İlerleme Takibi

> Kolektif Öğrenme 2026/1 — Bireysel proje
> Tamamlanan maddeleri `[ ]` → `[x]` yaparak işaretle.

## Proje Özeti

Aynı SFT veri kümesi kullanılarak üç yaklaşım karşılaştırılacak:

1. **Uzman modeller:** Veri kümesi konulara göre alt kümelere ayrılır, her konu için ayrı bir model (uzman) eğitilir.
2. **Tam model (baseline):** Aynı veri kümesinin tamamıyla tek bir model eğitilir.
3. **OPD ile birleştirilmiş model:** Uzmanlar **On-Policy Distillation (OPD)** ile tek bir öğrenci modelde birleştirilir. Öğrenci kendi cevaplarını üretir, sorunun konusuna ait uzman bu cevabın her token'ını puanlar (token bazında log-olasılık). Öğrenci, uzmanla arasındaki reverse KL farkını küçültecek şekilde güncellenir.

**Araştırma sorusu:** Konulara göre eğitilen uzmanların OPD ile birleştirilmesi, tüm veriyle eğitilen tek modelden daha başarılı mı?

### Ödevin genel kuralları (zorunlu)
- Eğitim **en az 2000 soru** üzerinde yapılmalı.
- Test **en az 500 soru** üzerinde ölçülmeli.
- Eğitimler test başarısını **artırmalı**. Artmıyorsa model, hiperparametre veya veri kümesi değiştirilmeli.

### Teslim edilecekler
| # | Teslim | Not ağırlığı |
|---|--------|--------------|
| 1 | IEEE konferans formatında rapor (PDF, içinde GitHub linki) | %70 (rapor + sunum) |
| 2 | Sunum dosyası (PDF) | (yukarıdakine dahil) |
| 3 | YZ kullanım raporu: YZ ile tüm diyalogların zaman bilgili PDF'i | %10 |
| 4 | YZ kullanım analizi: YZ'yi nerede kullandığın, çıktıları nasıl doğruladığın, kendi katkın (kendin yazacaksın) | %20 |

> ⚠️ Sınıfta sunum yapılmazsa projeden en fazla %30 alınabilir. Yükleme yeri: online.yildiz.edu.tr (final tarih ve saatine kadar).

---

## Alınan Kararlar (2026-12-21)
- **Model:** `Qwen/Qwen3.5-4B` (thinking modu). Ödev 3'te denendi, bilgisayarda yüklü. Eğitim LoRA ile (24 GB'a tam fine-tuning sığmaz).
- **Donanım:** RTX 4090 24 GB, 61 GB RAM.
- **Veri:** Ödev 3'teki ÖSYM sınav soruları (`/home/muhammet/Documents/Projects/-dev3`) + ÖSS 2006–2009 1. bölüm.
  - **Test:** TYT 2023–2026 = 500 soru (seçmeli Felsefe soruları dahil). Hiçbir eğitim, seçim veya ağırlık adımında kullanılmaz.
  - **Eğitim:** YGS 2010–2017 (2015 hariç) + TYT 2018–2022 + 2018 TYT örnek kitapçığı + ÖSS 2006–2009 1. bölüm (Türkçe, Sosyal-1, Matematik-1, Fen-1). Beklenen ≈ 2300 soru.
  - **Konular (uzmanlar):** Türkçe, Sosyal, Matematik, Fen.
  - MSÜ elendi: ÖSYM kitapçığın sadece %10'unu yayımlıyor.
  - ÖSS 2. bölüm (AYT seviyesi) ve ÖSS 2001–2005 yedekte. Bağlantılar `data/raw/oss/sources_oss.json` içinde.
- **SFT verisi:** Daha büyük bir öğretmen modelin (Qwen3.5-9B / 27B) çözümleri. Amaç: ≥ 2000 soruyu kapsamak ve gerçek kazanç. Öğretmen küçük bir denemeyle seçilecek.

## Faz 0 — Kurulum ve Kararlar
- [x] Hesaplama kaynağı: yerel RTX 4090 24 GB
- [x] Temel modeli seç: Qwen3.5-4B
- [x] Veri kümesini seç: ÖSYM soruları (yukarıdaki kararlar)
- [ ] Python ortamları: veri (`.venv`, pymupdf) ve eğitim/değerlendirme (`.venv-eval`, Ödev 3'teki `requirements-eval.txt`)
- [ ] Repo klasör yapısı: `data/`, `scripts/`, `results/`, `report/`, `docs/`
- [ ] `CLAUDE.md` (Ödev 3'teki çalışma kuralları: test hiç kullanılmaz, GPU işi bitince sor, YZ konuşma kaydı)
- [x] Değerlendirme metriği: doğruluk + ÖSYM neti (Ödev 3'teki gibi, sadece açıkça yazılan cevap kabul edilir)
- [ ] OPD'nin hangi biçimde uygulanacağını hocayla netleştir (önerilen tanım yukarıda)
- [ ] Hocaya sor: "artış" base modele göre mi ölçülüyor, uzmanlarda kendi konusundaki artış yeterli mi, Ödev 3 verisinin kullanılması uygun mu
- [ ] Rastgelelik tohumlarını (seed) sabitle

## Faz 1 — Veri Hazırlığı
- [x] ÖSS 2006–2009 kitapçıklarını ve cevap anahtarlarını indir (`data/raw/oss/`)
- [x] Ödev 3'ten veri hattını al: `download_pdfs.py`, `extract_questions.py`, `build_splits.py`, `sources.json`, TYT/YGS PDF'leri
- [x] `sources.json`: TYT 2023 ve 2024'ü `test` yap, ÖSS 2006–2009'u `train` olarak ekle
- [x] Çıkarma scriptini ÖSS'ye uyarla ve çalıştır
  - Düzeltme 1: Formüllerdeki tek başına sayılar (üs, alt indis) sayfa numarası sanılıyor, soru kutusu erken kesiliyordu. Sayfa numarası için "sayfanın en altında ve ortada" şartı eklendi.
  - Düzeltme 2: Aynı satırdaki şıklar birkaç piksel farklı yükseklikte olunca A–E sırası bozuluyordu. Şıklar önce satırlara toplanıp sonra soldan sağa sıralanıyor.
  - Bu düzeltmeler eski eğitim verisini de iyileştirdi: YGS 2010'da uyarılı soru 16 → 1, 2018 TYT örnek kitapçığında 10 → 3.
  - [x] TYT/YGS kayıtları Ödev 3'tekilerle karşılaştırıldı: 2555 kaydın 24'ü değişti (hepsi YGS 2010 ve TYT 2018 örnek, hepsi iyileşme). Test soruları birebir aynı.
  - [x] ÖSS: her yıl 120 soru, uyarı 0, cevapsız soru 0. Ders aralıkları kitapçık başlığından okundu (2009 Fen'de aralıklar farklı: 1–10 / 11–20 / 21–30).
  - [x] Rastgele ÖSS soruları görselleriyle elle kontrol edildi (kırpma tam, cevaplar doğru)
- [x] Eğitim / test bölmelerini oluştur (`build_splits.py`)
  - [x] Eğitim: **2367 soru** (Türkçe 640, Sosyal 569, Matematik 638, Fen 520)
  - [x] Test: **500 soru** (TYT 2023–2026, Türkçe 160, Sosyal 100, Matematik 160, Fen 80)
  - [x] Sızıntı kontrolü: testle benzer eğitim sorusu 0. Atılan 168 soru: 2015 YGS (cevap anahtarı yok) + 3 okunamayan soru
- [x] Kaynak etiketi: `exam` alanı (TYT / YGS / ÖSS)
- [ ] Konu bazlı alt kümeler (Türkçe, Sosyal, Matematik, Fen) ve tam küme
- [ ] Prompt formatını Ödev 3'teki gibi sabitle (görsel + metin birlikte)
- [ ] Veri istatistikleri tablosu (rapor için)

## Faz 1.5 — Öğretmen Modelle SFT Verisi Üretimi
- [ ] Öğretmen adaylarını 50 eğitim sorusunda dene: Qwen3.5-9B (FP8) ve Qwen3.5-27B (Int4). Doğruluk ve hız ölç
- [ ] Öğretmeni seç, soru başına çözüm sayısını ve maksimum token sınırını belirle
- [ ] Tüm eğitim sorularına çözüm üret (uzun sürecek, `--resume` ile)
- [ ] Doğru çözümleri seç (Ödev 3'teki filtreler: `</think>` var, yabancı harf yok, token sınırı)
- [ ] SFT verisinin kapsadığı soru sayısı ≥ 2000 mü kontrol et

## Faz 2 — Değerlendirme Altyapısı ve Baseline
- [ ] Değerlendirme scriptini yaz (`src/evaluate.py`): üretim, cevap ayıklama, doğruluk hesabı
- [ ] Hem **genel** hem **konu bazlı** doğruluk raporlansın
- [ ] Üretim ayarlarını sabitle (greedy veya sabit sıcaklık, max token)
- [ ] **Base modeli** test kümesinde değerlendir → referans (sıfır noktası) skor
- [ ] Sonuçları `results/base.json` olarak kaydet

## Faz 3 — SFT Eğitim Altyapısı
- [ ] SFT eğitim scriptini yaz (`src/train_sft.py`, TRL `SFTTrainer` + LoRA veya tam fine-tuning)
- [ ] Hiperparametreleri config dosyasından okut (`configs/*.yaml`)
- [ ] Küçük bir alt kümeyle hızlı deneme (smoke test) yap: loss düşüyor mu?
- [ ] Sadece cevap token'ları üzerinden loss hesaplandığını doğrula (prompt maskelenmiş olmalı)

## Faz 4 — Yaklaşım 2: Tam Veriyle Eğitilen Model
- [ ] `full.jsonl` ile SFT eğitimi
- [ ] Test kümesinde değerlendir (genel + konu bazlı)
- [ ] **Base modele göre artış var mı?** Yoksa → hiperparametre / model / veri değişikliği (kurala göre zorunlu)
- [ ] En iyi ayarları kaydet. Uzmanlar da aynı ayarlarla eğitilsin ki karşılaştırma adil olsun.

## Faz 5 — Yaklaşım 1: Konu Uzmanları
- [ ] Her konu için ayrı SFT eğitimi (`expert_<konu>`)
  - [ ] Uzman 1
  - [ ] Uzman 2
  - [ ] Uzman 3
  - [ ] (Uzman 4 / 5 …)
- [ ] Her uzmanı **tüm** test kümesinde değerlendir (kendi konusu + diğer konular → uzmanlaşma matrisi)
- [ ] Uzmanların kendi konusunda base modeli ve tam modeli geçip geçmediğini kontrol et
- [ ] (Opsiyonel referans) **Oracle yönlendirme:** her test sorusunu kendi konusunun uzmanına gönder. Bu, uzmanların birlikte ulaşabileceği üst sınırı gösterir.

## Faz 6 — Yaklaşım 3: Uzmanların OPD ile Birleştirilmesi
- [ ] OPD algoritmasını tasarla
  - [ ] Öğrenci başlangıcı: base model (veya tam model, iki seçenek de denenebilir)
  - [ ] Her eğitim sorusu için: öğrenci cevap üretir (on-policy) → konunun uzmanı token log-olasılıklarını hesaplar → öğrenci reverse KL ile güncellenir
  - [ ] Öğretmen seçimi: sorunun konusuna göre ilgili uzman (opsiyonel: tüm uzmanların ortalaması)
- [ ] OPD eğitim scriptini yaz (`src/train_opd.py`)
- [ ] Küçük ölçekte smoke test yap (KL düşüyor mu, öğrenci bozuluyor mu?)
- [ ] Tam OPD eğitimi
- [ ] Test kümesinde değerlendir (genel + konu bazlı)
- [ ] Gerekirse iyileştir: öğrenme oranı, örnekleme sayısı, sıcaklık, adım sayısı

## Faz 7 — Analiz ve Ek Deneyler
- [ ] Ana sonuç tablosu: Base / Tam model / Uzmanlar (oracle) / OPD öğrencisi
- [ ] Konu bazlı karşılaştırma tablosu ve grafikleri
- [ ] Uzmanlaşma matrisi ısı haritası (uzman × konu)
- [ ] Eğitim eğrileri (loss, KL)
- [ ] Hesaplama maliyeti karşılaştırması (GPU saati, eğitim süresi)
- [ ] (Opsiyonel) Ablasyonlar: konu sayısı, OPD öğrenci başlangıcı, veri miktarı
- [ ] (Opsiyonel) Ek baseline: uzmanların ağırlık ortalaması / model merging (TIES vb.) ile OPD'yi karşılaştır
- [ ] Sonuçların istatistiksel güvenilirliği: birden fazla seed veya güven aralığı

## Faz 8 — Kod Teslimi (GitHub)
- [ ] README: proje açıklaması, kurulum, deneylerin nasıl tekrar üretileceği
- [ ] Tüm scriptler ve configler repoda
- [ ] Sonuç dosyaları (`results/`) repoda
- [ ] (Opsiyonel) Modelleri / adapterları Hugging Face Hub'a yükle
- [ ] Repoyu herkese açık yap ve linki rapora ekle

## Faz 9 — Rapor (IEEE Konferans Formatı)
- [ ] IEEE LaTeX/Word şablonunu indir (Overleaf önerilir)
- [ ] Bölümler:
  - [ ] Abstract
  - [ ] Introduction
  - [ ] Related Work (SFT, model ensembles, knowledge distillation, on-policy distillation, mixture of experts / model merging)
  - [ ] Method (veri bölme, uzman eğitimi, OPD formülasyonu)
  - [ ] Experimental Setup (model, veri, hiperparametreler, donanım)
  - [ ] Results & Discussion
  - [ ] Conclusion
  - [ ] References
- [ ] GitHub linkini ekle
- [ ] PDF olarak dışa aktar

## Faz 10 — Sunum
- [ ] Sunum slaytlarını hazırla (problem, yöntem, sonuçlar, çıkarımlar)
- [ ] PDF olarak dışa aktar
- [ ] Prova yap (süre kontrolü)

## Faz 11 — YZ Kullanım Raporları
- [ ] **YZ kullanım raporu:** YZ ile yapılan tüm diyalogları zaman bilgileriyle birlikte PDF'e aktar (bu Claude Code oturumu da dahil, düzenli olarak kaydet)
- [ ] **YZ kullanım analizi** (kendin yaz):
  - [ ] YZ'yi projenin hangi kısımlarında kullandın
  - [ ] YZ çıktılarını nasıl sorguladın ve doğruladın (ör. kodu test ettin, sonuçları elle kontrol ettin)
  - [ ] Projeye kendi katkın
- [ ] PDF olarak dışa aktar

## Faz 12 — Teslim
- [ ] Rapor PDF
- [ ] Sunum PDF
- [ ] YZ kullanım raporu PDF
- [ ] YZ kullanım analizi PDF
- [ ] online.yildiz.edu.tr'ye yükle (final tarih ve saatinden önce)
- [ ] Sunumu sınıfta yap

---

## Notlar / Karar Günlüğü
| Tarih | Karar / Not |
|-------|-------------|
| 2026-12-21 | Proje başlatıldı, progression.md oluşturuldu |
| 2026-12-21 | Veri kararları: test TYT 2023–2026 (500), eğitim + ÖSS 2006–2009 1. bölüm (2367). MSÜ elendi (sadece %10'u yayımlanıyor). SFT verisi büyük öğretmen modelle üretilecek |
