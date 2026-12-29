# YZ Kullanım Analizi 

**Proje:** SFT Ensembles, Kolektif Öğrenme 2026/1
**Hazırlayan:** Muhammet Emin Aydınalp

## 1. YZ'yi nerede kullandım?

Projede Claude Code kullandım. Kodların neredeyse tamamını Claude yazdı. Soruların kitapçıklardan çıkarılması, SFT verisinin üretilmesi, eğitimler, OPD ve test ölçümleri bu kodlarla yapıldı. İlgili makaleleri okuyup özetlemesini de istedim. 

Ben daha çok yön verdim, önerileri sorguladım ve kararları onayladım. Uzun eğitimler ben onay vermeden başlamadı. Anlamadığım bir şey olduğunda önce açıklamasını istedim, sonra karar verdim.

## 2. YZ'nin çıktılarını sorguladığım yerler

Claude ÖSS sorularını ekledikten sonra çözüm üretimine geçmeye hazırdı. Ben önce bu sorularda sorun olup olmadığına bakmasını istedim. Cevap anahtarı ikinci bir yöntemle tekrar okundu ve 480 cevabın hepsi tuttu. Daha sonra şüpheli soruların görsellerine de baktırdım.

Üretimden sonra elimizde 2196 soru kaldığını gördüm. Model başarısı yüksekti, bu yüzden sayının neden bu kadar az olduğunu ve 16.384 token sınırını kimin koyduğunu sordum. Sınırı Claude'un önerdiği ve birçok çözümün bu yüzden yarıda kesildiği ortaya çıktı. Hiç doğru çözümü olmayan 154 soruyu daha yüksek sınırla yeniden ürettirdim. 77 soru bu şekilde kurtarıldı.

İlk SFT eğitimi testte artış sağlamadı. Claude 4 cevaplı bir ölçüm yapmayı önerdi. Ben önce başarıyı artırmamız gerektiğini söyledim. Bunun için DPO önerdi, ama hoca bizden SFT istiyordu, bunu hatırlattım. Sonra zor sorulara ağırlık veren SFT verisine geçtik.

OPD eğitimine başlamadan önce birkaç saatlik eğitim boşa gitmesin diye token sınırının neden 16.000 olduğunu sordum. Claude bu sınırı ölçmeden seçtiğini söyledi. Ölçünce sınırın uygun olduğu görüldü ve değiştirmedik.


## 3. Benim katkım

- Ödev 3'teki TYT verisini kullanmayı ben önerdim. Claude ilk başta başka bir veri kümesi önermişti.
- Test kümesini son 4 yıla çıkarıp 500 soruya tamamlamak ve eğitim sorularını daha eski yıllardan almak benim fikrimdi.
- Modelin kendi çözümleri yerine daha büyük bir modelin çözümlerini kullanma seçeneğini ben gündeme getirdim. SFT verisini bu şekilde oluşturduk.
- Bütün doğru çözümleri almayı da ben sordum. Sonraki veride zor sorular için uygun çözümlerin hepsini aldık.
- En iyi kayıt yerine son kaydı kullanmayı ben önerdim. Kayıtlar arasında fark az olduğu için böyle devam ettik.
- Bütün eğitimlerin ve test ölçümlerinin başlamasına ben karar verdim. 
- Deneylerden sonra claude ye sunum ve rapor taslağı oluşturmasını istedim ve sunum ve raporun üzerinden geçerek yanlış, gereksiz, yerleri düzelttirip unuttuğu veya es geçtiği yerleri tamamlayarak sunumu ve raporu son haline getirdim.


