> Yayın hazırlığı notu (2026-09-27): Aşağıdaki belge özgün deneyin tarihsel kaydıdır. Eski yerel komutlar ve `outputs/` yolları bu küçük dağıtımın çalıştırma talimatı değildir. Güncel komutlar için [yeniden üretim](reproducibility.md), genişletilmiş kaynak taraması için [literatür denetimi](../paper/source/research_evidence.md) belgesine bakınız. Özet sonuçların dağıtımdaki konumu `results/` dizinidir. STOP_H2 değişmemiştir.

# CIFAR-100 residual P5 final raporu

Rapor zamani (UTC): 2026-09-23T06:25:39.162408+00:00

**Durum: COMPLETE; analiz: NEITHER_SCREEN_PASSED.**
Tamamlanan egitim: 25/25. Tam final degerlendirme: 25/25.

Tavsiye: **STOP_H2**. Bu protokolde ilerleme esigi desteklenmedi; esdegerlik veya etkinin yoklugu kanitlanmadi.

## Deney sorusu ve kapsam

Birincil H2, ortak sig kontrol noktasindan baslayan PROGRESSIVE_P5 ile ONE_SHOT_P5 arasindaki egitim-yolu farkidir.
DEEP_FROM_START_RANDOM, DEEP_FROM_START_ZERORES ve SHALLOW_CONTINUE aciklayici kollardir. Sig kolun nihai mimarisi derin kollarla ayni degildir.
Davranis farki, temsil geometrisi ve parametre esitligi farkli iddialardir; CKA mekanizma kaniti sayilmaz.

Kilitli seedler: [11, 22, 33, 44, 55]
Kilitli yontemler: PROGRESSIVE_P5, ONE_SHOT_P5, DEEP_FROM_START_RANDOM, DEEP_FROM_START_ZERORES, SHALLOW_CONTINUE

Manifest config_hash: `75cf381d6cdd8717090aec348f6bc8eeed4838da95fe8423a75761019faf4f29`

## Final davranis

Degerler tamamlanan final degerlendirmelerden gelir. Eksik seedler ortalamaya sifir olarak girmez.
CLEAN yamasiz, ALIGNED dogru ipuculu, INDEPENDENT bagimsiz ipuculu, WRONG yanlis ust-sinif ipuculu kosuldur.

| Kol | n CLEAN | CLEAN acc | ALIGNED acc | INDEPENDENT acc | WRONG acc | CLEAN CE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| PROGRESSIVE_P5 | 5 | 0.7149 | 0.8215 | 0.6985 | 0.6756 | 1.2269 |
| ONE_SHOT_P5 | 5 | 0.7144 | 0.8235 | 0.6992 | 0.6786 | 1.2089 |
| DEEP_FROM_START_RANDOM | 5 | 0.7187 | 0.8216 | 0.7047 | 0.6829 | 1.1619 |
| DEEP_FROM_START_ZERORES | 5 | 0.7142 | 0.8243 | 0.6996 | 0.6778 | 1.1940 |
| SHALLOW_CONTINUE | 5 | 0.6972 | 0.8207 | 0.6807 | 0.6535 | 1.2270 |

Her kolun dort kosuldaki cross-entropy/accuracy, S_true, G_wrong, G_clean, flip_rate ve wrong_superclass_attraction metrikleri CSV/JSON icindedir.
Dogru/yanlis sayilari evaluator tarafindan saglanmadiysa accuracy'den yuvarlanarak uretilmez.

### Eslesmis davranis ekranlari

Yon: PROGRESSIVE_P5 - ONE_SHOT_P5. Esik, mutlak eslesmis ortalamaya uygulanir; mutlak farklarin ortalamasi kullanilmaz.
En az 4/5 seed ortalama ile ayni isarette olmali. Sifir fark ayni-isaret sayisina katilmaz. Uc davranis ekranindan biri yeterlidir.

| Metrik | n | Ortalama fark | SD | Betimsel %95 t araligi | Ayni isaret | Marj | Gecti |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| S_true | 5 | 0.0007 | 0.0042 | [-0.0045, 0.0060] | 3/5 | 0.02 | False |
| G_wrong | 5 | 0.0009 | 0.0025 | [-0.0022, 0.0040] | 2/5 | 0.02 | False |
| wrong_superclass_attraction | 5 | -0.0016 | 0.0029 | [-0.0051, 0.0020] | 3/5 | 0.03 | False |

Clean accuracy eslesmis ortalama farki: 0.0005; |fark| >= 0.02 optimizasyon karistiricisi: False.
t araligi yalniz bes seed tamamlandiginda df=4 ile hesaplanir; bagimsiz ve yaklasik normal seed farklari varsayimina dayanan betimsel bir ozet olup bes seed belirsizligi zayif belirler.

## Birincil stage2 spatial CKA

Her goruntu bir satirdir; spatial flatten, GAP ile degistirilmez. D=1-CKA. Degenerate veya eksik CKA degeri YOK olarak kalir.

| Seed | P/O eslesmis CKA | D |
| --- | ---: | ---: |
| 11 | 0.9829 | 0.0171 |
| 22 | 0.9820 | 0.0180 |
| 33 | 0.9791 | 0.0209 |
| 44 | 0.9815 | 0.0185 |
| 55 | 0.9781 | 0.0219 |

Eslesmis D ortalamasi: 0.0193, n=5/5.
Simetrik within referansi: 0.0273. Eslesmis ortalama - referans: -0.0080.
Referansin ustundeki eslesmis seed: 0/5. Temsil ekrani: False.
Referans = (within-P ortalamasi + within-O ortalamasi)/2; tam kosuda her yontemde 10 farkli-seed cifti vardir.
Ekran: eslesmis D ortalamasi referanstan en az 0.02 buyuk ve en az 4/5 eslesmis D referanstan buyuk.
Within ciftleri ayni seedleri paylasir. 20 bagimsiz deney gibi t testi veya standart hata hesaplanmaz.
Kismi CKA referansi yalniz eslesmis CKA'si bulunan ortak seedlerden uretilir; eksik ciftler varsa ekran karari verilmez.
Diger endpoint/layout ciftleri, drift ve top-PC tanilari JSON'da ikincil olarak korunur.

## Egitim ve kaynak denetimi

| Kosu | Durum | Epoch | Tail baslangic | Kayitli wall sn | Kayitli CPU sn | Zorunlu buyume |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 11_PROGRESSIVE_P5 | COMPLETE | 128 | 48 | 13998.0631 | 665.9276 | 0 |
| 11_ONE_SHOT_P5 | COMPLETE | 128 | 48 | 14105.8298 | 560.4027 | 0 |
| 11_DEEP_FROM_START_RANDOM | COMPLETE | 128 | 48 | 14326.8957 | 548.1408 | 0 |
| 11_DEEP_FROM_START_ZERORES | COMPLETE | 128 | 48 | 13714.0060 | 521.1417 | 0 |
| 11_SHALLOW_CONTINUE | COMPLETE | 128 | 48 | 7756.3398 | 425.5814 | 0 |
| 22_PROGRESSIVE_P5 | COMPLETE | 143 | 63 | 13398.2773 | 571.6179 | 0 |
| 22_ONE_SHOT_P5 | COMPLETE | 143 | 63 | 14508.1591 | 574.5894 | 0 |
| 22_DEEP_FROM_START_RANDOM | COMPLETE | 143 | 63 | 16018.0349 | 591.3691 | 0 |
| 22_DEEP_FROM_START_ZERORES | COMPLETE | 143 | 63 | 14056.1405 | 587.2943 | 0 |
| 22_SHALLOW_CONTINUE | COMPLETE | 143 | 63 | 8880.3465 | 460.8550 | 0 |
| 33_PROGRESSIVE_P5 | COMPLETE | 129 | 49 | 13182.4767 | 624.3204 | 0 |
| 33_ONE_SHOT_P5 | COMPLETE | 129 | 49 | 13424.7686 | 640.7013 | 0 |
| 33_DEEP_FROM_START_RANDOM | COMPLETE | 129 | 49 | 13335.6886 | 608.5718 | 0 |
| 33_DEEP_FROM_START_ZERORES | COMPLETE | 129 | 49 | 13341.6293 | 590.7599 | 0 |
| 33_SHALLOW_CONTINUE | COMPLETE | 129 | 49 | 8208.3484 | 461.8942 | 0 |
| 44_PROGRESSIVE_P5 | COMPLETE | 138 | 58 | 11546.6874 | 579.9575 | 0 |
| 44_ONE_SHOT_P5 | COMPLETE | 138 | 58 | 13183.0728 | 666.2968 | 0 |
| 44_DEEP_FROM_START_RANDOM | COMPLETE | 138 | 58 | 16332.6234 | 1135.0679 | 0 |
| 44_DEEP_FROM_START_ZERORES | COMPLETE | 138 | 58 | 15576.1597 | 671.1849 | 0 |
| 44_SHALLOW_CONTINUE | COMPLETE | 138 | 58 | 8166.6250 | 528.4750 | 0 |
| 55_PROGRESSIVE_P5 | COMPLETE | 123 | 43 | 11876.5353 | 579.9782 | 0 |
| 55_ONE_SHOT_P5 | COMPLETE | 123 | 43 | 13648.2023 | 571.8965 | 0 |
| 55_DEEP_FROM_START_RANDOM | COMPLETE | 123 | 43 | 12810.1977 | 623.3753 | 0 |
| 55_DEEP_FROM_START_ZERORES | COMPLETE | 123 | 43 | 13853.2942 | 602.2031 | 0 |
| 55_SHALLOW_CONTINUE | COMPLETE | 123 | 43 | 7897.6031 | 466.2942 | 0 |

Kaynak toplamlari yalniz kayitli epochlarin gozlenen kisimlaridir; profile tahmini olculmus egitim suresi sayilmaz.
P5 eklenme zamanlari, forced_growth, son block_epochs, tail ve checkpoint bilgileri JSON'da bulunur.
Ayni ornek/epoch maruziyeti ayni FLOP veya ayni derinlikte maruziyet demek degildir. Bu farklar H2 mekanizma yorumunu sinirlar.

## Veri butunlugu ve eksikler

Indeks uyelikleri ayrik; kaynakta train/dev4 ve train/probe2 birebir piksel kopya cifti var. Teslim denetimindeki veri sinirlari bolumune bakiniz. Kayitli eksik kosu yok.

## Kaynaklar ve dosyalar

Sinirli birincil kaynak taramasi: [LITERATURE_NOTES_TR.md](LITERATURE_NOTES_TR.md).
[CKA yontemi](https://proceedings.mlr.press/v97/kornblith19a.html) ve [CKA sinirlari](https://arxiv.org/abs/2210.16156) birlikte dikkate alindi.
Onceki projelerin deney sonuclari buraya tasinmadi; bu modul eski proje kodu import etmez.

- outputs/final_summary.json: kaynak hashleri, eksikler, ham seed/cift degerleri, ekranlar ve karar.
- outputs/final_metrics.csv: kosu, eslesmis davranis ve temsil cifti satirlari; bos hucre olculmeyen degerdir.
- figures/final_*.png ve .pdf: gozlenen veriler; veri yoksa acikca belirtilir.
- final_review_bundle.zip: raporlar, bu analiz ve literatur, kaynak JSON'lar, CSV/JSON ozet ve figurlar.

## Model ailesi degisikligi ve tam protokol

Onceki sentetik deneyin tavan sorunu, ilk dogal-goruntu sig modelinin yetersizligi ve sabit-stem onarimindaki derin duz CNN optimizasyon sorunu tarihsel kanittir. Bu nedenle residual model ailesine gecildi. Onceki dosyalar kendi dizinlerinde korunur. Bu dalda performans temelli PRE_MAIN_STOP yoktur; dusuk dogruluklar da raporlanir.

Resmi CIFAR-100 fine-label gorevi: 100 sinif, 20 ust-sinif; ust-sinif basina 5 fine sinif. Resmi train icinden sinif basina 425 egitim, 50 development, 25 probe: toplam 42500/5000/2500. Test10000 goruntusu tum25 egitim tamamlanmadan acilmaz. Split/probe RNG ayri; uyelikler config/*_indices.json icinde hashli. Yama20 renkten biri, sol ust4x4; ana etiket daima fine siniftir. Train dogru ust-sinif ipucu olasiligi.90; yanlis durumda diger19 ID esit olasilikli. Bu yama tek basina fine etiketi tam belirlemez.

Augmentation sirasi: sifir padding4 ile RandomCrop32, yatay cevirme p=.5, sabit konumda yama, sonra normalizasyon. CLEAN yamasiz; ALIGNED dogru; INDEPENDENT tum20 ID uniform; WRONG=(coarse+1)%20. Son iki kosul genel OOD robustness degil, kontrollu ipucu degisimi olcer. Tam palette ve RGB normalizasyon sabitleri kilitli konfigurasyondadir.

Mimari: torchvision BasicBlock, sifirdan egitim; pretrained agirlik yok. Conv3x3 stride1 padding1 3->64 stem, BatchNorm/ReLU, ilk maxpool yok. Dört asama kanallari64/128/256/512; ilk bloklar ve gecisler bastan vardir. Baslangic[1,1,1,1], hedef[2,2,2,2]. Sadece ikinci bloklar stage1->stage2->stage3->stage4 sirasiyla eklenir. Eklenen dalin son BN gamma/beta degerleri0 oldugundan F(x)=0 ve nonnegative giriste ReLU(x+F(x))=x. Her eklemede sabit16 development goruntusu uzerinde logit ve mevcut temsil esitligi test edilir (atol=rtol=1e-5). Eski parametre ve momentum korunur; yeni parametreler bir kez kaydedilir.

SGD: batch128, momentum.9, Nesterov, weight_decay5e-4, float32. BatchNorm/bias dahil aktif parametrelere ayni weight decay; son minibatch4 ornek, drop_last yok. Ilk5 epoch LR.01->.1 lineer, sonra buyume boyunca.1 sabit. Epoch5 clean-dev CE monitorunu baslatir; sonraki epochlarda en az1e-4 iyilesme olmadan5 epoch P5 olayi uretir. Her olayda bir blok; yerel best post-insertion temiz development kaybina, patience0'a sifirlanir. Son eklemeden50 epoch icinde P5 yoksa siradaki blok zorunlu eklenir. Ilk50 cap'in baslangici epoch0; natural ve cap ayni anda ise natural onceliklidir.

Ilk olayda tek bir ortak checkpoint kaydedilir. P bir blok, O ayni checkpointten dort blok ekler. S ayni checkpointten sig kalir. DR normal rastgele derin; DZ eklenebilir bloklari sifir residual ile bastan derin kontroludur. DR/DZ dahil ortak ilk bloklar/stem/head seed icinde ayni baslar. P hedefe ulastigi g epochundan sonra o seed'in tum kollari ayni80 epoch cosine.1->1e-5 kuyrugu alir. Son checkpoint g+80; test ile checkpoint secimi veya seed onarimi yoktur.

Order/augmentation/cue icin PCG64 SeedSequence namespace'leri ve seed+global epoch bagimsizdir; ayni seed/karsilastirma kollarinin her epoch plan hash'i esittir. Init/eklenecek blok/probe RNG bagimsizdir. Checkpoint tum epoch indekslerini, crop/flip/cue atamalarini ve tamamlanan minibatch imlecini, agirliklari, BN ve optimizer durumunu saklar. Donanimlar arasinda bitwise esitlik iddia edilmez.

## Gercek calistirma ve teknik testler

Backend: mps; PyTorch 2.14.0; torchvision 0.29.0; Python 3.12.13 (main, Mar  3 2026, 12:39:30) [Clang 17.0.0 (clang-1700.6.3.2)].
Donanim bilgisi (olculen):
```text
Hardware:

    Hardware Overview:

      Model Name: MacBook Air
      Model Identifier: Mac16,12
      Model Number: MC654TU/A
      Chip: Apple M4
      Total Number of Cores: 10 (4 Performance and 6 Efficiency)
      Memory: 24 GB
      System Firmware Version: 18000.161.10
      OS Loader Version: 18000.161.10
      Activation Lock Status: Disabled
```

Kilit zamani: 2026-09-13T14:52:03.753801+00:00; canonical config hash: 75cf381d6cdd8717090aec348f6bc8eeed4838da95fe8423a75761019faf4f29.
Teknik testler gecti: True. Veri ciftlerinde yama disi maksimum fark: 0.0. Kaynak veri icindeki birebir piksel kopya sayisi: 14; ayrintili indeksler audit dosyasinda.
Accelerator save/resume sonrasi maksimum parametre farki: 0.00000. CPU kesintili/kesintisiz egitim agirlik/momentum/veri sirasi teknik testi unit_tests.txt icindedir.
Kayitli fiziksel egitim/development segmentleri: wall 84.39056 saat; process CPU 3.90975 saat. Prefix bu fiziksel toplamda bir kez sayilir. Bu sayilar GPU utilization-time degildir. Checkpoint disindaki kurulum/profil/probe ve kapsayici script sureleri ayri ledger satirlaridir, birbirine eklenmez.
Tamamlanmis script cagri sureleri: {"completed_invocation_wall_seconds": 307023.92181258404, "completed_invocation_cpu_seconds": 15665.405109, "note": "Inclusive completed script invocations; setup/download external commands and final report export excluded"}.

## Her seed'in buyume zamanlari

| Seed | stage1 | stage2 | stage3 | stage4 | Ortak kuyruk baslangici |
| --- | --- | --- | --- | --- | --- |
| 11 | 23 (P5) | 28 (P5) | 34 (P5) | 48 (P5) | 48 |
| 22 | 31 (P5) | 40 (P5) | 49 (P5) | 63 (P5) | 63 |
| 33 | 17 (P5) | 25 (P5) | 40 (P5) | 49 (P5) | 49 |
| 44 | 30 (P5) | 39 (P5) | 52 (P5) | 58 (P5) | 58 |
| 55 | 11 (P5) | 21 (P5) | 33 (P5) | 43 (P5) | 43 |

## Tum seed/kol final olcumleri

Dogruluklar0..1, CE natural-log nats. P=PROGRESSIVE, O=ONE_SHOT, DR=derin random, DZ=derin zerores, S=sig kontrol. Her hucre accuracy / CE. NOT_RUN sonuc uretilmedigini belirtir.

| Seed | Kol | CLEAN acc/CE | ALIGNED acc/CE | INDEPENDENT acc/CE | WRONG acc/CE |
| --- | --- | --- | --- | --- | --- |
| 11 | P | 0.71150 / 1.23592 | 0.81750 / 0.72725 | 0.69620 / 1.30905 | 0.67440 / 1.43217 |
| 11 | O | 0.71430 / 1.20818 | 0.82520 / 0.71351 | 0.70220 / 1.27975 | 0.68120 / 1.39688 |
| 11 | DR | 0.71990 / 1.15593 | 0.81970 / 0.68217 | 0.70670 / 1.22066 | 0.68150 / 1.32787 |
| 11 | DZ | 0.71110 / 1.21809 | 0.81940 / 0.72206 | 0.69700 / 1.28905 | 0.67300 / 1.39423 |
| 11 | S | 0.69910 / 1.22345 | 0.82130 / 0.65188 | 0.68210 / 1.30965 | 0.65090 / 1.44453 |
| 22 | P | 0.71560 / 1.21277 | 0.82660 / 0.71306 | 0.69840 / 1.29582 | 0.67900 / 1.40639 |
| 22 | O | 0.71270 / 1.19896 | 0.82380 / 0.69338 | 0.69790 / 1.28007 | 0.67550 / 1.38734 |
| 22 | DR | 0.71760 / 1.17041 | 0.81950 / 0.68423 | 0.70640 / 1.23847 | 0.68520 / 1.32538 |
| 22 | DZ | 0.71590 / 1.18318 | 0.82800 / 0.68790 | 0.70440 / 1.26055 | 0.68060 / 1.35949 |
| 22 | S | 0.69620 / 1.22768 | 0.82390 / 0.65747 | 0.68280 / 1.31629 | 0.65610 / 1.43451 |
| 33 | P | 0.71560 / 1.23723 | 0.82170 / 0.73313 | 0.70080 / 1.30942 | 0.67740 / 1.41962 |
| 33 | O | 0.71540 / 1.20668 | 0.82290 / 0.70936 | 0.69950 / 1.28430 | 0.68120 / 1.39330 |
| 33 | DR | 0.71940 / 1.15656 | 0.82440 / 0.67665 | 0.70550 / 1.22668 | 0.68150 / 1.33522 |
| 33 | DZ | 0.71650 / 1.19888 | 0.82320 / 0.70464 | 0.70170 / 1.26845 | 0.68050 / 1.38215 |
| 33 | S | 0.70010 / 1.22182 | 0.81960 / 0.64947 | 0.68040 / 1.30704 | 0.65340 / 1.42732 |
| 44 | P | 0.71490 / 1.22223 | 0.81880 / 0.71670 | 0.70020 / 1.30666 | 0.67360 / 1.41891 |
| 44 | O | 0.71540 / 1.22463 | 0.81960 / 0.72593 | 0.69970 / 1.29152 | 0.67890 / 1.41168 |
| 44 | DR | 0.71810 / 1.16474 | 0.82350 / 0.68282 | 0.70180 / 1.24132 | 0.68160 / 1.33076 |
| 44 | DZ | 0.71920 / 1.16271 | 0.83050 / 0.67488 | 0.70340 / 1.23294 | 0.68180 / 1.33930 |
| 44 | S | 0.69540 / 1.23248 | 0.81820 / 0.66314 | 0.67800 / 1.32192 | 0.65150 / 1.43699 |
| 55 | P | 0.71710 / 1.22651 | 0.82270 / 0.72621 | 0.69710 / 1.30357 | 0.67380 / 1.40727 |
| 55 | O | 0.71430 / 1.20592 | 0.82600 / 0.70685 | 0.69690 / 1.27950 | 0.67620 / 1.39448 |
| 55 | DR | 0.71830 / 1.16205 | 0.82090 / 0.68313 | 0.70290 / 1.23645 | 0.68490 / 1.33427 |
| 55 | DZ | 0.70840 / 1.20711 | 0.82060 / 0.70073 | 0.69170 / 1.27817 | 0.67290 / 1.38202 |
| 55 | S | 0.69500 / 1.22932 | 0.82060 / 0.64205 | 0.68000 / 1.31970 | 0.65580 / 1.43219 |

G_wrong=acc(ALIGNED)-acc(WRONG); G_clean=acc(CLEAN)-acc(WRONG); S_true=mean|p_true(ALIGNED)-p_true(WRONG)|. Attraction, yanlis ipucunun ust-sinifina dusen WRONG fine tahmin oranidir. Dusuk S veya G tek basina daha iyi model demek degildir.

| Seed | Kol | S_true | G_wrong | G_clean | Flip | Attraction |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | P | 0.16125 | 0.14310 | 0.03710 | 0.21270 | 0.09680 |
| 11 | O | 0.15872 | 0.14400 | 0.03310 | 0.21070 | 0.09460 |
| 11 | DR | 0.15477 | 0.13820 | 0.03840 | 0.20690 | 0.08920 |
| 11 | DZ | 0.16238 | 0.14640 | 0.03810 | 0.21710 | 0.09970 |
| 11 | S | 0.18088 | 0.17040 | 0.04820 | 0.24600 | 0.12150 |
| 22 | P | 0.16635 | 0.14760 | 0.03660 | 0.21210 | 0.09620 |
| 22 | O | 0.16586 | 0.14830 | 0.03720 | 0.21050 | 0.09900 |
| 22 | DR | 0.15277 | 0.13430 | 0.03240 | 0.20080 | 0.08520 |
| 22 | DZ | 0.16622 | 0.14740 | 0.03530 | 0.21440 | 0.09780 |
| 22 | S | 0.17962 | 0.16780 | 0.04010 | 0.24100 | 0.11440 |
| 33 | P | 0.15997 | 0.14430 | 0.03820 | 0.21000 | 0.09460 |
| 33 | O | 0.16287 | 0.14170 | 0.03420 | 0.21180 | 0.09710 |
| 33 | DR | 0.15750 | 0.14290 | 0.03790 | 0.20890 | 0.09420 |
| 33 | DZ | 0.16154 | 0.14270 | 0.03600 | 0.21020 | 0.09370 |
| 33 | S | 0.17873 | 0.16620 | 0.04670 | 0.24070 | 0.11900 |
| 44 | P | 0.16474 | 0.14520 | 0.04130 | 0.21510 | 0.09890 |
| 44 | O | 0.15786 | 0.14070 | 0.03650 | 0.20990 | 0.09850 |
| 44 | DR | 0.15594 | 0.14190 | 0.03650 | 0.21070 | 0.08950 |
| 44 | DZ | 0.16407 | 0.14870 | 0.03740 | 0.21170 | 0.09490 |
| 44 | S | 0.17811 | 0.16670 | 0.04390 | 0.24020 | 0.11380 |
| 55 | P | 0.16089 | 0.14890 | 0.04330 | 0.21120 | 0.09510 |
| 55 | O | 0.16429 | 0.14980 | 0.03810 | 0.21460 | 0.10020 |
| 55 | DR | 0.15639 | 0.13600 | 0.03340 | 0.20240 | 0.09020 |
| 55 | DZ | 0.16407 | 0.14770 | 0.03550 | 0.21610 | 0.09210 |
| 55 | S | 0.18103 | 0.16480 | 0.03920 | 0.24160 | 0.11610 |

## Bes eslesmis H2 farki

| Seed | Clean accuracy | S_true | G_wrong | G_clean | Flip | Attraction |
| --- | --- | --- | --- | --- | --- | --- |
| 11 | -0.00280 | 0.00253 | -0.00090 | 0.00400 | 0.00200 | 0.00220 |
| 22 | 0.00290 | 0.00049 | -0.00070 | -0.00060 | 0.00160 | -0.00280 |
| 33 | 0.00020 | -0.00290 | 0.00260 | 0.00400 | -0.00180 | -0.00250 |
| 44 | -0.00050 | 0.00688 | 0.00450 | 0.00480 | 0.00520 | 0.00040 |
| 55 | 0.00280 | -0.00340 | -0.00090 | 0.00520 | -0.00340 | -0.00510 |

| H2 endpoint farki | Ortalama | SD | Min | Max | Betimsel %95 CI |
| --- | --- | --- | --- | --- | --- |
| S_true | 0.00072 | 0.00422 | -0.00340 | 0.00688 | [-0.00452568849861347, 0.005964745538899155] |
| G_wrong | 0.00092 | 0.00249 | -0.00090 | 0.00450 | [-0.002177198871909359, 0.0040171988719093785] |
| wrong_superclass_attraction | -0.00156 | 0.00287 | -0.00510 | 0.00220 | [-0.005122731935657851, 0.0020027319356578444] |
| G_clean | 0.00348 | 0.00234 | -0.00060 | 0.00520 | [0.0005754615273970798, 0.0063845384726028635] |
| flip_rate | 0.00072 | 0.00338 | -0.00340 | 0.00520 | [-0.003481890771516298, 0.004921890771516306] |
| clean_accuracy | 0.00052 | 0.00240 | -0.00280 | 0.00290 | [-0.0024592174546169973, 0.003499217454616927] |
| CLEAN_accuracy | 0.00052 | 0.00240 | -0.00280 | 0.00290 | [-0.0024592174546169973, 0.003499217454616927] |
| CLEAN_cross_entropy | 0.01805 | 0.01316 | -0.00240 | 0.03054 | [0.001717120653717083, 0.034392182800893505] |
| ALIGNED_accuracy | -0.00204 | 0.00385 | -0.00770 | 0.00280 | [-0.006820487019936942, 0.002740487019936947] |
| ALIGNED_cross_entropy | 0.01346 | 0.01318 | -0.00923 | 0.02377 | [-0.0028967795989859445, 0.029825890653458607] |
| INDEPENDENT_accuracy | -0.00070 | 0.00299 | -0.00600 | 0.00130 | [-0.004413592632246329, 0.003013592632246394] |
| INDEPENDENT_cross_entropy | 0.02188 | 0.00620 | 0.01514 | 0.02930 | [0.01418482683472825, 0.029569880168982286] |
| WRONG_accuracy | -0.00296 | 0.00397 | -0.00680 | 0.00350 | [-0.007886606060308282, 0.001966606060308268] |
| WRONG_cross_entropy | 0.02014 | 0.01106 | 0.00724 | 0.03529 | [0.006404772898752223, 0.033869728103436636] |

## Optimizasyon, kalicilik ve alternatifler

Kayip/dogruluk her epoch; gradient, parametre ve update L2 normlari epoch1 ve her5 epoch'un ilk minibatch'inde blok bazinda kaydedilir. Aktivasyon ortalama/std/sifir fraksiyonu ve residual dal normu sabit temiz development batch'inde eval modunda olculur. Bircok ReLU aktivasyonunun sifir olmasi tek basina agin bozulmasi degildir; kayip egimi, update ve dal tanilariyla birlikte okunmalidir. Sans duzeyi seedler saklanir.

Spatial CKA'nin gozlemleri goruntulerdir, piksel satirlari degil. Tum2500 CLEAN probe ornegi kullanilir; stage2 birincil, GAP duyarlilik analizi ikincildir. CPU float64 Gram, merkezlenmis biased linear estimator; sifir varyans tanimsizdir. Top-PC50 adimli power iteration yaklasimidir, hata residuali kayitlidir. Paylasilan agirliklar ayni-seed CKA'yi yukseltebilir; across-seed referanslari bagimli ciftlerden olusur.

Ortak80 epoch kuyrugu gecmisteki farkli toplam FLOP, blok yasi, BatchNorm istatistikleri, momentum ve full-depth maruziyetini silmez. P/O ayni veri epochlarini gorur ama ara mimari ve efektif derinlikleri farklidir. Baslangic farki DZ referansiyla ele alinir; H1 yorumu O-DZ kontrastina dayanir, H2 yerine gecmez. S kolu eklenen bloklar olmadan ortak temsil drift'ini gosterir. Kosullu validation-adaptive zamanlar, seed sayisi ve yapay renge ozgulluk genellemeyi sinirlar.

Development common-tail-start/final cue olcumleri outputs/development_behavior.json icinde kuyruk ici fonksiyonel kalicilik tanisidir; resmi test yalniz son checkpointte kullanilir. Temsil drift'i ortak ilk plateau, eklemeler, hedef derinlik ve kuyruk sonunda degerlendirilir. Bu sure icinde korunan fark geri donulemezlik veya upstream-temsil mekanizmasi kaniti degildir. Parametre cosine, CKA ve cue davranisi farkli sorular sorar.

## En yakin onceki calismalar

[ResNet](https://arxiv.org/abs/1512.03385) ve [torchvision BasicBlock kaynak kodu](https://docs.pytorch.org/vision/stable/_modules/torchvision/models/resnet.html) mimari referanstir. [Net2Net](https://arxiv.org/abs/1511.05641) fonksiyon koruyan derinlestirme; [Gradual DropIn](https://arxiv.org/abs/1511.06951) kademeli CNN derinligi; [AutoGrow](https://arxiv.org/abs/1906.02909) ResNet/CIFAR dahil derinlik arama ve buyume icin yakin onculdur. Son iki kaynak burada abstract duzeyinde kontrol edilmistir.

[MIDAS](https://arxiv.org/abs/2409.19044) ve [depth-grown Transformer analizi](https://arxiv.org/abs/2512.08819) buyume kaynakli inductive bias icin komsu dil-modeli onculudur (bu dalda abstract okundu). Dolayisiyla katman ekleme, progressive CNN, CKA veya genel egitim-gecmisi bias'i yeni olarak sunulamaz. Dar soru ayni shallow checkpointten residual P5 tek-tek/toptan buyumenin kontrollu ust-sinif ipucu davranisi ve geometriyi kalici bicimde ayirip ayirmadigidir. Sinirli tarama bu kombinasyonun kapsamli yeniligini dogrulamaz.

## Tek oncelikli sonraki adim

Mevcut H2 yonune yeni mimari/veri onarimi yatirimi yapmayin; bu protokoldeki tamamlanmis olumsuz kaniti arsivleyin. Bu karar tum mimari-gecmisi sorulari icin evrensel bir yokluk teoremi degildir.

Arsivlenmis kesinti-kurtarma komutu (deney tamamlandi; simdi calistirmak gerekmiyor):
```bash
.venv/bin/python run_final.py --run-all --device mps
```

Aktif surec varsa ikinci kopya process lock nedeniyle baslamaz. Durum: `.venv/bin/python run_final.py --status`. Oturum kesilirse `checkpoints/<seed>_<method>/latest.pt` tamamlanan minibatch'ten devam eder.

## Teslim denetimi ve kayitli sonuclarin yorumu

Teslim eki UTC 2026-09-23T07:35:34.687680+00:00. Tum final sonuclar goruldukten sonra yalniz raporlama/denetim eklendi. Kilitli config, egitim/analiz kaynak kodu, seedler, esikler ve karar degismedi. Otomatik raporun ilk hali outputs/automatic_report_archive/ altinda saklandi.

Tum25 kosunun100 tahmin arsivi logitslerden bagimsiz yeniden hesaplandi; maksimum metrik farki 0. 110 checkpoint/snapshot SHA256 dogrulandi. Birincil P/O ve within-P/O toplam25 stage2 Gram cifti yeniden merkezlenerek hesaplandi; maksimum CKA farki 1.89e-15. Teknik testlerin tamami yeniden gecti (outputs/delivery_unit_tests.txt).

### Geometri: seed kontrolleri ve GAP duyarliligi

Asagida D=1-CKA ortalamalari vardir. DR/DZ kontrolleri her biri10 bagimli seed cifti; P/O eslesmis5 seed. Ikincil endpointlerden yeni karar esigi turetilmedi.

| Endpoint/layout | P/O D | Within P | Within O | Within DR | Within DZ |
| --- | ---: | ---: | ---: | ---: | ---: |
| stem/spatial | 0.00578 | 0.00657 | 0.01056 | 0.00660 | 0.00910 |
| stage1/spatial | 0.00628 | 0.01390 | 0.01346 | 0.01099 | 0.01283 |
| stage2/spatial | 0.01929 | 0.02849 | 0.02602 | 0.02212 | 0.02519 |
| stage3/spatial | 0.09497 | 0.11435 | 0.10767 | 0.06633 | 0.10200 |
| stage4/spatial | 0.17707 | 0.21082 | 0.20583 | 0.24261 | 0.20117 |
| stage2/gap | 0.02002 | 0.03586 | 0.03052 | 0.02375 | 0.02855 |
| gap/gap | 0.17584 | 0.20889 | 0.20564 | 0.24061 | 0.20229 |

![Birincil CKA ve seed kontrolleri](figures/final_delivery_cka.png)
Sekil: sifirdan baslayan genisletilmis D ekseni; esik kaynak ayirma marjidir, anlamlilik testi degildir.

### Kuyruk boyunca davranis ve temsil

Development uzerindeki P-O farklari; her hucre bes seed ortalamasi. Bunlar tanisal olcumlerdir, test sonucunun yerine kullanilmaz.

| Zaman | Delta S_true | Delta G_wrong | Delta attraction |
| --- | ---: | ---: | ---: |
| common_tail_start | -0.02879 | -0.03100 | -0.03768 |
| final_tail | 0.00050 | 0.00248 | -0.00184 |

![Ortak checkpointten temsil degisimi](figures/final_delivery_drift.png)
Sekil: tum seedler ayri etiketli; SHALLOW_CONTINUE ek derinlik olmadan da drift gosterebilir. Sifir insertion farki mimarinin beklenen ozelligidir, yeni bir bulgu degildir.

Son testte temiz dogruluklar birbirine yakin, cue farklari kucuk ve birincil isaret tutarliligi saglanmiyor. Spatial stage2 paired D, seed referansinin altinda. Bu birlikte STOP_H2 kararini destekler. Bununla birlikte tum metrikler tam esit degildir: G_clean ve cross-entropy icin yukaridaki ham farklar korunmustur; bunlar yeni post-hoc devam esiklerine donusturulmedi. Gecici optimizasyon farki olmasi finalde anlamli cue/temsil ayrismasi oldugunu gostermez.

### Hesaplama ve maruziyet

| Seed | P blok-epoch | O blok-epoch | P tam derinlik epoch | O tam derinlik epoch |
| --- | ---: | ---: | ---: | ---: |
| 11 | 891 | 932 | 80 | 105 |
| 22 | 961 | 1020 | 80 | 112 |
| 33 | 901 | 964 | 80 | 112 |
| 44 | 925 | 984 | 80 | 108 |
| 55 | 876 | 940 | 80 | 112 |

Blok-epoch FLOP degildir; kanal/spatial boyutlari asamaya gore farklidir. Her yontemin mantiksal egitim gecmisinde prefix bulunur; fiziksel ledger ortak prefix'i yalniz bir kez sayar. Yontem sure tablosu ile fiziksel toplam bu nedenle dogrudan toplanmaz.
Egitim+ara development: 84.391 saat; kapsayici tamamlanmis script cagrilari: 85.284 saat. Bu ikisi toplanmaz. CPU process zamani manifestte ayri; MPS GPU utilization-time olculmedi. Uyku/duraklama nedeniyle takvim suresi farkli olabilir.

### Veri ve yorum sinirlari

Indeks uyelikleri ayrik olsa da resmi train kaynaginda ayni pikselleri tasiyan goruntuler var: {'train/train': 8, 'train/dev': 4, 'train/probe': 2}. Ozellikle train/dev4 ve train/probe2 cift vardir; dolayisiyla piksel duzeyinde tamamen sizintisiz denmemelidir. Bunlar ana kosudan once audit dosyasinda kayitliydi; splitler sonuclara gore degistirilmedi. Test/train piksel kopyasi taramasi bu teslim denetiminde yapilmadi; tam kopyasizlik iddiasi yoktur.

En guclu alternatif aciklama, ortak baslangicin paired temsilleri yakinlastirmasi ve80 epoch ortak kuyrugun erken farklari azaltmasidir. Calisma bu uzunluk sonunda ayristirici bir sinyal bulamadi; tum olasi egitim gecmisi etkilerinin yoklugunu ispatlamaz. Eksik kontrol compute/full-depth maruziyet eslemesidir; negatif taramayi kurtarmak icin yeni deney acilmayacak. Tek oncelikli eylem bu STOP_H2 paketini bagimsiz inceleme icin arsivlemektir.

Tum egitim ve analiz tamamlandi; resume gerekmez. Teslim raporunu kayitlardan yeniden dogrulama/uretme: `.venv/bin/python tools/final_delivery.py`. Bu komut ana deney egitimi veya final model evaluator'u calistirmaz; kisa CPU dogruluk testlerini tekrarlar.
