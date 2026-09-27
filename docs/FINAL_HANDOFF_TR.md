> Yayın hazırlığı notu (2026-09-27): Aşağıdaki belge özgün deneyin tarihsel kaydıdır. Eski yerel komutlar ve `outputs/` yolları bu küçük dağıtımın çalıştırma talimatı değildir. Güncel komutlar için [yeniden üretim](reproducibility.md), genişletilmiş kaynak taraması için [literatür denetimi](../paper/source/research_evidence.md) belgesine bakınız. Özet sonuçların dağıtımdaki konumu `results/` dizinidir. STOP_H2 değişmemiştir.

# CIFAR-100 residual P5: nihai devir

**Karar: STOP_H2.** Bes seed x bes kolun25 egitimi ve25 final degerlendirmesi tamamlandi. Resmi test tum egitim bittikten sonra acildi. Onceki sentetik/Stage2 sonuclari degistirilmedi.

En guclu bulgu: ortak shallow checkpointten gelen PROGRESSIVE_P5 ve ONE_SHOT_P5,80 epoch ortak kuyruk sonunda yakin sonuclara ulasti. Ortalama CLEAN test dogrulugu %71.494 ve %71.442; fark +0.052 yuzde puan. P-O farklari S_true=+0.000720, G_wrong=+0.000920, yanlis-ust-sinif cekimi=-0.001560. Isaret tutarliligi sirasiyla3/5,2/5,3/5; kilitli4/5 geregi saglanmadi. Marjlar0.02,0.02,0.03 idi. Stage2 spatial D=0.019294; simetrik seed referansi0.027253; fark-0.007959, gerekli arti0.02 degil. Hicbir paired seed referansin ustunde degil.

Bu, mevcut H2'ye ek yatirim yapmama kararidir; istatistiksel esdegerlik veya her turlu history etkisinin yoklugu kaniti degildir. G_clean ve loss farklari raporda korunur, post-hoc basariya donusturulmez. H1/E2E kontrastlari H2 yerine gecmez.

En guclu alternatif aciklama: ortak agirlik baslangici paired CKA'yi yakinlastirabilir; uzun ortak kuyruk erken optimizasyon farklarini azaltabilir. Kanit yalniz bu mimari, veri, yapay ust-sinif yamasi ve egitim protokolu icindir; mekanizma/yenilik iddiasi yoktur.

Eksik kontrol: compute ve full-depth maruziyet eslemesi. P/O ayni global epochlari fakat farkli blok yaslarini gorur. Bu negatif sonucu kurtarmak icin compute-matched veya Waterbirds deneyi acilmayacak. Kaynak verinin4 train/dev ve2 train/probe piksel kopya cifti acik sinirdir; indeksler ayriktir.

Tek oncelikli sonraki eylem: mevcut sonucu ve inceleme paketini bagimsiz denetim icin arsivlemek; yeni mimari/veri onarimi baslatmamak.

Apple M4,24GB, MPS/float32. Fiziksel egitim+development 84.391 saat; kapsayici script 85.284 saat; sureler toplanmaz.100 tahmin arsivi ve25 birincil Gram cifti yeniden hesaplandi; checkpoint hashleri ve teknik testler dogrulandi.

Dosyalar: FINAL_REPORT_TR.md; outputs/final_summary.json; outputs/final_delivery_audit.json; final_review_bundle.zip. Kaynak proje kokunde, checkpointler checkpoints/ altinda. Eksik kosu yok; resume gerekmiyor. Rapor/denetim tekrar uretimi: `.venv/bin/python tools/final_delivery.py`.
