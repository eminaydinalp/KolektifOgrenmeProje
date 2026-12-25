# Claude için proje notları

- Önce `progression.md` dosyasını oku: amaç, kararlar, durum ve yapılacaklar orada.
- Kullanıcıyla Türkçe konuş.
- İş bitince `progression.md` içindeki ilgili kutuyu `[x]` yap, önemli kararları "Notlar / Karar Günlüğü" tablosuna ekle.
- Test seti TYT 2023–2026 (`data/final/test.jsonl`, 500 soru) **asla** eğitimde, SFT verisi üretiminde, hiperparametre seçiminde, OPD'de veya model seçiminde kullanılmaz.
- Her soruya görsel + metin birlikte verilir (`scripts/eval_model.py` içindeki `build_messages`). Eğitimde ve OPD'de de aynı format.
- GPU: RTX 4090 24 GB. Veri ortamı `.venv`, değerlendirme/eğitim ortamı `.venv-eval` (`requirements-eval.txt`, sürümler Ödev 3 ile aynı).
- `data/images/` git'te yok: `.venv/bin/python scripts/extract_questions.py` ile üretilir.
- Ödev 3 (aynı ders, aynı veri ve model): `/home/muhammet/Documents/Projects/-dev3`. Oradaki scriptler buraya alındı ve uyarlandı.
- Sonuçları `results/<run>/` altında tut.
- Bir eğitim veya uzun bir üretim/değerlendirme bittiğinde sıradaki uzun GPU çalıştırmasını kendiliğinden başlatma, önce kullanıcıya sor. Kısa denemeler (duman testi, ~50 soruluk karşılaştırma) serbest.
- **YZ konuşma kaydı (ödev teslimi, 10 puan):** Her oturumun sonunda, ya da kullanıcı işi bitirdiğini söyleyince, kullanıcıya hatırlat ve onay verirse `python scripts/export_claude_sessions.py` çalıştırıp `docs/yz_konusmalari/` altındaki tarihli dosyaları commit et. Önemli kararları ve YZ hatalarını YZ kullanım analizi için `progression.md` notlarına ekle.
- Rapor, sunum ve promptlarda **noktalı virgül kullanma**. Cümleleri böl ya da bağlaçla bağla.
- **Hangi dosya nerede:** GitHub'da kodlar, notlar, sonuç özetleri ve `results/*/answers.jsonl` var (her sorunun cevapları, uzun metin yok). Ham cevaplar (`predictions.jsonl`, `rollout_*.jsonl`), SFT verisi ve `checkpoints/` sadece GPU'lu Linux bilgisayarda. Yeni ölçümden sonra `python scripts/compact_results.py` çalıştır. Mac'te analiz ve rapor yapılır, eğitim ve ölçüm yapılmaz.
