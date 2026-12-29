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
- [x] OPD'nin hangi biçimde uygulanacağını hocayla netleştir (önerilen tanım yukarıda). 2026-12-24: kullanıcı hocaya sordu, OPD'nin On-Policy Distillation olduğu teyit edildi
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
  - [x] Üretim öncesi ek ÖSS kontrolü: cevap anahtarı `pdftotext` ile bağımsız ikinci kez okundu, 480/480 uyuşuyor. Sayfa artığı, boş şık, kısa kök yok. Cevap dağılımı dengeli (A 96, B 94, C 101, D 92, E 97). ÖSS'de ortak parçalı soru yok. En uzun iki görsel (tam sütun grafikli sorular) doğru kırpılmış.
  - [x] Prompt ve yöntem Ödev 3 ile aynı: `SYSTEM`, `INSTRUCTION`, örnekleme ayarları, cevap okuma, SFT filtresi ve eğitimdeki `build_messages` değişmedi (sadece `--quantization` seçeneği eklendi)
- [x] Eğitim / test bölmelerini oluştur (`build_splits.py`)
  - [x] Eğitim: **2367 soru** (Türkçe 640, Sosyal 569, Matematik 638, Fen 520)
  - [x] Test: **500 soru** (TYT 2023–2026, Türkçe 160, Sosyal 100, Matematik 160, Fen 80)
  - [x] Sızıntı kontrolü: testle benzer eğitim sorusu 0. Atılan 168 soru: 2015 YGS (cevap anahtarı yok) + 3 okunamayan soru
- [x] Kaynak etiketi: `exam` alanı (TYT / YGS / ÖSS)
- [ ] Konu bazlı alt kümeler (Türkçe, Sosyal, Matematik, Fen) ve tam küme
- [ ] Prompt formatını Ödev 3'teki gibi sabitle (görsel + metin birlikte)
- [ ] Veri istatistikleri tablosu (rapor için)

## Faz 1.5 — Öğretmen Modelle SFT Verisi Üretimi
- [x] Öğretmen adaylarını 50 eğitim sorusunda dene (thinking, soru başına 2 çözüm, 16K token, seed 0)
  - Qwen3.5-27B ve 35B-A3B elendi: Int4 sürümleri bile 24 GB'a sığmıyor (30.2 GB ve 24.4 GB).
  - `ogretmen_4b` (Qwen3.5-4B): çözüm doğruluğu 69/100, en az bir doğru çözümü olan soru 38/50, kesilen 12, medyan 2520 token, 8.3 dk
  - `ogretmen_9b_fp8` (Qwen3.5-9B, vLLM FP8): çözüm doğruluğu **82/100**, en az bir doğru çözümü olan soru **45/50**, kesilen 5, medyan 2220 token, 9.3 dk
  - Sadece 9B'nin çözdüğü soru 8, sadece 4B'nin çözdüğü 1. Tüm testlerde 9B daha iyi (en büyük fark Türkçe 11→15/20 ve Matematik 18→23/26).
  - SFT filtresinden (8192 token) geçen doğru çözümü olan soru: 9B'de 40/50. Sınır 16384 olursa 45/50. Kayıpların hepsi token sınırından.
- [x] Öğretmeni seç: Qwen3.5-9B FP8, soru başına 4 çözüm, üretimde en fazla 16384 token
- [x] Tüm eğitim sorularına çözüm üret: `gen_train_9b` (2367 soru × 4, 582 dk, 2026-12-22 01:31'de bitti)
  - Çoğunluk oyu doğruluğu %88.1 (2086/2367), tek çözüm doğruluğu %84.0 (7953/9468), en az bir doğru çözümü olan soru 2213/2367
  - Kesilen çözüm 554, medyan 2360 token. Testlere göre çoğunluk oyu: Türkçe %81.6, Sosyal %89.8, Matematik %92.0, Fen %89.6
  - Filtreden geçen doğru çözümü olan soru (val ayrılmadan önce): 8192 token ile 2101, 12288 ile 2169, 16384 ile 2196
  - `build_sft_data.py` soruların %5'ini val için ayırıyor. Bu yüzden 8192 sınırında eğitime yaklaşık 1996 soru kalıyor, yani 2000'in altı. Sınır kararı bekleniyor.
- [x] Hiç doğru çözümü olmayan 154 soruyu 32768 token ve seed 1 ile yeniden üret (`gen_train_9b_32k`, 224 dk). 77 soru kurtarıldı, 71 çözüm 32K'da da kesildi.
  - İki üretim `results/gen_train_9b_merged/` altında birleştirildi. 154 sorunun kaydı 32K üretimle değiştirildi, böylece her soruda 4 çözüm var.
- [x] Doğru çözümleri seç (`build_sft_data.py`, Ödev 3 kuralı, token filtresi yok): sft_train 2512 örnek / 2165 soru, sft_val 120 örnek / 108 soru, val 118 soru
- [x] SFT verisinin kapsadığı soru sayısı ≥ 2000 mü kontrol et: 2165 ✓
- [x] Bellek denemesi (LoRA r16, tek örnek, gradient checkpointing): toplam 3K token 14.7 GB, 12.7K 16.5 GB, 16.6K 17.2 GB, 20.9K 18.8 GB, 24.9K 20.8 GB / 13.9 sn. 28.5K bellek taşıyor.
  - Karar: `--max-tokens 24576`. 17 örnek ve 12 soru düştü. **Son SFT verisi: sft_train 2495 örnek / 2153 soru**, sft_val 120 / 108.
- [x] Hiçbir üretimde doğru çözümü olmayan şüpheli soruları incele (40 soru, 4 çözümden en az 3'ü aynı yanlış şıkta)
  - 9 görsel ve 6 metin kontrol edildi. Kırpma ya da metin bozulması yok. YGS 2016 Fen 7'de anahtar resmi ÖSYM anahtarıyla aynı (A) ama fiziksel olarak D daha doğru görünüyor. Bu sorular SFT'ye girmiyor.

## Faz 2 — Değerlendirme Altyapısı ve Baseline
- [ ] Değerlendirme scriptini yaz (`src/evaluate.py`): üretim, cevap ayıklama, doğruluk hesabı
- [ ] Hem **genel** hem **konu bazlı** doğruluk raporlansın
- [ ] Üretim ayarlarını sabitle (greedy veya sabit sıcaklık, max token)
- [x] **Base modeli** test kümesinde değerlendir → referans (sıfır noktası) skor. `base_think` (think, n=1, 32768 token, Ödev 3 ile aynı ayarlar, 60.9 dk): **%78.0 (390/500)**, resmi 480 soruda net 347.5, kesilen 14. Türkçe %71.9, Sosyal %86.0, Matematik %74.4, Fen %87.5. 2025–2026'da 194/250, Ödev 3 base ile birebir aynı. Tek örnekte standart hata yaklaşık ±1.9 puan.
- [ ] Sonuçları `results/base.json` olarak kaydet

## Faz 3 — SFT Eğitim Altyapısı
- [x] SFT eğitim scripti: Ödev 3'ten `scripts/train_sft.py` (kendi döngüsü, LoRA r16, tek örnek + gradyan biriktirme, görsel + metin istem)
- [x] Hiperparametreler komut satırından alınıyor, her çalıştırmada `results/<run>/config.json` yazılıyor (ayrı yaml gerekmedi)
- [x] Duman testi `sft_duman` (32 örnek, 4 adım): süreç çalışıyor, tepe bellek 16.5 GB, örnek başına ~1.5 sn. Warmup 10 > 4 adım olduğu için kayıp değişmedi, beklenen durum.
- [x] Kayıp sadece cevap token'larında: `completion_logps` hedefi istem sonrasından (`start`) alıyor

## Faz 4 — Yaklaşım 2: Tam Veriyle Eğitilen Model
- [x] `data/sft/sft_train.jsonl` ile SFT eğitimi: `sft_full` başlatıldı (2026-12-22, Ödev 3 ayarları: r16, alpha 32, lr 1e-4, accum 16, 2 epoch, 312 adım, ~2.2 saat). Başlangıç val kaybı 0.670. Val kaybı 210. adımda 0.632, düzenli düşüyor. Kullanıcı onayıyla eğitim bitince otomatik zincir: son kayıt `step_312` birleştirilir (`checkpoints/sft_full/merged`, karar: best değil son kayıt. Val küçük (120 örnek) ve kayıp farkları gürültü düzeyinde, kayıp doğruluğu tam yansıtmıyor, cosine plan son adıma göre kurulu. Tüm modellerde (tam, uzmanlar, OPD) aynı kural. Val kaybı belirgin yükselirse epoch azaltılır) ve `sft_full_think` test değerlendirmesi başlar (log: `logs/zincir_sft_full.log`)
- [x] Eğitim bitti (150 dk). Val kaybı 0.670 → 0.6309 (son adım 312 = best).
- [x] Test kümesinde değerlendir: `sft_full_think` **%76.6 (383/500)**, resmi net 341.75 (base %78.0, net 347.5). Türkçe %71.9→%68.8, Sosyal %86→%85, Matematik %74.4→%74.4, Fen %87.5→%86.2. Kesilen 14→21 (Matematik cevapsız 11→18). Sadece base doğru 50, sadece SFT doğru 43 (McNemar p≈0.53, fark gürültü düzeyinde). Yabancı harfli çıktı 33→41. Ödev 3'te de SFT artış vermemişti (%77.6→%78.4, 250 soru).
- [x] **Base modele göre artış var mı?** İlk ölçümde (tek çözüm) hayır (2026-12-22). 4 çözümlü ölçümde **evet** (2026-12-23, aşağıda). Değişiklik kararı bekleniyor. Seçim test ile değil val ile yapılmalı.
  - Tanı (2026-12-23): SFT sorularının 1700'ü için Ödev 3'teki 4B üretimi var. Bunların 1019'unu (%60) 4B zaten 4/4 çözüyor, yani verinin çoğu öğrenciye yeni bir şey öğretmiyor. Val kaybının az düşmesi (0.67→0.63) de bunu destekliyor.
  - DPO önerildi ama ödev SFT istediği için elendi (kullanıcı).
  - Değişiklik (veri, saf SFT): zor soru odaklı seçim, `scripts/build_sft_hard.py` → `data/sft_zor/`. 4B 4/4 ise 1 öğretmen çözümü, değilse tüm temiz doğru çözümler (en fazla 4), ÖSS'de eski kural. 3440 örnek / 2153 soru, 12.8M token. Val aynı. Uzman alt kümeleri: Türkçe 1037, Sosyal 879, Matematik 837, Fen 687.
  - Plan: tam model `sft_zor` eğitilir, base / sft_full / sft_zor val'de n=4 ile karşılaştırılır. Karar val'e göre. Zincir başlatıldı 2026-12-23 09:47 (`logs/zincir_zor.log`): val_base_n4 → val_sft_full_n4 → sft_zor eğitimi → son kayıt birleştirme → val_sft_zor_n4.
  - Val sonuçları (118 soru × 4 çözüm): base tek çözüm %75.8 (358/472), çoğunluk %79.7, kesilen 18. sft_full tek çözüm **%80.7** (381/472), çoğunluk %83.0, kesilen 14. Eşli fark soru başına +0.195 ± 0.074 doğru çözüm (yaklaşık 2.6 SE). Yani SFT val'de işe yarıyor, testte tek örnekle görülmedi.
  - `sft_zor` (3440 örnek, 430 adım, 234 dk, val kaybı 0.6282, son = best): val tek çözüm **%81.1** (383/472), çoğunluk %83.9, kesilen 8. Base'e göre +0.212 ± 0.064, sft_full'a göre +0.017 ± 0.070 (fark yok). Konu (tek çözüm %): base T60 S76 M80 F84, sft_full T66 S76 M90 F84, sft_zor T68 S78 M87 F87.
  - Sonuç: iki SFT de base'i val'de açıkça geçiyor. Zor odaklı veri ek kazanç vermedi ama kesilmeyi azalttı (14→8).
  - Karar (2026-12-23, test görülmeden): devam modeli `sft_zor` (daha az kesilme, konular daha dengeli. Val iki SFT'yi istatistiksel olarak ayırmıyor, raporda sınırlılık). Asıl test ölçütü **soru başına 4 çözüm** (tek çözüm doğruluğu ortalaması). Gerekçe val'de tek örneğin gürültülü kalması. Her 4 çözümlü koşunun ilk çözümü tek çözümlü sonuç olarak da raporlanır.
  - Zincir başlatıldı (`logs/zincir_test_n4.log`): `sft_zor_think_n4` → `base_think_n4`.
  - **Test sonucu (500 soru × 4 çözüm, 2026-12-23):** base tek çözüm ortalaması **%76.0** (ilk çözüm %75.8, çoğunluk %79.8, kesilen 64/2000). sft_zor **%79.5** (ilk çözüm %80.8, çoğunluk %84.8, resmi net 386.75, kesilen 54/2000).
  - Eşli fark **+3.5 puan** (%95 GA +1.5 ile +5.5, p≈0.0007). SFT'nin daha iyi olduğu soru 117, base'in 71.
  - Konular: Türkçe 67.5→72.2 (+4.7, p≈0.02), Sosyal 78.8→85.2 (+6.5, p≈0.002), Matematik 76.1→77.2 (+1.1, anlamsız), Fen 89.1→91.2 (+2.2, anlamsız).
  - Yıllar: 2023 +5.0, 2024 +4.6, 2025 +3.2, 2026 +1.2. Kazanç yeni yıllarda azalıyor.
  - Not: base'in tek çözümlü %78.0'ı şanslı bir ölçümmüş, 4 çözümlü ortalaması %76.0. Yoksa → hiperparametre / model / veri değişikliği (kurala göre zorunlu)
- [ ] En iyi ayarları kaydet. Uzmanlar da aynı ayarlarla eğitilsin ki karşılaştırma adil olsun.

## Faz 5 — Yaklaşım 1: Konu Uzmanları
- [x] Her konu için ayrı SFT eğitimi (`expert_<konu>`)
  - 2026-12-22 gece zinciri (kullanıcı onayıyla, `logs/zincir_uzmanlar.log`): `sft_full` değerlendirmesi bitince `sft_turkce` (713 örnek), `sft_sosyal` (623), `sft_matematik` (638), `sft_fen` (521) sırayla eğitilir. Ayarlar tam modelle aynı, son kayıt kullanılır. Sonra her uzman tüm testte değerlendirilir (`sft_<konu>_think`). Veri: `data/sft/expert_<konu>/`, toplamları tam veriye eşit (2495). `train_sft.py`'ye `--data-dir` eklendi.
  - [x] `sft_turkce` (713 örnek, 90 adım, val 0.774→0.734): test %79.2, net 358.0
  - [x] `sft_sosyal` (623, 78 adım, val 0.931→0.889): %76.4, net 341.0
  - [x] `sft_matematik` (638, 80 adım, val 0.499→0.474): %77.0, net 345.5
  - [x] `sft_fen` (521, 66 adım, val 0.597→0.569): %76.4, net 338.25
- [x] Her uzmanı **tüm** test kümesinde değerlendir (kendi konusu + diğer konular → uzmanlaşma matrisi)
  | model | Türkçe | Sosyal | Matematik | Fen | genel |
  |---|---|---|---|---|---|
  | base | 71.9 | 86.0 | 74.4 | 87.5 | 78.0 |
  | tam SFT | 68.8 | 85.0 | 74.4 | 86.2 | 76.6 |
  | uzman Türkçe | 71.9 | 81.0 | 81.2 | 87.5 | 79.2 |
  | uzman Sosyal | 68.1 | 81.0 | 76.2 | 87.5 | 76.4 |
  | uzman Matematik | 68.1 | 79.0 | 80.0 | 86.2 | 77.0 |
  | uzman Fen | 67.5 | 83.0 | 76.9 | 85.0 | 76.4 |
  - Bulgu: uzmanlaşma görülmüyor. Hiçbir uzman kendi konusunda base'i geçmiyor (Matematik uzmanı hariç, ama Türkçe uzmanı Matematik'te daha iyi). Tek örnekli ölçümde gürültü (±1.9 genel, konu başına ±3–4 puan) farkları örtüyor.
  - Oracle yönlendirme (her soru kendi uzmanına): 392/500 (%78.4).
  - Ön bulgu (test sonrası, karar için kullanılmayacak): 4 uzmanın çoğunluk oyu 419/500 (%83.8). Ama bu kazancın ne kadarının farklı modellerden, ne kadarının sadece 4 örnek almaktan geldiğini ayırmak için base n=4 çoğunluk oyu gerekli.
- [x] Uzmanların kendi konusunda base modeli ve tam modeli geçip geçmediğini kontrol et
  - 2026-12-24 gece zinciri (`logs/zincir_zor_uzmanlar.log`): zor odaklı veriyle uzmanlar `sft_zor_<konu>` (Türkçe 1037, Sosyal 879, Matematik 837, Fen 687 örnek, tam modelle aynı ayarlar, son kayıt). Her uzman testte sadece kendi konusunda 4 çözümle ölçülür (`sft_zor_<konu>_think_n4`, id listeleri `data/test_ids/`). Dört ölçüm birlikte 500 sorunun tamamını kapsar, yani "her soru kendi uzmanına" sonucunu verir. Diğer konular sonra tek çözümle eklenebilir (hocaya sorulacak).
  - Eğitimler: Türkçe 130 adım (val 0.774→0.731), Sosyal 110 (→0.886), Matematik 105 (→0.472), Fen 86 (→0.567). Zincir 07:34'te bitti.
  - Sonuç (kendi konusu, n=4, örnek başına ortalama doğruluk %, parantezde çoğunluk oyu):
  | konu | soru | base | tam SFT (sft_zor) | uzman | uzman − base | uzman − tam |
  |---|---|---|---|---|---|---|
  | Türkçe | 160 | 67.5 (67.5) | 72.2 (76.2) | 72.2 (75.0) | +4.7 ±4.1, p=0.025 | 0.0 ±3.3 |
  | Sosyal | 100 | 78.8 (82.0) | 85.2 (89.0) | 83.5 (87.0) | +4.8 ±4.7, p=0.046 | −1.8 ±3.8 |
  | Matematik | 160 | 76.1 (85.0) | 77.2 (85.6) | 79.2 (87.5) | +3.1 ±4.1, p=0.13 | +2.0 ±3.1 |
  | Fen | 80 | 89.1 (91.2) | 91.2 (95.0) | 87.5 (88.8) | −1.6 ±3.7 | −3.8 ±2.9, p=0.011 |
  | Yönlendirme (500) | 500 | 76.0 (79.8) | 79.5 (84.8) | 79.2 (83.6) | +3.2 ±2.2, p=0.004 | −0.3 ±1.7, p=0.73 |
  - Bulgu: zor odaklı uzmanlar Türkçe ve Sosyal'de base'i anlamlı geçiyor, Matematik'te sayısal olarak geçiyor. Fen'de base'in altında kalıyor (Fen verisi en küçük, 687 örnek, ve base zaten %89). Hiçbir uzman kendi konusunda tam modeli anlamlı geçmiyor, Fen'de anlamlı geride. "Her soru kendi uzmanına" yönlendirmesi tam modelle aynı (79.2 ve 79.5). Yani konu bazlı bölmek, aynı veriyle tek model eğitmekten daha iyi değil. Bu OPD için önemli: öğretmenler tam modelden güçlü değil, OPD'nin tam modeli geçmesi zor görünüyor (öğrenci en iyi ihtimalle öğretmenlerin düzeyine yaklaşır).
- [ ] (Opsiyonel referans) **Oracle yönlendirme:** her test sorusunu kendi konusunun uzmanına gönder. Bu, uzmanların birlikte ulaşabileceği üst sınırı gösterir.

## Faz 6 — Yaklaşım 3: Uzmanların OPD ile Birleştirilmesi
- [x] OPD algoritmasını tasarla
  - [x] Öğrenci başlangıcı: base model. Uzmanlar ve tam model de base'den başladığı için karşılaştırma adil (tam modelden başlatmak ayrı bir deney olur)
  - [x] Her eğitim sorusu için: öğrenci cevap üretir (on-policy) → konunun uzmanı token log-olasılıklarını hesaplar → öğrenci reverse KL ile güncellenir
  - [x] Öğretmen seçimi: sorunun konusuna göre ilgili uzman (opsiyonel: tüm uzmanların ortalaması)
  - Kayıp: her token konumunda tüm kelime dağarcığı üzerinden KL(öğrenci || uzman), sıcaklık 1, 16 soruluk grupta token ortalaması. Doğru cevap kayıpta kullanılmaz.
  - Tur düzeni: öğrenci vLLM ile 272 soruya cevap üretir (değerlendirmeyle aynı örnekleme ayarları, sınır 16384 token), sonra o cevaplarla 17 güncelleme yapılır. Tam çalıştırma 8 tur, 2153 soru (tam modelle aynı sorular), 135 güncelleme. Cevaplar tur başındaki öğrenciden gelir, tur içinde öğrenci biraz değişir (raporda belirt).
  - İzleme: her turda sabit 40 val sorusunda öğrencinin taze cevaplarıyla KL. Kural: son kayıt kullanılır.
- [x] OPD eğitim scriptini yaz (`scripts/train_opd.py`). Öğrenci ve 4 uzman tek base üzerinde LoRA adaptörü. Üretim ve eğitim ayrı süreçler, yarıda kalırsa devam eder.
  - Denetimler: istem uzunluğu vLLM ile 80/80 aynı, KL(model || kendisi) = 0, gradyan sadece öğrenciye gidiyor, uzman ağırlıkları değişmiyor, en uzun örnek (17.7K token) tepe 19.5 GB ve 11.8 sn.
- [x] Küçük ölçekte smoke test yap (KL düşüyor mu, öğrenci bozuluyor mu?)
  - `opd_duman` (2026-12-24, 192 soru, 3 tur, 24 güncelleme, 30 dk): 16 val sorusunda KL 0.0346 → 0.0163 → 0.0106 → 0.0104 (%70 düşüş, dört konuda da). En olası token uyumu %93.6 → %96.5. Tepe bellek 19.5 GB. Bozulma belirtisi yok (val 12/16 → 13/16, kesilen 1 → 0). Örnek çok küçük, doğruluk hakkında sonuç çıkarılmaz.
  - Tam çalıştırma tahmini: OPD ~5–6 saat, ardından n=4 test ~3–3.5 saat.
- [x] Tam OPD eğitimi
  - 2026-12-24 başlatıldı (`opd`, `logs/zincir_opd.log`): 2153 soru, 8 tur, 135 güncelleme, lr 1e-4. Bitince son öğrenci val'de n=4 ölçülür (`val_opd_n4`, karşılaştırma: base 75.8, tam model 81.1). Test ölçümü kullanıcıya sorulacak.
  - 16384 sınırı yeniden kontrol edildi (kullanıcı sorusu): Claude bu sınırı OPD için ölçmeden seçmişti. Ölçüm: en uzun soru metniyle 16.3K cevap 19.4 GB, 20.3K cevap 21.3 GB, 22.3K taşıyor. 20K'ya çıkmak cevapların sadece %3.4'ünü kurtarırdı, sınır aynı kaldı. Sınır yalnızca OPD eğitiminde, ölçümler 32768 ile.
  - Eğitim 11:37–16:17 (4 sa 40 dk, tepe 19.7 GB). 40 val sorusunda KL (tur 0→8): 0.0369, 0.0103, 0.0053, 0.0047, 0.0038, 0.0038, 0.0035, 0.0038, 0.0035 (−%90). En olası token uyumu %93.3 → %97.9. 4. turdan sonra KL neredeyse düz.
  - Val, 118 soru, n=4 (örnek başına doğruluk %, `val_opd_n4`):
  | model | örnek başına | çoğunluk | kesilen | Türkçe | Sosyal | Matematik | Fen |
  |---|---|---|---|---|---|---|---|
  | base | 75.8 | 79.7 | 18 | 60.4 | 76.0 | 79.7 | 84.0 |
  | sft_full | 80.7 | 83.1 | 14 | 65.6 | 76.0 | 90.1 | 84.0 |
  | tam model (sft_zor) | 81.1 | 83.9 | 8 | 67.7 | 77.9 | 87.2 | 87.0 |
  | **OPD** | **82.2** | 84.7 | 11 | 67.7 | 81.7 | 89.0 | 85.0 |
  - OPD − base: +6.4 ±3.7 (p=0.0009). OPD − tam model: +1.1 ±3.5 (p=0.55, fark kanıtlanmadı). Test ölçümü için kullanıcı onayı bekleniyor.
- [x] Test kümesinde değerlendir (genel + konu bazlı)
  - `opd_think_n4` (2026-12-24, 194 dk). Karşılaştırma ölçütleri sonuç görülmeden sabitlendi: ana ölçüt örnek başına doğruluk, ana rakip tam model. 500 soru, n=4, %:
  | model | örnek başına | ilk cevap | çoğunluk (net) | kesilen | Türkçe | Sosyal | Matematik | Fen |
  |---|---|---|---|---|---|---|---|---|
  | base | 76.0 | 75.8 | 79.8 (356.75) | 64 | 67.5 | 78.8 | 76.1 | 89.1 |
  | tam model (sft_zor) | 79.5 | 80.8 | 84.8 (386.75) | 54 | 72.2 | 85.2 | 77.2 | 91.2 |
  | uzmanlar (yönlendirme) | 79.2 | 78.0 | 83.6 (380.00) | 46 | 72.2 | 83.5 | 79.2 | 87.5 |
  | **OPD** | **81.2** | 81.4 | 86.0 (393.75) | 35 | 74.4 | 86.2 | 79.8 | 91.2 |
  - OPD − tam model: **+1.75 ±1.71 (p=0.044)**, 93 soruda iyi, 69 soruda kötü (işaret testi p=0.070, bootstrap %95 aralığı 0.05–3.45). Sınırda bir kanıt. OPD − base: +5.25 ±2.02 (p<0.001). OPD − uzmanlar: +2.05 ±1.84 (p=0.029). Konu bazında OPD − tam farkları tek başına anlamlı değil.
  - Sınırlar: tek eğitim tohumu, yani eğitimin rastgeleliği hata payına dahil değil. Kazancın konu uzmanlarından mı yoksa OPD yönteminin kendisinden mi geldiği ayrılmadı. Bunu ayırmak için olası kontrol deneyi: aynı OPD, ama dört konuda da öğretmen tam model.
- [x] Kontrol deneyi `opd_tek` (hoca istemedi, ek analiz, kullanıcı onayıyla 2026-12-24 gecesi): öğretmen dört konuda da tam model (`sft_zor`), geri kalan her şey `opd` ile aynı (sorular, sıra, tohum, ayarlar, ilk tur cevapları da aynen kopyalandı). Zincir: eğitim → val n=4 → test n=4 (`logs/zincir_opd_tek.log`).
  - Sonuç görülmeden sabitlenen ölçüt: testte örnek başına doğruluk. Ana karşılaştırma `opd` − `opd_tek` (uzmanların katkısı), ikinci `opd_tek` − tam model (OPD yönteminin katkısı).
  - Sonuç (2026-12-25, `opd_tek_think_n4`, `val_opd_tek_n4`, analiz `scripts/analyze_control.py`). Eğitim 4 sa 15 dk, hata yok. Val KL 0.0461 → 0.0027. Test, 500 soru, n=4, %:
  | model | örnek başına | ilk cevap | çoğunluk (net) | kesilen | Türkçe | Sosyal | Matematik | Fen |
  |---|---|---|---|---|---|---|---|---|
  | OPD (4 uzman öğretmen) | 81.2 | 81.4 | 86.0 (393.75) | 35 | 74.4 | 86.2 | 79.8 | 91.2 |
  | OPD (tek öğretmen, tam model) | 81.3 | 82.2 | 85.4 (390.5) | 39 | 72.3 | 84.2 | 83.1 | 91.9 |
  - **Ana karşılaştırma `opd` − `opd_tek`: −0.10 ±1.74 (p=0.91).** Uzman öğretmenlerin ek katkısı görülmedi. Aralık yaklaşık −1.8 ile +1.6 arası, yani küçük bir fark dışlanamıyor (eşitlik kanıtlanmış değil).
  - `opd_tek` − tam model: +1.85 ±1.71 (p=0.034, 84 iyi, 57 kötü, işaret testi p=0.028). `opd_tek` − base: +5.35 ±1.89 (p<0.001).
  - Konu bazında `opd` − `opd_tek`: Türkçe +2.0, Sosyal +2.0, Matematik −3.3 (p=0.052), Fen −0.6. Hiçbiri 0.05 altında değil, dört karşılaştırma yapıldığı da unutulmamalı.
  - Val (118 soru): `opd_tek` 82.0, OPD 82.2, tam model 81.1. `opd` − `opd_tek` +0.2 ±3.0, `opd_tek` − tam +0.9 ±3.0.
  - Yorum: OPD'nin tam modele üstünlüğü uzmanlara bağlanamaz. Aynı kazanç tek öğretmenle de çıktı, bu da OPD adımının kendisini işaret ediyor. Nedeni ölçülmedi. Sınırlar: her koşul için tek eğitim tohumu.
- [ ] Gerekirse iyileştir: öğrenme oranı, örnekleme sayısı, sıcaklık, adım sayısı

## Faz 7 — Analiz ve Ek Deneyler
- [x] Ana sonuç tablosu: Base / Tam model / Uzmanlar (oracle) / OPD öğrencisi
- [x] Konu bazlı karşılaştırma tablosu ve grafikleri
- [ ] Uzmanlaşma matrisi ısı haritası (uzman × konu)
- [x] Eğitim eğrileri (loss, KL)
- [x] Hesaplama maliyeti karşılaştırması (GPU saati, eğitim süresi)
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
- [x] IEEE LaTeX/Word şablonunu indir (Overleaf önerilir)
- [x] Bölümler:
  - [x] Abstract
  - [x] Introduction
  - [x] Related Work (SFT, model ensembles, knowledge distillation, on-policy distillation, mixture of experts / model merging)
    - MOPD (Ma vd., arXiv:2606.30406): RL uzmanları + konuya göre yönlendirme + ters KL. Qwen3-30B-A3B'de normalize skor MOPD 0.937, tüm alanlarda ortak RL (Mix-RL) 0.882.
    - Uni-MOPD (Chang vd., arXiv:2611.34397): görsel-dil modeli, 5 alan. Uzmanların ağırlık ortalamasından başlatmak base'den başlatmaktan iyi (50 adım sonra 69.8 ve 66.5). Tek model SFT 65.9. Kayıp bizimkiyle aynı (tüm kelime dağarcığı, ters KL).
    - Open-MOPD (Gao vd., arXiv:2608.19098): 3B model. Uzun cevaplı alanlar token ortalamasında baskın çıkıyor, kısa cevaplı alan az öğreniyor. Dengeleyince geri kazanım %35.6 → %83.4. Düz MOPD (28.05) ortak RL'in (28.96) altında.
    - MT-SDPO (He vd., arXiv:2609.02548): öğretmeni konuya göre değil, soruyu doğru çözene göre seçiyor. Qwen3-4B'de konu yönlendirmesi tek modelin altında kalıyor (58.9 ve 62.9).
    - MiMo-V2-Flash (arXiv:2601.02780): 12 ölçümün 8'inde öğrenci en iyi öğretmenden iyi, 4'ünde kötü.
    - **VISTA (Liu ve Zhang, arXiv:2612.07534): bizim kontrol deneyimizin karşılığını yapmış.** Tüm veriyle SFT edilmiş tek öğretmenli OPD, konu uzmanlı OPD'nin gerisinde (3 model ailesi, 3 tohum, LoRA r16). Farkı: orada uzmanlar kendi alanında tek öğretmenden iyiydi, bizde eşitler. Öğrenci de base'den değil SFT modelinden başlıyor.
    - Xie vd. (Apple, arXiv:2610.04272, sadece özet ve giriş okundu): iyi ayarlanmış SFT ile MOPD neredeyse aynı doğrulukta, MOPD 15–23 kat pahalı.
    - Düzeltme (YZ hatası): Claude kısa aramadan sonra "uzman mı, tek öğretmen mi" karşılaştırmasını yapan çalışma çıkmadığını söylemişti. Tam metinler okununca VISTA'nın bunu, MOPD ve Uni-MOPD'nin de "uzman + OPD ile tek model" karşılaştırmasını yaptığı görüldü.
  - [x] Method (veri bölme, uzman eğitimi, OPD formülasyonu)
  - [x] Experimental Setup (model, veri, hiperparametreler, donanım)
  - [x] Results & Discussion
  - [x] Conclusion
  - [x] References
- [x] GitHub linkini ekle
- [x] PDF olarak dışa aktar: `report/main.pdf`. Sayılar, tablolar ve şekiller `scripts/make_report_assets.py` ile sonuç dosyalarından üretilir

## Faz 10 — Sunum
- [x] Sunum slaytlarını hazırla (problem, yöntem, sonuçlar, çıkarımlar)
- [x] PDF olarak dışa aktar: `report/slides.pdf` (10 slayt + 1 yedek)
- [x] 2026-12-28 kullanıcı geri bildirimi: sunum yapılanları sırayla göstermeli (denedik, olmadı, şunu değiştirdik). Ardından Ödev 3 sunumunun sırasına uyarlandı (veri kümesi, soru nasıl soruluyor, eğitim kümesi, SFT örneği, yöntem, sonra deneme sırasıyla sonuçlar): 16 slayt + 3 yedek. Açıklama şeritleri kullanıcı isteğiyle kaldırıldı. İlk SFT'nin testte artış vermemesi ve veri değişikliği ayrı slaytlarda. Yeni verinin ilk veriden iyi olduğu iddia edilmiyor (val farkı +0,4 ±3,4)
- [ ] Prova yap (süre kontrolü)

## Faz 11 — YZ Kullanım Raporları
- [ ] **YZ kullanım raporu:** YZ ile yapılan tüm diyalogları zaman bilgileriyle birlikte PDF'e aktar (bu Claude Code oturumu da dahil, düzenli olarak kaydet)
- [ ] **YZ kullanım analizi** (kendin yaz):
  - [ ] YZ'yi projenin hangi kısımlarında kullandın
  - [ ] YZ çıktılarını nasıl sorguladın ve doğruladın (ör. kodu test ettin, sonuçları elle kontrol ettin)
  - [ ] Projeye kendi katkın
- [ ] PDF olarak dışa aktar

### YZ kullanım analizi için notlar (YZ hataları, kullanıcı müdahaleleri, önemli kararlar)
- **2026-12-21 (ÖSS denetimi, YZ hatası):** Claude'un ÖSS sorularında sayfa artığı aramak için yazdığı kalıp (`BASIN`, büyük/küçük harf duyarsız) "basınç" kelimesini de yakaladı ve 16 kaydı yanlışlıkla şüpheli gösterdi. Claude kayıtları tek tek açıp bunların yanlış alarm olduğunu gördü, veride sorun yoktu. Kontrol, kullanıcının "üretimden önce ÖSS sorularında sorun var mı bak" isteğiyle yapıldı.
- **2026-12-21 (kullanıcı müdahalesi):** Kullanıcı, uzun üretimden önce ÖSS verisinin ve prompt'un Ödev 3 ile aynı olduğunun doğrulanmasını istedi. Claude cevap anahtarını bağımsız ikinci bir yöntemle okudu (480/480 uyuştu) ve scriptleri Ödev 3 ile satır satır karşılaştırdı.
- **2026-12-21 (ÖSS indirme, YZ hatası):** Claude'un indirme scripti yabancı dil cevap anahtarlarını ayıklarken "İngilizce" kelimesini küçük harfe çevirirken Türkçe "İ" harfi yüzünden eşleştiremedi. 2001–2003 için Türkçe anahtar yerine İngilizce anahtar indirildi. Claude fark edip düzeltti. Bu dosyalar zaten eğitimde kullanılmıyor.
- **2026-12-21 (ÖSS indirme, YZ hatası):** Claude dosyaları arka arkaya hızlı indirdiği için ÖSYM'nin güvenlik duvarı erişimi engelledi. 2001–2005'in bir kısmı inemedi. 2006–2009 (kullanılan kısım) tam indi.
- **2026-12-21 (YZ önerisinin düzeltilmesi):** Claude önce Qwen3.5-4B-Base + MATH önerdi. Kullanıcı Ödev 3'teki TYT verisini önerince Claude bu veriyi daha uygun buldu ve önerisini değiştirdi.
- **2026-12-21 (YZ önerisinin düzeltilmesi):** Claude test setini büyütmek için MSÜ'yü hafızadan önerdi. Kullanıcı MSÜ mü ÖSS mi diye sorunca Claude kontrol etti: ÖSYM MSÜ'nün sadece %10'unu yayımlıyor, MSÜ elendi.
- **2026-12-21 (YZ önerisinin düzeltilmesi):** Claude öğretmen olarak Qwen3.5-27B'yi önermişti, ama boyutunu kontrol etmemişti. Denemeden önce baktığında Int4 sürümünün bile 30.2 GB olduğu ve 4090'a sığmadığı görüldü. Öğretmen 9B oldu.
- **2026-12-21 (YZ'nin bulduğu hata):** Ödev 3'ten alınan soru çıkarma scripti ÖSS'de formüllerdeki sayıları sayfa numarası sanıyor ve şık sırasını karıştırıyordu. Claude iki hatayı düzeltti, TYT/YGS çıktılarını Ödev 3 ile karşılaştırarak test sorularının değişmediğini doğruladı.
- **2026-12-22 (YZ kararı, kullanıcı sorgusu):** Üretim token sınırı (16384) Claude'un önerisiydi, Qwen'in önerisi 32768. Kullanıcı "2196 soru neden az, sınırı kim koydu" diye sorunca 554 kesilen çözüm ve hiç doğrusu olmayan 154 sorunun 99'unda kesilme olduğu ortaya çıktı. Bu 154 soru 32768 token ve seed 1 ile yeniden üretildi.
- **2026-12-22 (kullanıcı önerisi, YZ reddi):** Kullanıcı eksik soruları Claude'un çözmesini önerdi. Claude kullanım şartları (Claude çıktısıyla model eğitimi kısıtı), öğretmen tutarlılığı ve cevabı bilerek gerekçe uydurma riski nedeniyle önermedi.
- **2026-12-22 (YZ hatası):** SFT seçim kuralı tartışılırken Claude "ara yol" diye bir seçenek önerdi, ama bu Ödev 3 kuralının aynısıydı. Bir sonraki mesajda kendisi fark edip düzeltti.
- **2026-12-22 (YZ hatası):** İlk bellek denemesi en uzun örnekten başlıyordu. Taşma sonrası bellek boşalmadığı için 1.9K tokenlik örnek de taşmış göründü. Claude sonucun güvenilmez olduğunu fark edip testi kısadan uzuna yeniden kurdu.
- **2026-12-23 (kullanıcı müdahalesi):** İlk SFT testte artış vermeyince Claude base modelin 4 cevaplı ölçümünü önerdi. Kullanıcı önce başarıyı artırmak gerektiğini söyledi. Claude DPO önerdi, kullanıcı "hoca SFT istiyor, DPO istemiyor" diyerek düzeltti. Bunun üzerine zor soru odaklı SFT verisine geçildi.
- **2026-12-24 (kullanıcı doğrulaması):** Ödevdeki OPD'nin On-Policy Distillation anlamına geldiğini kullanıcı hocaya sorup teyit ettirdi.
- **2026-12-24 (yanlış çıkan YZ beklentisi):** Claude, uzmanlar tam modelden iyi olmadığı için OPD'nin tam modeli zor geçeceğini söyledi. Kullanıcı bu beklentiyi sorguladı. OPD tam modeli +1,75 puanla geçti (p=0,044, sınırda).
- **2026-12-24 (YZ kararı, kullanıcı sorgusu):** Claude OPD için 16384 token sınırını ölçmeden seçmişti. Kullanıcı nedenini sorunca bellek ölçüldü: 20.3K token sığıyor, 22.3K taşıyor. Sınırı büyütmek cevapların sadece %3.4'ünü kurtaracağı için sınır aynı kaldı.
- **2026-12-24/25 (YZ hatası):** Kullanıcı çalışmada yenilik olup olmadığını sordu. Claude kısa bir aramayla benzer karşılaştırma yapan çalışma çıkmadığını söyledi. Kullanıcının isteğiyle makaleler okununca VISTA, MOPD ve Uni-MOPD'nin benzer karşılaştırmalar yaptığı görüldü, Claude sözünü düzeltti.
- **2026-12-25 (YZ hatası):** Konuşma kaydını dışa aktaran script, arka plan bildirimlerini ve otomatik özetleri "Kullanıcı" mesajı olarak etiketliyordu. Claude PDF'i üretmeden önce mesajların kaynağını kontrol edip fark etti ve etiketleri düzeltti.

## Faz 12 — Teslim
- [x] Rapor PDF
- [x] Sunum PDF
- [x] YZ kullanım raporu PDF
- [x] YZ kullanım analizi PDF
- [ ] online.yildiz.edu.tr'ye yükle (final tarih ve saatinden önce)
- [ ] Sunumu sınıfta yap

---

## Notlar / Karar Günlüğü
| Tarih | Karar / Not |
|-------|-------------|
| 2026-12-21 | Proje başlatıldı, progression.md oluşturuldu |
| 2026-12-21 | Veri kararları: test TYT 2023–2026 (500), eğitim + ÖSS 2006–2009 1. bölüm (2367). MSÜ elendi (sadece %10'u yayımlanıyor). SFT verisi büyük öğretmen modelle üretilecek |
| 2026-12-22 | SFT verisi: 9B çözümleri, token filtresi yok (üretim sınırı 16384, zor 154 soru 32768 ile yeniden). Seçim kuralı Ödev 3 ile aynı (4/4 doğruysa 1, değilse en fazla 2 çözüm). Uzmanlar val'de zayıf kalırsa yedek plan "her sorudan en fazla 2" |
| 2026-12-24 | Zor odaklı konu uzmanları kendi konularında ölçüldü (n=4). Yönlendirme 79.2, tam model 79.5, base 76.0. Uzmanlar base'i geçiyor, tam modeli geçmiyor. Bu test sonucu OPD tasarım kararlarında kullanılmayacak. OPD için öğretmen ya da ayar seçimi gerekirse val (118 soru) kullanılacak |
| 2026-12-24 | OPD test sonucu: 81.2. Tam model 79.5, uzmanlar 79.2, base 76.0. OPD tam modeli +1.75 puanla geçti (p=0.044, sınırda). Claude'un "OPD'nin tam modeli geçmesi zor" beklentisi tutmadı, kullanıcı bu beklentiyi sorgulamıştı (YZ analizi için) |
| 2026-12-25 | Kontrol deneyi: tek öğretmenli OPD 81.3, dört uzmanlı OPD 81.2 (fark −0.10 ±1.74). Kazanç uzmanlara değil OPD adımına bağlı görünüyor. Raporda OPD'nin tam modeli geçmesi uzmanların faydası olarak sunulmayacak. |
| 2026-12-25 | Rapor (IEEE, LaTeX, Türkçe) ve sunum yazıldı. Ek bulgu: OPD ile tam modelin cevapsız sayısı aynı (56), kazanç yanlış cevapların azalmasından geliyor. Test sonucunun veri değişikliğini tetiklediği raporda sınırlılık olarak açıkça yazıldı. |
| 2026-12-28 | Sunum, kullanıcının isteğiyle deneme sırasına göre yeniden düzenlendi. Başarısız ilk SFT ve veri kümesi değişikliği açıkça gösteriliyor |
| 2026-12-29 | Sunum kullanıcının geri bildirimleriyle sadeleştirildi (17 slayt). 2. slayta temel model (Qwen3.5-4B) ve öğretmen model (Qwen3.5-9B), 15. slayta eğitim süreleri eklendi |
| 2026-12-29 | Rapor sunumun akışına göre baştan sona yenilendi (6 sayfa). İlk başarısız SFT denemesi, veri ve ölçüm değişikliği Bulgular bölümünde sırayla anlatılıyor. Ödev 3 raporundaki gibi eğitim ayarları tablosu eklendi. Çoğunluk oyu ve net sütunları sunumda olmadığı için rapordan çıkarıldı. Yeni verinin etkisi ile dört cevaplı ölçümün etkisinin ayrılamadığı açıkça yazıldı |
| 2026-12-29 | Düzeltme: değerlendirmede kullanılan varlık cezası (presence penalty 1,5) önceki raporda yazılmamıştı, eklendi. YKSBench kaynağının yazarları ve çalıştay bilgisi eklendi |
| 2026-12-29 | Kullanıcı kararı: raporda ve sunumda "konu" yerine "ders" kullanılıyor. Raporun alt başlıkları azaltıldı (Yöntem 3, Bulgular 2), koyu puntolu paragraf başlıkları kaldırıldı, sınırlılıklar paragraf halinde yazıldı, özetteki parantezler çıkarıldı |
| 2026-12-29 | Kullanıcı geri bildirimi: rapor edilgen akademik dile çevrildi, kısa ve kopuk cümleler birleştirildi. Özet soruyla başlamıyor. İlk başarısız deneme özet ve sonuçtan çıkarıldı, Bulgular bölümünde duruyor |
| 2026-12-29 | Kullanıcı isteğiyle "OPD nasıl çalışıyor?" ve "Çıkarımlar" slaytları sunumdan çıkarıldı (15 slayt) |
| 2026-12-29 | Teslim hazırlığı: raporun ve sunumun başlığı aynı yapıldı, GitHub linki özetin sonuna alındı, "Kod ve Yapay Zekâ Kullanımı" bölümü kaldırıldı. YZ kullanım analizi PDF'e çevrildi. YZ kullanım raporu Ubuntu (21-25 Aralık) ve Mac (29 Aralık) konuşmalarını tek PDF'te birleştiriyor |
