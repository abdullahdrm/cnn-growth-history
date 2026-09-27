"""Generate manuscript figures, tables and numeric evidence from recorded arrays."""
import argparse
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.stats import t
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

P, O = "PROGRESSIVE_P5", "ONE_SHOT_P5"
METHODS = [P, O, "DEEP_FROM_START_RANDOM", "DEEP_FROM_START_ZERORES", "SHALLOW_CONTINUE"]
SHORT = {P: "Progressive", O: "One-shot", METHODS[2]: "Deep-random", METHODS[3]: "Deep-zerores", METHODS[4]: "Shallow"}
SEEDS = [11, 22, 33, 44, 55]
COLORS = ["#167e93", "#cc5e49", "#6554a2", "#408443", "#9b6b20"]
METRICS = ["S_true", "G_wrong", "G_clean", "flip_rate", "wrong_superclass_attraction"]
LABELS = {"S_true": r"$S_{true}$", "G_wrong": r"$G_{wrong}$", "G_clean": r"$G_{clean}$",
          "flip_rate": "Prediction flip", "wrong_superclass_attraction": "Wrong-superclass attraction"}


def stats(values, independent=True):
    a = np.asarray(values, dtype=float)
    mean, sd = float(a.mean()), float(a.std(ddof=1))
    half = float(t.ppf(.975, len(a) - 1) * sd / np.sqrt(len(a)))
    result = {"values": a.tolist(), "mean": mean, "sd": sd, "min": float(a.min()), "max": float(a.max()),
              "positive": int(np.sum(a > 0)), "negative": int(np.sum(a < 0))}
    if independent:
        result["ci95"] = [mean - half, mean + half]
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", type=Path, required=True)
    ap.add_argument("--paper-root", type=Path, required=True)
    args = ap.parse_args()
    root, paper = args.data_root.resolve(), args.paper_root.resolve()
    result_dir = root / ("results" if (root / "results/evaluations.json").exists() else "outputs")
    mp = root / "FINAL_RUN_MANIFEST.json"
    if not mp.exists():
        mp = result_dir / "FINAL_RUN_MANIFEST.public.json"
    manifest = json.loads(mp.read_text())
    ev = json.loads((result_dir / "evaluations.json").read_text())
    rep = json.loads((result_dir / "representations.json").read_text())
    dev = json.loads((result_dir / "development_behavior.json").read_text())
    assert manifest["status"] == "COMPLETE" and len(ev) == 25
    figdir, tabledir = paper / "figures", paper / "tables"
    figdir.mkdir(parents=True, exist_ok=True)
    tabledir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Serif", "font.size": 9, "axes.titlesize": 10,
                         "axes.labelsize": 9, "legend.fontsize": 7.5, "xtick.labelsize": 8,
                         "ytick.labelsize": 8, "pdf.fonttype": 42, "ps.fonttype": 42,
                         "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 180})
    audit = []
    def record(tag, source, value, decimals=5):
        displayed = f"{value:.{decimals}f}"
        audit.append({"claim": tag, "source": source, "value": float(value), "paper_value": displayed,
                      "absolute_difference": abs(float(displayed) - value), "rounding_tolerance": .5 * 10 ** (-decimals) + 1e-12})
        return displayed
    def save(fig, name):
        fig.savefig(figdir / (name + ".pdf"), bbox_inches="tight", metadata={"Creator": "matplotlib; stored-result figure generation"})
        fig.savefig(figdir / (name + ".png"), bbox_inches="tight")
        plt.close(fig)
    def value(run, metric):
        if "." in metric:
            condition, field = metric.split(".")
            return ev[run][condition][field]
        return ev[run][metric]
    endpoints = [f"{c}.{m}" for c in ("CLEAN", "ALIGNED", "INDEPENDENT", "WRONG") for m in ("accuracy", "cross_entropy")] + METRICS
    behavior = {m: {method: stats([value(f"{s}_{method}", m) for s in SEEDS]) for method in METHODS} for m in endpoints}
    deltas = {m: stats([value(f"{s}_{P}", m) - value(f"{s}_{O}", m) for s in SEEDS]) for m in endpoints}
    temporal = {m: {label: stats([dev[f"{s}_{P}/{label}"][m] - dev[f"{s}_{O}/{label}"][m] for s in SEEDS])
                    for label in ("common_tail_start", "final_tail")} for m in ("S_true", "G_wrong", "wrong_superclass_attraction")}
    geometry = []
    for endpoint, layout in [("stem", "spatial"), ("stage1", "spatial"), ("stage2", "spatial"),
                             ("stage3", "spatial"), ("stage4", "spatial"), ("stage2", "gap"), ("gap", "gap")]:
        pairs = [r for r in rep["pairs"] if r["endpoint"] == endpoint and r["layout"] == layout]
        def distance(a, b):
            return next(r["D"] for r in pairs if {r["a"], r["b"]} == {a, b})
        paired = stats([distance(f"{s}_{P}", f"{s}_{O}") for s in SEEDS])
        within = {method: stats([distance(f"{a}_{method}", f"{b}_{method}") for a, b in itertools.combinations(SEEDS, 2)], independent=False) for method in METHODS[:4]}
        geometry.append({"endpoint": endpoint, "layout": layout, "paired": paired, "within": within,
                         "reference": (within[P]["mean"] + within[O]["mean"]) / 2})
    primary = next(r for r in geometry if r["endpoint"] == "stage2" and r["layout"] == "spatial")
    compute = []
    for seed in SEEDS:
        for method in METHODS:
            row = manifest["runs"][f"{seed}_{method}"]
            full = row["epoch"] - row["tail_start"] if method == P else row["epoch"] - row["growth_events"][0]["epoch"] if method == O else row["epoch"] if method in METHODS[2:4] else 0
            prefix = manifest["runs"][f"{seed}_{P}"]["growth_events"][0]["epoch"]
            logical = sum(h["seconds"] for h in row["history"])
            prefix_time = sum(h["seconds"] for h in row["history"][:prefix]) if method in (O, METHODS[4]) else 0
            compute.append({"seed": seed, "method": method, "block_epochs": sum(sum(h["architecture"]) for h in row["history"]),
                            "full_depth_epochs": full, "physical_wall_hours": row["wall_seconds"] / 3600,
                            "logical_wall_hours": logical / 3600, "borrowed_prefix_hours": prefix_time / 3600})

    # Figure 1: schematic rather than generative artwork.
    fig, ax = plt.subplots(figsize=(6.7, 3.8))
    ax.set(xlim=(0, 10), ylim=(0, 8)); ax.axis("off")
    boxes = [(3.1, 6.35, 3.8, .9, "Shared base [1,1,1,1]\nfirst clean-dev P5 event", "#eef3f5"),
             (.3, 3.7, 4.2, 1.45, "PROGRESSIVE_P5\nOne identity block per P5 event\n[2,1,1,1] ... [2,2,2,2]", "#e3f0ee"),
             (5.5, 3.7, 4.2, 1.45, "ONE_SHOT_P5\nAll four identity blocks now\n[2,2,2,2]", "#f7e8e2"),
             (2.1, .3, 5.8, 1.35, "Common tail starts at progressive full depth\n80 epochs, same cosine LR for both arms\nFinal behavior + CLEAN-probe geometry", "#eef3f5")]
    for x, y, w, h, label, color in boxes:
        ax.add_patch(Rectangle((x,y), w,h, facecolor=color, edgecolor="#555555", linewidth=.8))
        ax.text(x+w/2,y+h/2,label,ha="center",va="center",fontsize=8.5)
    for a,b in [((4.1,6.35),(2.4,5.15)),((5.9,6.35),(7.6,5.15)),((2.4,3.7),(2.4,1.65)),((7.6,3.7),(7.6,1.65))]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=11,color="#555555"))
    ax.text(5,2.55,"Identical target; unequal earlier\nblock age and full-depth exposure",ha="center",fontsize=8)
    save(fig,"fig1_concept")
    # Figure 2: only observed insertion epochs, all five seeds.
    fig, axes = plt.subplots(5,1,figsize=(6.7,4.6),sharex=True,sharey=True)
    for ax, seed, color in zip(axes, SEEDS, COLORS):
        row = manifest["runs"][f"{seed}_{P}"]
        epochs = [e["epoch"] for e in row["growth_events"]]
        ax.step([0,*epochs,row["epoch"]],[4,5,6,7,8,8],where="post",color=color)
        ax.axvspan(epochs[-1],row["epoch"],color=color,alpha=.09)
        for i,e in enumerate(epochs):
            ax.scatter(e,5+i,s=13,color=color)
            ax.annotate(f"S{i+1}: {e}",(e,5+i),xytext=(2,-10 if i%2 else 3),textcoords="offset points",fontsize=6.5)
        ax.set(ylabel=f"Seed {seed}",yticks=[4,8],ylim=(3.5,9)); ax.grid(axis="x",alpha=.15)
    axes[-1].set_xlabel("Completed global epoch (shading: common 80-epoch tail)")
    fig.supylabel("Active residual blocks",fontsize=9); fig.tight_layout(); save(fig,"fig2_growth")
    # Figure 3: paired differences and locked margins, with zero in every axis.
    fig, axes = plt.subplots(1,3,figsize=(6.7,2.6))
    for ax, metric, margin in zip(axes,temporal,[.02,.02,.03]):
        vals=deltas[metric]["values"]
        ax.axhline(0,color=".6",lw=.8)
        ax.axhline(margin,color=".7",ls="--",lw=.8); ax.axhline(-margin,color=".7",ls="--",lw=.8)
        ax.scatter(SEEDS, vals,c=COLORS,s=25)
        ax.set(title=LABELS[metric],xticks=SEEDS,xlabel="Training seed",ylim=(-margin*1.15,margin*1.15))
    axes[0].set_ylabel("Final test: progressive minus one-shot")
    fig.tight_layout();save(fig,"fig3_final_paired")
    # Figure 4: full accuracy axis, individual observations.
    fig,ax=plt.subplots(figsize=(6.7,2.7))
    conditions=["ALIGNED","CLEAN","INDEPENDENT","WRONG"]
    for method,offset,color in [(P,-.10,COLORS[0]),(O,.10,COLORS[1])]:
        means=[]
        for i,c in enumerate(conditions):
            vals=np.array(behavior[c+".accuracy"][method]["values"])*100
            ax.scatter(np.arange(5)*.012+i+offset-.024,vals,s=17,color=color,alpha=.7)
            means.append(vals.mean())
        ax.plot(np.arange(4)+offset,means,"_-",color=color,label=SHORT[method],ms=15,lw=1)
    ax.set(xticks=range(4),xticklabels=conditions,ylabel="Final test accuracy (%)",ylim=(0,100));ax.legend(loc="lower left")
    fig.tight_layout();save(fig,"fig4_conditions")
    # Figure 5: seed reference pairs are explicitly dependent observations.
    fig,ax=plt.subplots(figsize=(6.7,2.8))
    groups=[primary["paired"]["values"],primary["within"][P]["values"],primary["within"][O]["values"],primary["within"][METHODS[2]]["values"],primary["within"][METHODS[3]]["values"]]
    for i,vals in enumerate(groups):
        ax.scatter(np.linspace(i-.13,i+.13,len(vals)),vals,s=20,color=COLORS[i])
        ax.plot([i-.2,i+.2],[np.mean(vals)]*2,color="black",lw=1)
    ax.axhline(primary["reference"],color=".4",ls=":",label="Symmetric P/O seed reference")
    ax.axhline(primary["reference"]+.02,color=COLORS[1],ls="--",label="Reference + locked margin")
    ax.set(xticks=range(5),xticklabels=["Paired P/O\n5 seeds","Within P\n10 pairs","Within O\n10 pairs","Deep-random\n10 pairs","Deep-zerores\n10 pairs"],ylabel=r"Stage2 spatial $D=1-\mathrm{CKA}$",ylim=(0,.06))
    ax.legend(loc="upper right",fontsize=7);fig.tight_layout();save(fig,"fig5_geometry")
    # Figure 6: exactly two observed development endpoints, not a sampled trajectory.
    fig,axes=plt.subplots(1,3,figsize=(6.7,3))
    for ax,metric in zip(axes,temporal):
        before,after=(np.array(temporal[metric][label]["values"]) for label in ("common_tail_start","final_tail"))
        for i,seed in enumerate(SEEDS):
            ax.plot([0,1],[before[i],after[i]],"o--",color=COLORS[i],lw=.8,ms=3,label=str(seed))
        ax.plot([0,1],[before.mean(),after.mean()],"kD-",lw=1.8,ms=4,label="Mean")
        ax.axhline(0,color=".6",lw=.7)
        lim=max(np.abs(before).max(),np.abs(after).max())*1.18
        ax.set(title=LABELS[metric],xticks=[0,1],xticklabels=["Tail start","Tail end"],ylim=(-lim,lim))
    axes[0].set_ylabel("Development: progressive minus one-shot")
    axes[2].legend(ncol=2,fontsize=6,loc="lower right")
    fig.tight_layout();save(fig,"fig6_transient")
    # Figure 7: sparse snapshots; a common-checkpoint self-distance is exactly zero.
    fig,axes=plt.subplots(1,3,figsize=(6.7,2.9),sharey=True)
    for ax,method in zip(axes,[P,O,METHODS[4]]):
        for seed,color in zip(SEEDS,COLORS):
            rows=sorted([r for r in rep["drift"] if r["run_id"]==f"{seed}_{method}" and r["endpoint"]=="stage2" and r["layout"]=="spatial"],key=lambda r:r["epoch"])
            origin=manifest["runs"][f"{seed}_{P}"]["growth_events"][0]["epoch"]
            ax.plot([origin]+[r["epoch"] for r in rows],[0]+[r["D"] for r in rows],"o--",color=color,ms=2,lw=.7,label=str(seed))
        ax.set(title=SHORT[method],xlabel="Global epoch",ylim=(0,.21))
    axes[0].set_ylabel("Stage2 spatial D from shared prefix");axes[2].legend(ncol=2,fontsize=6)
    fig.tight_layout();save(fig,"fig7_drift")
    # Figure 8: measured wall and block exposure are different resource quantities.
    fig,axes=plt.subplots(1,3,figsize=(6.7,2.8))
    for ax,field,label in zip(axes,["block_epochs","full_depth_epochs","physical_wall_hours"],["Block-epochs (not FLOPs)","Full-depth epochs","Physical wall hours"]):
        for i,method in enumerate(METHODS):
            vals=[r[field] for r in compute if r["method"]==method]
            ax.scatter(np.linspace(i-.12,i+.12,5),vals,color=COLORS[i],s=10)
        ax.set(xticks=range(5),xticklabels=["P","O","DR","DZ","S"],ylabel=label,ylim=(0,None))
    fig.tight_layout();save(fig,"fig8_compute")
    # Supplemental optimization curves retain every seed rather than a selected exemplar.
    fig,axes=plt.subplots(1,2,figsize=(6.7,2.8))
    for method,color in [(P,COLORS[0]),(O,COLORS[1])]:
        for seed in SEEDS:
            h=manifest["runs"][f"{seed}_{method}"]["history"]
            for ax,key in zip(axes,["train_loss","dev_loss"]):
                ax.plot([r["epoch"] for r in h],[r[key] for r in h],color=color,alpha=.55,lw=.65,label=SHORT[method] if seed==SEEDS[0] else None)
    axes[0].set(ylabel="Patched training CE (nats)",xlabel="Global epoch",ylim=(0,None))
    axes[1].set(ylabel="CLEAN development CE (nats)",xlabel="Global epoch",ylim=(0,None));axes[0].legend()
    fig.tight_layout();save(fig,"fig9_learning")

    def table(name,header,rows,columns):
        text="\\begin{tabular}{"+columns+"}\n\\toprule\n"+" & ".join(header)+" \\\\\n\\midrule\n"
        text+="\n".join(" & ".join(r)+" \\\\" for r in rows)+"\n\\bottomrule\n\\end{tabular}\n"
        (tabledir/(name+".tex")).write_text(text)
    table_rows=[]
    for metric in endpoints:
        label=LABELS.get(metric,metric.replace(".accuracy"," accuracy").replace(".cross_entropy"," CE"))
        cells=[label]
        for method in [P,O]:
            d=behavior[metric][method]
            cells.append(record(f"Table2 {metric} {method} mean",f"evaluations[*].{metric}; five-seed mean",d["mean"],4)+r" $\pm$ "+record(f"Table2 {metric} {method} SD",f"evaluations[*].{metric}; sample SD",d["sd"],4))
        d=deltas[metric]
        cells+=[record(f"Table2 {metric} delta",f"paired evaluations.{metric}",d["mean"],4),"["+record(f"CI {metric} low",f"paired t95 df4 {metric}",d["ci95"][0],4)+", "+record(f"CI {metric} high",f"paired t95 df4 {metric}",d["ci95"][1],4)+"]"]
        table_rows.append(cells)
    table("behavior",["Endpoint", "Progressive", "One-shot", r"$\Delta$ mean", "Descriptive 95\\% CI"],table_rows,"lrrrr")
    table("geometry",["Population", "$n$", "Mean $D$", "SD", "Range"],[[label,str(len(d["values"])),record("Table3 "+label+" mean","representations.pairs stage2/spatial",d["mean"],5),record("Table3 "+label+" sd","representations.pairs stage2/spatial",d["sd"],5),f"[{d['min']:.5f}, {d['max']:.5f}]"] for label,d in [("Paired P/O",primary["paired"]),("Within P",primary["within"][P]),("Within O",primary["within"][O]),("Within deep-random",primary["within"][METHODS[2]]),("Within deep-zerores",primary["within"][METHODS[3]])]],"lrrrr")
    raw=[]
    for seed in SEEDS:
        for method in METHODS:
            run=f"{seed}_{method}";label={P:"P",O:"O",METHODS[2]:"DR",METHODS[3]:"DZ",METHODS[4]:"S"}[method]
            raw.append([str(seed),label]+[record(f"Appendix {run} {c} accuracy",f"evaluations.{run}.{c}.accuracy",ev[run][c]["accuracy"],4) for c in ["CLEAN","ALIGNED","INDEPENDENT","WRONG"]]+[record(f"Appendix {run} {m}",f"evaluations.{run}.{m}",ev[run][m],4) for m in ["S_true","flip_rate","wrong_superclass_attraction"]])
    table("all_seeds",["Seed","Arm","Clean","Aligned","Indep.","Wrong",r"$S_{true}$","Flip","Attraction"],raw,"rllrrrrrr")
    raw=[]
    for seed in SEEDS:
        raw.append([str(seed)]+[record(f"Paired seed{seed} {metric}",f"evaluations.{seed}_{P} - {seed}_{O}",deltas[metric]["values"][SEEDS.index(seed)],5) for metric in ["CLEAN.accuracy",*METRICS]])
    table("paired_seeds",["Seed",r"$\Delta$ clean",r"$\Delta S_{true}$",r"$\Delta G_{wrong}$",r"$\Delta G_{clean}$",r"$\Delta$ flip",r"$\Delta$ attraction"],raw,"rrrrrrr")
    raw=[]
    for seed in SEEDS:
        row=manifest["runs"][f"{seed}_{P}"]; times=[e["epoch"] for e in row["growth_events"]]
        raw.append([str(seed),*[str(x) for x in times],str(row["epoch"]),"0"])
    table("growth",["Seed","Stage1","Stage2","Stage3","Stage4","Final epoch","Forced"],raw,"rrrrrrr")
    exposure=[]
    for seed in SEEDS:
        p,o=[next(r for r in compute if r['seed']==seed and r['method']==m) for m in (P,O)]
        exposure.append([str(seed),str(p['block_epochs']),str(o['block_epochs']),str(p['full_depth_epochs']),str(o['full_depth_epochs'])])
        for method,row in [(P,p),(O,o)]:
            for field in ('block_epochs','full_depth_epochs'):
                record(f'Exposure seed{seed} {method} {field}',f'FINAL_RUN_MANIFEST.runs.{seed}_{method}.history / growth_events',row[field],0)
    table("compute",['Seed','P block-epochs','O block-epochs','P full-depth epochs','O full-depth epochs'],exposure,'rrrrr')
    table("additional_cka",["Endpoint/layout","P/O mean D","Within P","Within O","Within DR","Within DZ"],[[r["endpoint"]+"/"+r["layout"],f"{r['paired']['mean']:.5f}",*[f"{r['within'][m]['mean']:.5f}" for m in METHODS[:4]]] for r in geometry],"lrrrrr")
    raw=[]
    for seed in SEEDS:
        for metric in temporal:
            raw.append([str(seed),LABELS[metric],*[record(f"Temporal seed{seed} {metric} {label}",f"development_behavior.{seed}_P/{label} - {seed}_O/{label}",temporal[metric][label]["values"][SEEDS.index(seed)],5) for label in ["common_tail_start","final_tail"]]])
    table("temporal",["Seed","Endpoint","Tail-start P--O","Tail-end P--O"],raw,"rlrr")
    macros={"CleanP":behavior["CLEAN.accuracy"][P]["mean"]*100,"CleanO":behavior["CLEAN.accuracy"][O]["mean"]*100,
            "DeltaS":deltas["S_true"]["mean"],"DeltaG":deltas["G_wrong"]["mean"],"DeltaAttraction":deltas["wrong_superclass_attraction"]["mean"],
            "PairedD":primary["paired"]["mean"],"SeedReference":primary["reference"],"DExcess":primary["paired"]["mean"]-primary["reference"]}
    for metric,short in [("S_true","S"),("G_wrong","G"),("wrong_superclass_attraction","A")]:
        for label,suffix in [("common_tail_start","Start"),("final_tail","End")]:
            macros["Dev"+short+suffix]=temporal[metric][label]["mean"]
    lines=[]
    for key,val in macros.items():
        decimals=3 if key.startswith("Clean") else 5
        lines.append("\\newcommand{\\"+key+"}{"+record("Text macro "+key,"generated paper_numbers.json/macros/"+key,val,decimals)+"}")
    (tabledir/"numbers.tex").write_text("\n".join(lines)+"\n")
    numbers={"behavior":behavior,"paired_differences":deltas,"temporal":temporal,"geometry":geometry,"compute":compute,"macros":macros}
    (paper/"paper_numbers.json").write_text(json.dumps(numbers,indent=2))
    (paper/"numeric_audit.json").write_text(json.dumps(audit,indent=2))
    assert all(r["absolute_difference"] <= r["rounding_tolerance"] for r in audit)
    report=["# Manuscript numerical audit","","Generated exclusively from stored final/development/probe records. No scientific model run.","", "| Figure/table/text value | Source | Paper value | Absolute rounding error |", "|---|---|---:|---:|"]
    report += [f"| {r['claim']} | `{r['source']}` | {r['paper_value']} | {r['absolute_difference']:.3g} |" for r in audit]
    report += ["", "All figure coordinates come from the same unrounded arrays in paper_numbers.json or the stored manifest/representations JSON. Connecting sparse observations does not assert intermediate measurements. All tabulated rounding checks PASS."]
    (paper/"MANUSCRIPT_NUMERIC_AUDIT.md").write_text("\n".join(report)+"\n")
    print(json.dumps({"figures":9,"numeric_checks":len(audit),"status":"PASS","macros":macros},indent=2))


if __name__ == "__main__":
    main()
