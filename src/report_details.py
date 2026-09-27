"""Self-contained Turkish method details and raw-seed tables for the report."""
import json
from pathlib import Path

import numpy as np


def fmt(value):
    return "NOT_RUN" if value is None else f"{value:.5f}" if isinstance(value, (float, int)) else str(value)


def extra_figures(root, summary, representations):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    files = []
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    for row in summary["runs"]:
        h = row["history"]
        if not h:
            continue
        axes[0].step([e["epoch"] for e in h], [sum(e["architecture"]) for e in h], where="post", linewidth=.8,
                     label=row["run_id"])
        axes[1].plot([e["epoch"] for e in h], [e["lr"] for e in h], linewidth=.8)
    axes[0].set(xlabel="Global epoch", ylabel="Active BasicBlocks", title="Base4 to target8 blocks")
    axes[1].set(xlabel="Global epoch", ylabel="Learning rate", title="Global schedule; no insertion restart")
    fig.tight_layout()
    path = "figures/depth_and_lr.png"
    fig.savefig(root / path, dpi=150)
    files.append(path)
    plt.close(fig)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    for row in summary["runs"]:
        if row["method"] not in ("PROGRESSIVE_P5", "ONE_SHOT_P5"):
            continue
        for group in ("stem", "stage2.block0", "stage2.block1"):
            points = [(e["epoch"], (e.get("diagnostics") or {}).get("parameters", {}).get(group)) for e in row["history"]]
            points = [(epoch, p) for epoch, p in points if p]
            for ax, metric in zip(axes, ("gradient_l2", "parameter_l2", "update_l2")):
                if points:
                    ax.plot([p[0] for p in points], [p[1][metric] for p in points], linewidth=.7)
                ax.set(xlabel="Global epoch", ylabel=metric, title=f"Sparse fixed first-batch {metric}")
    fig.tight_layout()
    path = "figures/optimization_norms.png"
    fig.savefig(root / path, dpi=150)
    files.append(path)
    plt.close(fig)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    for row in summary["runs"]:
        drift = [d for d in representations.get("drift", []) if d.get("run_id") == row["run_id"]
                 and d["endpoint"] == "stage2" and d["layout"] == "spatial" and d["D"] is not None]
        if drift:
            drift.sort(key=lambda d: d["epoch"])
            axes[0].plot([d["epoch"] for d in drift], [d["D"] for d in drift], ".-", linewidth=.7)
        zero = [(e["epoch"], (e.get("diagnostics") or {}).get("activations", {}).get("activations/stage2", {}).get("zero_fraction")) for e in row["history"]]
        zero = [(e, v) for e, v in zero if v is not None]
        if zero:
            axes[1].plot(*zip(*zero), linewidth=.7)
    axes[0].set(xlabel="Global epoch", ylabel="D from shared checkpoint", title="CLEAN stage2 spatial representation drift")
    axes[1].set(xlabel="Global epoch", ylabel="Zero fraction", title="Stage2 eval activations; fixed clean batch")
    fig.tight_layout()
    path = "figures/drift_and_activation.png"
    fig.savefig(root / path, dpi=150)
    files.append(path)
    plt.close(fig)
    return files


def supplement_report(root, summary, cfg, manifest, representations):
    path = root / "FINAL_REPORT_TR.md"
    text = path.read_text()
    env = manifest.get("environment", {})
    audit_path = root / "outputs/data_audit.json"
    audit = json.loads(audit_path.read_text()) if audit_path.exists() else {}
    tests_path = root / "outputs/technical_tests.json"
    tests = json.loads(tests_path.read_text()) if tests_path.exists() else {}
    ledger_path = root / "outputs/budget_ledger.jsonl"
    records = [json.loads(line) for line in ledger_path.read_text().splitlines()] if ledger_path.exists() else []
    observed_training = sum(r["wall_seconds"] for r in records if r["event"] == "training_segment")
    observed_cpu = sum(r["cpu_process_seconds"] for r in records if r["event"] == "training_segment")
    methods = {"PROGRESSIVE_P5": "P", "ONE_SHOT_P5": "O", "DEEP_FROM_START_RANDOM": "DR",
               "DEEP_FROM_START_ZERORES": "DZ", "SHALLOW_CONTINUE": "S"}
    details = ["## Model ailesi degisikligi ve tam protokol", "",
       "Onceki sentetik deneyin tavan sorunu, ilk dogal-goruntu sig modelinin yetersizligi ve sabit-stem onarimindaki derin duz CNN optimizasyon sorunu tarihsel kanittir. Bu nedenle residual model ailesine gecildi. Onceki dosyalar kendi dizinlerinde korunur. Bu dalda performans temelli PRE_MAIN_STOP yoktur; dusuk dogruluklar da raporlanir.", "",
       "Resmi CIFAR-100 fine-label gorevi: 100 sinif, 20 ust-sinif; ust-sinif basina 5 fine sinif. Resmi train icinden sinif basina 425 egitim, 50 development, 25 probe: toplam 42500/5000/2500. Test10000 goruntusu tum25 egitim tamamlanmadan acilmaz. Split/probe RNG ayri; uyelikler config/*_indices.json icinde hashli. Yama20 renkten biri, sol ust4x4; ana etiket daima fine siniftir. Train dogru ust-sinif ipucu olasiligi.90; yanlis durumda diger19 ID esit olasilikli. Bu yama tek basina fine etiketi tam belirlemez.", "",
       "Augmentation sirasi: sifir padding4 ile RandomCrop32, yatay cevirme p=.5, sabit konumda yama, sonra normalizasyon. CLEAN yamasiz; ALIGNED dogru; INDEPENDENT tum20 ID uniform; WRONG=(coarse+1)%20. Son iki kosul genel OOD robustness degil, kontrollu ipucu degisimi olcer. Tam palette ve RGB normalizasyon sabitleri kilitli konfigurasyondadir.", "",
       "Mimari: torchvision BasicBlock, sifirdan egitim; pretrained agirlik yok. Conv3x3 stride1 padding1 3->64 stem, BatchNorm/ReLU, ilk maxpool yok. Dört asama kanallari64/128/256/512; ilk bloklar ve gecisler bastan vardir. Baslangic[1,1,1,1], hedef[2,2,2,2]. Sadece ikinci bloklar stage1->stage2->stage3->stage4 sirasiyla eklenir. Eklenen dalin son BN gamma/beta degerleri0 oldugundan F(x)=0 ve nonnegative giriste ReLU(x+F(x))=x. Her eklemede sabit16 development goruntusu uzerinde logit ve mevcut temsil esitligi test edilir (atol=rtol=1e-5). Eski parametre ve momentum korunur; yeni parametreler bir kez kaydedilir.", "",
       "SGD: batch128, momentum.9, Nesterov, weight_decay5e-4, float32. BatchNorm/bias dahil aktif parametrelere ayni weight decay; son minibatch4 ornek, drop_last yok. Ilk5 epoch LR.01->.1 lineer, sonra buyume boyunca.1 sabit. Epoch5 clean-dev CE monitorunu baslatir; sonraki epochlarda en az1e-4 iyilesme olmadan5 epoch P5 olayi uretir. Her olayda bir blok; yerel best post-insertion temiz development kaybina, patience0'a sifirlanir. Son eklemeden50 epoch icinde P5 yoksa siradaki blok zorunlu eklenir. Ilk50 cap'in baslangici epoch0; natural ve cap ayni anda ise natural onceliklidir.", "",
       "Ilk olayda tek bir ortak checkpoint kaydedilir. P bir blok, O ayni checkpointten dort blok ekler. S ayni checkpointten sig kalir. DR normal rastgele derin; DZ eklenebilir bloklari sifir residual ile bastan derin kontroludur. DR/DZ dahil ortak ilk bloklar/stem/head seed icinde ayni baslar. P hedefe ulastigi g epochundan sonra o seed'in tum kollari ayni80 epoch cosine.1->1e-5 kuyrugu alir. Son checkpoint g+80; test ile checkpoint secimi veya seed onarimi yoktur.", "",
       "Order/augmentation/cue icin PCG64 SeedSequence namespace'leri ve seed+global epoch bagimsizdir; ayni seed/karsilastirma kollarinin her epoch plan hash'i esittir. Init/eklenecek blok/probe RNG bagimsizdir. Checkpoint tum epoch indekslerini, crop/flip/cue atamalarini ve tamamlanan minibatch imlecini, agirliklari, BN ve optimizer durumunu saklar. Donanimlar arasinda bitwise esitlik iddia edilmez.", "",
       "## Gercek calistirma ve teknik testler", "",
       f"Backend: {env.get('backend', 'NOT_RUN')}; PyTorch {env.get('torch', 'NOT_RUN')}; torchvision {env.get('torchvision', 'NOT_RUN')}; Python {env.get('python', 'NOT_RUN')}.",
       f"Donanim bilgisi (olculen):\n```text\n{env.get('hardware', 'NOT_RUN')}\n```", "",
       f"Kilit zamani: {cfg.get('locked_at', 'NOT_LOCKED')}; canonical config hash: {manifest.get('config_hash', 'NOT_LOCKED')}.",
       f"Teknik testler gecti: {tests.get('passed', False)}. Veri ciftlerinde yama disi maksimum fark: {audit.get('outside_patch_max_abs_delta', 'NOT_RUN')}. Kaynak veri icindeki birebir piksel kopya sayisi: {len(audit.get('exact_pixel_duplicates', []))}; ayrintili indeksler audit dosyasinda.",
       f"Accelerator save/resume sonrasi maksimum parametre farki: {fmt(tests.get('accelerator_resume_max_parameter_delta'))}. CPU kesintili/kesintisiz egitim agirlik/momentum/veri sirasi teknik testi unit_tests.txt icindedir.",
       f"Kayitli fiziksel egitim/development segmentleri: wall {observed_training / 3600:.5f} saat; process CPU {observed_cpu / 3600:.5f} saat. Prefix bu fiziksel toplamda bir kez sayilir. Bu sayilar GPU utilization-time degildir. Checkpoint disindaki kurulum/profil/probe ve kapsayici script sureleri ayri ledger satirlaridir, birbirine eklenmez.",
       f"Tamamlanmis script cagri sureleri: {json.dumps(manifest.get('runtime', {}), ensure_ascii=False)}.", "",
       "## Her seed'in buyume zamanlari", "", "| Seed | stage1 | stage2 | stage3 | stage4 | Ortak kuyruk baslangici |",
       "| --- | --- | --- | --- | --- | --- |"]
    for seed in cfg.get("seeds", []):
        row = manifest["runs"][f"{seed}_PROGRESSIVE_P5"]
        events = row.get("growth_events", [])
        cells = [f"{e['epoch']} ({'forced' if e['forced_growth'] else 'P5'})" for e in events]
        cells += ["NOT_RUN"] * (4 - len(cells))
        details.append(f"| {seed} | " + " | ".join(cells) + f" | {row.get('tail_start') or 'NOT_RUN'} |")
    details += ["", "## Tum seed/kol final olcumleri", "",
                "Dogruluklar0..1, CE natural-log nats. P=PROGRESSIVE, O=ONE_SHOT, DR=derin random, DZ=derin zerores, S=sig kontrol. Her hucre accuracy / CE. NOT_RUN sonuc uretilmedigini belirtir.", "",
                "| Seed | Kol | CLEAN acc/CE | ALIGNED acc/CE | INDEPENDENT acc/CE | WRONG acc/CE |",
                "| --- | --- | --- | --- | --- | --- |"]
    for row in summary["runs"]:
        cells = [fmt(row["metrics"].get(c, {}).get("accuracy")) + " / " + fmt(row["metrics"].get(c, {}).get("cross_entropy")) for c in ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG")]
        details.append(f"| {row['seed']} | {methods[row['method']]} | " + " | ".join(cells) + " |")
    details += ["", "G_wrong=acc(ALIGNED)-acc(WRONG); G_clean=acc(CLEAN)-acc(WRONG); S_true=mean|p_true(ALIGNED)-p_true(WRONG)|. Attraction, yanlis ipucunun ust-sinifina dusen WRONG fine tahmin oranidir. Dusuk S veya G tek basina daha iyi model demek degildir.", "",
                "| Seed | Kol | S_true | G_wrong | G_clean | Flip | Attraction |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in summary["runs"]:
        details.append(f"| {row['seed']} | {methods[row['method']]} | " + " | ".join(fmt(row["metrics"].get(m)) for m in ("S_true", "G_wrong", "G_clean", "flip_rate", "wrong_superclass_attraction")) + " |")
    details += ["", "## Bes eslesmis H2 farki", "", "| Seed | Clean accuracy | S_true | G_wrong | G_clean | Flip | Attraction |",
                "| --- | --- | --- | --- | --- | --- | --- |"]
    for row in summary["behavior"]["paired_seeds"]:
        details.append(f"| {row['seed']} | " + " | ".join(fmt(row.get(m)) for m in ("clean_accuracy", "S_true", "G_wrong", "G_clean", "flip_rate", "wrong_superclass_attraction")) + " |")
    details += ["", "| H2 endpoint farki | Ortalama | SD | Min | Max | Betimsel %95 CI |", "| --- | --- | --- | --- | --- | --- |"]
    for name, stats in summary["behavior"].get("paired_endpoint_stats", {}).items():
        details.append(f"| {name} | {fmt(stats['mean'])} | {fmt(stats['sd'])} | {fmt(stats['min'])} | {fmt(stats['max'])} | {stats['ci95'] or 'NOT_RUN'} |")
    details += ["", "## Optimizasyon, kalicilik ve alternatifler", "",
                "Kayip/dogruluk her epoch; gradient, parametre ve update L2 normlari epoch1 ve her5 epoch'un ilk minibatch'inde blok bazinda kaydedilir. Aktivasyon ortalama/std/sifir fraksiyonu ve residual dal normu sabit temiz development batch'inde eval modunda olculur. Bircok ReLU aktivasyonunun sifir olmasi tek basina agin bozulmasi degildir; kayip egimi, update ve dal tanilariyla birlikte okunmalidir. Sans duzeyi seedler saklanir.", "",
                "Spatial CKA'nin gozlemleri goruntulerdir, piksel satirlari degil. Tum2500 CLEAN probe ornegi kullanilir; stage2 birincil, GAP duyarlilik analizi ikincildir. CPU float64 Gram, merkezlenmis biased linear estimator; sifir varyans tanimsizdir. Top-PC50 adimli power iteration yaklasimidir, hata residuali kayitlidir. Paylasilan agirliklar ayni-seed CKA'yi yukseltebilir; across-seed referanslari bagimli ciftlerden olusur.", "",
                "Ortak80 epoch kuyrugu gecmisteki farkli toplam FLOP, blok yasi, BatchNorm istatistikleri, momentum ve full-depth maruziyetini silmez. P/O ayni veri epochlarini gorur ama ara mimari ve efektif derinlikleri farklidir. Baslangic farki DZ referansiyla ele alinir; H1 yorumu O-DZ kontrastina dayanir, H2 yerine gecmez. S kolu eklenen bloklar olmadan ortak temsil drift'ini gosterir. Kosullu validation-adaptive zamanlar, seed sayisi ve yapay renge ozgulluk genellemeyi sinirlar.", "",
                "Development common-tail-start/final cue olcumleri outputs/development_behavior.json icinde kuyruk ici fonksiyonel kalicilik tanisidir; resmi test yalniz son checkpointte kullanilir. Temsil drift'i ortak ilk plateau, eklemeler, hedef derinlik ve kuyruk sonunda degerlendirilir. Bu sure icinde korunan fark geri donulemezlik veya upstream-temsil mekanizmasi kaniti degildir. Parametre cosine, CKA ve cue davranisi farkli sorular sorar.", "",
                "## En yakin onceki calismalar", "",
                "[ResNet](https://arxiv.org/abs/1512.03385) ve [torchvision BasicBlock kaynak kodu](https://docs.pytorch.org/vision/stable/_modules/torchvision/models/resnet.html) mimari referanstir. [Net2Net](https://arxiv.org/abs/1511.05641) fonksiyon koruyan derinlestirme; [Gradual DropIn](https://arxiv.org/abs/1511.06951) kademeli CNN derinligi; [AutoGrow](https://arxiv.org/abs/1906.02909) ResNet/CIFAR dahil derinlik arama ve buyume icin yakin onculdur. Son iki kaynak burada abstract duzeyinde kontrol edilmistir.", "",
                "[MIDAS](https://arxiv.org/abs/2409.19044) ve [depth-grown Transformer analizi](https://arxiv.org/abs/2512.08819) buyume kaynakli inductive bias icin komsu dil-modeli onculudur (bu dalda abstract okundu). Dolayisiyla katman ekleme, progressive CNN, CKA veya genel egitim-gecmisi bias'i yeni olarak sunulamaz. Dar soru ayni shallow checkpointten residual P5 tek-tek/toptan buyumenin kontrollu ust-sinif ipucu davranisi ve geometriyi kalici bicimde ayirip ayirmadigidir. Sinirli tarama bu kombinasyonun kapsamli yeniligini dogrulamaz.", "",
                "## Tek oncelikli sonraki adim", ""]
    recommendation = summary["recommendation"]
    if recommendation == "CONTINUE_H2":
        details += ["Ayri kilitli, compute/full-depth maruziyeti kontroluyle H2 sinyalini dogrulayin. Waterbirds gibi dogal arka-plan benchmark'i icin sonraki replikasyon onerisi hazirlanabilir; bu dalda yeni veri veya pretrained kontrol calistirilmaz."]
    elif recommendation == "STOP_H2":
        details += ["Mevcut H2 yonune yeni mimari/veri onarimi yatirimi yapmayin; bu protokoldeki tamamlanmis olumsuz kaniti arsivleyin. Bu karar tum mimari-gecmisi sorulari icin evrensel bir yokluk teoremi degildir."]
    else:
        details += ["Ayni kilitli bes-seed/bes-kol egitimi ve son analizini tamamlayin. Final verdict su anda mevcut degildir."]
    details += ["", "Devam komutu (proje dizininde):", "```bash", ".venv/bin/python run_final.py --run-all --device mps", "```", "",
                "Aktif surec varsa ikinci kopya process lock nedeniyle baslamaz. Durum: `.venv/bin/python run_final.py --status`. Oturum kesilirse `checkpoints/<seed>_<method>/latest.pt` tamamlanan minibatch'ten devam eder."]
    path.write_text(text + "\n" + "\n".join(details) + "\n")
    figures = extra_figures(root, summary, representations)
    summary["figures"].extend(figures)
    extra = root / "FINAL_HANDOFF_TR.md"
    handoff = extra.read_text()
    handoff += f"\nBackend: {env.get('backend','NOT_RUN')}. Fiziksel egitim segmenti: {observed_training / 3600:.5f} wall saat.\n\nDevam: `.venv/bin/python run_final.py --run-all --device mps`\n"
    extra.write_text(handoff)
