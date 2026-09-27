> Yayın hazırlığı notu (2026-09-27): Aşağıdaki belge özgün deneyin tarihsel kaydıdır. Eski yerel komutlar ve `outputs/` yolları bu küçük dağıtımın çalıştırma talimatı değildir. Güncel komutlar için [yeniden üretim](reproducibility.md), genişletilmiş kaynak taraması için [literatür denetimi](../paper/source/research_evidence.md) belgesine bakınız. Özet sonuçların dağıtımdaki konumu `results/` dizinidir. STOP_H2 değişmemiştir.

# CIFAR-100 residual P5: sinirli birincil kaynak notlari

Tarama tarihi: 2026-09-13. Kapsam: veri kaynagi, residual mimari, fonksiyon
koruyan buyume, egitim gecmisi ve temsil benzerligi. Sekiz birincil kaynak
kontrol edildi; sistematik derleme veya yenilik taramasi yapildigi iddia edilmez.
Asagidaki literatur bulgulari bu projenin deney sonucu degildir.

| Kaynak | Dogrulanan kapsam | P5 icin sinir / uygulama |
| --- | --- | --- |
| [Krizhevsky, CIFAR-10 and CIFAR-100](https://www.cs.toronto.edu/~kriz/cifar.html), veri sahibinin sayfasi ve 2009 teknik rapor baglantisi | CIFAR-100: 100 sinif, sinif basina 500 egitim ve 100 test goruntusu; ayrica 20 ust sinif etiketi. | Ana gorev fine-label 100 sinifli siniflandirmadir. Development/probe bolumleri resmi train icinden ayrilmali; test ayar secimi icin kullanilmamalidir. Son cumle bu projenin yontem karari, kaynakta bildirilen bir deney sonucu degildir. |
| [He ve ark., Deep Residual Learning for Image Recognition, CVPR 2016](https://arxiv.org/abs/1512.03385) | Residual baglantilar derin aglarin optimizasyonunu kolaylastiran bir mimari saglar. | Residual mimari secimini destekler; belirli bir buyume takviminin ustunlugunu veya P5 basarisini kanitlamaz. |
| [Chen, Goodfellow, Shlens, Net2Net, ICLR 2016](https://arxiv.org/abs/1511.05641) | Fonksiyon koruyan donusumlerle daha derin veya genis aglara bilgi aktarimi. | Fonksiyon koruyan buyumenin onceki calismasi vardir. Eklenme aninda logit esitligi ile sonraki optimizasyon yolu ayri iddialardir. Residual/normalizasyon ve optimizer durumu ayrica teknik olarak test edilmelidir. |
| [Wei ve ark., Network Morphism, 2016](https://arxiv.org/abs/1603.01670) | Derinlik, genislik ve diger mimari degisimlerde ag fonksiyonunu koruma denklemleri ve yontemleri. | Buyumeyi tek basina yeni fikir olarak sunmamak gerekir. P5'in dar sorusu ayni nihai mimariye farkli egitim yollariyla ulasmaktir. |
| [Achille, Rovere, Soatto, Critical Learning Periods in Deep Neural Networks](https://arxiv.org/abs/1711.08856) | Erken egitimde gecici girdi kisitlarinin daha sonraki ogrenmeye kalici etkilerini inceler. | Egitim gecmisi sorusuna motivasyon saglar; bu calismanin uyaran kisiti ile P5 residual buyume mudahalesi ayni degildir. P5 icin kritik donem mekanizmasi sonucu cikarilamaz. |
| [Kornblith ve ark., Similarity of Neural Network Representations Revisited, ICML 2019](https://proceedings.mlr.press/v97/kornblith19a.html), [tam metin](https://proceedings.mlr.press/v97/kornblith19a/kornblith19a.pdf) | Merkezlenmis lineer CKA ve farkli baslangiclarla egitilen temsillerin karsilastirilmasi; ortogonal donusum ve izotropik olcek degisimine degismezlik. | Ayni goruntu satirlari uzerinde CKA kullanilir. CKA birimlerin birebir esitligini olcmez; sifir varyansli temsillerde tanimsizdir. Stage2 birincil endpointi kilitli protokolden gelmeli, sonuc gorulerek secilmemelidir. |
| [Davari ve ark., Reliability of CKA as a Similarity Measure in Deep Learning, 2022](https://arxiv.org/abs/2210.16156) | CKA'nin aykiri degerlere ve davranisi cok az degistiren donusumlere duyarliligi. | Dusuk CKA tek basina farkli davranis veya farkli mekanizma kaniti degildir. Dogru/yanlis ornek ayrisimi ve tahmin uyusmazligi birlikte raporlanir. |
| [Braun, Grant, Saxe, Not all solutions are created equal, ICML 2025](https://proceedings.mlr.press/v267/braun25a.html) | Derin lineer aglarda fonksiyonel ve temsili benzerligin analitik olarak ayrisabilmesi. | Lineer ag teoremi residual CIFAR-100 agina dogrudan aktarilamaz; temsil ile davranisi ayri olcme gerekcesini destekler. |

## Analiz icin onceden acik yontem kararlari

- Birincil karsilastirma PROGRESSIVE - ONE_SHOT, ayni seed ve ayni ornek
  kimlikleri ile eslestirilir. Diger kollar baglam ve ikincil karsilastirmadir.
- Stage2 lineer CKA icin her goruntu bir satirdir. Spatial flatten ve GAP ayni
  olcum degildir; dosyanin temsil anahtari ve sekli acik tutulur.
- D = 1 - CKA. Bes seed tamamlandiginda bes eslestirilmis karsilastirma ile
  her yontemin on farkli seed cifti vardir. Iki yontemin ortalamalarina esit
  agirlik verilir. On veya yirmi cift, on veya yirmi bagimsiz tekrar degildir.
- Ortalamaya ek olarak tekil seed degerleri ve seedler arasi degisim raporlanir.
  Bes seed ile guclu genelleme veya esitlik iddiasi kurulmaz. Bir esigi
  asamamak, yontemlerin esdeger oldugunu kanitlamaz.
- Basari esikleri onceki CIFAR-10/sentetik projeden otomatik aktarilmaz.
  Esik, seed, endpoint veya kol listesi eksikse analiz bunu eksik protokol
  olarak bildirir; sonuca gore uygun bir esik uretmez.
- Tamamlanmamis egitim, development/smoke calismasi, ara checkpoint ve
  eksik/uyusmayan ornekler final sonuc yerine kullanilmaz. Kismi sonuclar
  varsa tamamlanma sayisi ile acikca etiketlenir.
- Ortalama accuracy, ayni ornekleri dogru tahmin etme anlamina gelmez.
  Ikisi dogru, yalniz sol dogru, yalniz sag dogru, ikisi yanlis-ayni sinif ve
  ikisi yanlis-farkli sinif sayilari ayri hesaplanir. Bu bes kategori tum
  degerlendirme orneklerini tam olarak boler.
- Daha onceki yerel projelerden yalniz deneysel ayrim fikirleri okunmustur;
  bu projelerin kodlari veya deney sonuclari buraya import edilmez.

Erisim notu: CVF'nin temiz HTML adresi 403 verdi; ayni calismanin CVF arama
kaydi/PDF kaydi ve yazarlarin arXiv birincil kaynagi kontrol edildi.

## Son dal icin yakin buyume onculleri (abstract-only)

2026-09-13 tarihinde arXiv abstract sayfalari dogrudan acildi:

- [Gradual DropIn](https://arxiv.org/abs/1511.06951), abstract: kademeli katman
  etkinlestirme ve CNN derinlestirme onceki calismadir; P5 ayni algoritma degildir.
- [AutoGrow](https://arxiv.org/abs/1906.02909), abstract: sig mimariden buyuyerek
  derinlik kesfi; CIFAR100 ve ResNet dahil deneyler bildirir. Burada hedef derinlik
  sabittir ve soru sequential/one-shot egitim gecmisidir, mimari arama degildir.
- [MIDAS](https://arxiv.org/abs/2409.19044), abstract: dil modellerinde stacking,
  verimlilik ve reasoning bias'i ele alinir; genel growth-induced bias yeni degildir.
- [Depth-grown Transformer analizi](https://arxiv.org/abs/2512.08819), abstract:
  depth utilization ve residual stream yapisi incelemesi komsu mekanistik onculdur.
  Bu abstract'tan CNN P5 mekanizmasi veya yenilik sonucu cikarilmaz.

Bu ek kaynaklar tam-metin incelemesi olarak sunulmaz. Kapsamli yenilik dogrulanmadi.
