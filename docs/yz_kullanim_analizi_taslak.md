# YZ Kullanım Analizi (TASLAK)

**Proje:** SFT Ensembles, Kolektif Öğrenme 2026/1
**Hazırlayan:** Muhammet Emin Aydınalp

## 1. YZ'yi nerede kullandım?

Projede Claude Code kullandım. Kodların neredeyse tamamını Claude yazdı. Soruların kitapçıklardan çıkarılması, SFT verisinin üretilmesi, eğitimler, OPD ve test ölçümleri bu kodlarla yapıldı. İlgili makaleleri okuyup özetlemesini de istedim. Raporun ve sunumun ilk halini de Claude hazırladı.

Ben daha çok yön verdim, önerileri sorguladım ve kararları onayladım. Uzun eğitimler ben onay vermeden başlamadı. Anlamadığım bir şey olduğunda önce açıklamasını istedim, sonra karar verdim.

## 2. YZ'nin çıktılarını nasıl sorguladım?

**Veriyi üretimden önce kontrol ettirdim.** Claude ÖSS sorularını ekledikten sonra çözüm üretimine geçmeye hazırdı. Ben önce bu sorularda sorun olup olmadığına bakmasını istedim. Promptun ve yöntemin ödev 3 ile aynı olduğundan da emin olmak istedim. Cevap anahtarı ikinci bir yöntemle tekrar okundu ve 480 cevabın hepsi tuttu. Daha sonra şüpheli soruların görsellerine de baktırdım.

**Soru sayısı bana az geldi.** Üretimden sonra elimizde 2196 soru kaldığını gördüm. Model başarısı yüksekti, bu yüzden sayının neden bu kadar az olduğunu ve 16.384 token sınırını kimin koyduğunu sordum. Sınırı Claude'un önerdiği ve birçok çözümün bu yüzden yarıda kesildiği ortaya çıktı. Hiç doğru çözümü olmayan 154 soruyu daha yüksek sınırla yeniden ürettirdim. 77 soru bu şekilde kurtarıldı.

**DPO önerisini kabul etmedim.** İlk SFT eğitimi testte artış sağlamadı. Claude 4 cevaplı bir ölçüm yapmayı önerdi. Ben önce başarıyı artırmamız gerektiğini söyledim. Bunun için DPO önerdi, ama hoca bizden SFT istiyordu, bunu hatırlattım. Sonra zor sorulara ağırlık veren SFT verisine geçtik.

**4 cevaplı ölçümü sorguladım.** Her soruya 4 cevap almak bana ensemble gibi geldi. Bunun hocanın istediği SFT'yi karşılayıp karşılamadığını sordum. Ana sonuçta cevapların birleştirilmediğini, 4 cevabın ortalamasının alındığını öğrendim. Çoğunluk oyunu raporda ayrı verdik.

**OPD'den emin olmak istedim.** Claude ödevdeki OPD'yi On-Policy Distillation olarak yorumladı. Bunu hocaya sorup teyit ettirdim.

**OPD'den önce ayarları tekrar düşündürdüm.** Birkaç saatlik eğitim boşa gitmesin diye token sınırının neden 16.000 olduğunu sordum. Claude bu sınırı ölçmeden seçtiğini söyledi. Ölçünce sınırın uygun olduğu görüldü ve değiştirmedik.

## 3. YZ'nin yanıldığı yerler

- **OPD beklentisi:** Claude, uzmanlar tam modelden iyi olmadığı için OPD'nin tam modeli geçmesinin zor olduğunu söyledi. Ben buna katılmadım, çünkü OPD'nin amacı zaten uzmanları birleştirip daha iyi bir model elde etmekti. OPD modeli tam modeli 1,75 puan geçti (p = 0,044). Fark küçük, ama Claude'un beklentisi tutmadı. Öte yandan kontrol deneyinde aynı kazanç uzmanlar olmadan da çıktı. Yani benim düşündüğüm neden de doğrulanmadı.
- **Yenilik iddiası:** Çalışmada yenilik olup olmadığını sordum. Claude benzer bir karşılaştırma bulamadığını söyledi. Makaleleri okumasını isteyince benzer çalışmaların olduğu ortaya çıktı ve sözünü düzeltti.
- **Model seçimi:** Çözümleri üretmek için önce Qwen3.5-27B önerdi. Sonra bu modelin ekran kartına sığmadığı anlaşıldı ve 9B modele geçtik.
- **MSÜ önerisi:** Test kümesini büyütmek için MSÜ sorularını önerdi. ÖSS ile karşılaştırmasını isteyince ÖSYM'nin MSÜ sorularının sadece %10'unu yayımladığı görüldü.
- **Kendi fark ettiği hatalar:** Bir bellek testini yanlış sırayla yaptı. Konuşma kaydında da otomatik mesajları benim mesajım gibi göstermişti. İkisini de kendisi fark edip düzeltti.

## 4. Benim katkım

- Ödev 3'teki TYT verisini kullanmayı ben önerdim. Claude ilk başta başka bir veri kümesi önermişti.
- Test kümesini son 4 yıla çıkarıp 500 soruya tamamlamak ve eğitim sorularını daha eski yıllardan almak benim fikrimdi.
- Modelin kendi çözümleri yerine daha büyük bir modelin çözümlerini kullanma seçeneğini ben gündeme getirdim. SFT verisini bu şekilde oluşturduk.
- Bütün doğru çözümleri almayı da ben sordum. Sonraki veride zor sorular için uygun çözümlerin hepsini (en fazla 4) aldık.
- En iyi kayıt yerine son kaydı kullanmayı ben önerdim. Kayıtlar arasında fark az olduğu için böyle devam ettik.
- Bütün eğitimlerin ve test ölçümlerinin başlamasına ben karar verdim. Kontrol deneyini Claude önerdi, ne işe yaradığını anladıktan sonra onayladım.

## 5. Genel değerlendirme

Claude kod yazmada ve uzun deneyleri yürütmede bana çok zaman kazandırdı. Ancak bazı önerilerini kontrol etmeden, kesin gibi söyleyebiliyor. Token sınırı, model boyutu ve yenilik konusunda bunu gördüm. Bu konularda "neden böyle?" diye sorunca ya da kontrol edilince ölçülmemiş varsayımlar ortaya çıktı.

**[BURAYI SEN YAZ: Projede en çok ne öğrendin, neyi farklı yapardın?]**

**[BURAYI SEN YAZ: Kendi gözünle kontrol ettiğin bir şey varsa ekle, örneğin raporu okurken düzelttiğin yerler ya da açıp baktığın sorular.]**
