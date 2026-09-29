"""Draw research figures solely from compact stored analysis outputs."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np

P, O = "PROGRESSIVE_P5", "ONE_SHOT_P5"
SEEDS = [11,22,33,44,55]
COLORS = ["#007a8a","#d05c42","#7460a8","#40904c","#aa7525"]
ARM_COLORS = {P:"#007a8a",O:"#d05c42"}
METRICS = ["S_true","G_wrong","wrong_superclass_attraction"]
LABELS = [r"$S_{\mathrm{true}}$",r"$G_{\mathrm{wrong}}$","Wrong-superclass attraction"]
TIMES = ["common_tail_start","final_tail"]


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--results",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--final-metrics",type=Path,required=True)
    args=ap.parse_args();root=args.results;out=args.output;out.mkdir(parents=True,exist_ok=True)
    def read(name):return json.loads((root/name).read_text())
    def rows(name):
        with (root/name).open() as f:return list(csv.DictReader(f))
    temporal=read("temporal_summary.json");pairs=rows("temporal_paired.csv")
    geometry=read("representation_summary.json");functional=read("functional_summary.json")
    with args.final_metrics.open() as f:final=list(csv.DictReader(f))
    hist=rows("optimization_history.csv");exposure=rows("growth_exposure.csv")
    plt.rcParams.update({"font.family":"DejaVu Serif","font.size":8.5,"axes.titlesize":9,
        "axes.labelsize":8.5,"legend.fontsize":7,"xtick.labelsize":7.5,"ytick.labelsize":7.5,
        "pdf.fonttype":42,"ps.fonttype":42,"axes.spines.top":False,"axes.spines.right":False,
        "savefig.dpi":200})
    def save(fig,name):
        fig.savefig(out/(name+".pdf"),bbox_inches="tight",metadata={"Creator":"Matplotlib","Author":None})
        fig.savefig(out/(name+".png"),bbox_inches="tight");plt.close(fig)
    def refzero(ax):ax.axhline(0,color=".6",lw=.65,zorder=0)
    def pairpoints(ax,vals,label):
        for i,(seed,color) in enumerate(zip(SEEDS,COLORS)):
            ax.plot([0,1],[vals[0][i],vals[1][i]],"o--",color=color,lw=.8,ms=3,label=str(seed))
        ax.plot([0,1],[np.mean(v) for v in vals],"kD",ms=4,label="Mean")
        ax.set(xticks=[0,1],xticklabels=["Entry","Final"],ylabel=label)
    # 1: exact event clocks beside the controlled intervention.
    fig=plt.figure(figsize=(7,3.2));gs=fig.add_gridspec(1,2,width_ratios=[1.12,1],wspace=.3)
    ax=fig.add_subplot(gs[0]);ax.set(xlim=(0,10),ylim=(0,10));ax.axis("off")
    boxes=[(2,8.2,6,1.3,"Same trained shallow\ncheckpoint [1,1,1,1]", "#eaf0f3"),
           (.1,4.8,4.5,2,"Progressive\nOne identity block\nper patience-five event","#e1f1ef"),
           (5.4,4.8,4.5,2,"One-shot\nAll four identity\nblocks at first event","#fae8df"),
           (1,1,8,2,"Same target [2,2,2,2]\n80 common full-depth epochs\nUnequal earlier block exposure","#eaf0f3")]
    for x,y,w,h,s,c in boxes:
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=.08",facecolor=c,edgecolor=".45",lw=.6))
        ax.text(x+w/2,y+h/2,s,ha="center",va="center",fontsize=7.5)
    for a,b in [((3.3,8.2),(2.3,6.9)),((6.7,8.2),(7.7,6.9)),((2.3,4.7),(3,3.1)),((7.7,4.7),(7,3.1))]:
        ax.add_patch(FancyArrowPatch(a,b,arrowstyle="-|>",mutation_scale=9,lw=.8,color=".4"))
    ax=fig.add_subplot(gs[1])
    for i,(seed,color) in enumerate(zip(SEEDS,COLORS)):
        r=next(r for r in exposure if int(r["seed"])==seed and r["arm"]==P)
        events=list(map(int,r["growth_epochs"].split(";")));end=int(r["final_epoch"])
        ax.plot([events[0],events[-1]],[i,i],color=color,lw=1)
        ax.plot([events[-1],end],[i,i],color=color,alpha=.22,lw=7,solid_capstyle="butt")
        ax.scatter(events,[i]*4,c=color,s=20,zorder=3)
        for j,e in enumerate(events):ax.annotate(str(e),(e,i),xytext=(0,6 if j%2==0 else -12),textcoords="offset points",ha="center",fontsize=6)
        ax.plot(end,i,"|",color=color,ms=10)
    ax.set(yticks=range(5),yticklabels=[str(s) for s in SEEDS],ylabel="Training seed",xlabel="Completed global epoch",xlim=(0,150),ylim=(-.6,4.6),title="Progressive insertion epochs")
    ax.text(.98,.99,"Shading: common tail",ha="right",va="top",transform=ax.transAxes,fontsize=7)
    save(fig,"fig1_design")
    # 2: final paired cue differences on their observed scales.
    fig,axes=plt.subplots(1,3,figsize=(7,2.4))
    for ax,metric,label,margin in zip(axes,METRICS,LABELS,[.02,.02,.03]):
        vals=[float(next(r[metric]for r in final if int(r['seed'])==s and r['arm']==P))-float(next(r[metric]for r in final if int(r['seed'])==s and r['arm']==O))for s in SEEDS]
        refzero(ax)
        ax.scatter(range(5),np.array(vals)*1,c=COLORS,s=25)
        ax.plot([-0.2,4.2],[np.mean(vals)]*2,color="black",lw=.8)
        limit=max(abs(x) for x in vals)*1.3
        ax.set(xticks=range(5),xticklabels=SEEDS,xlabel="Training seed",title=label,ylim=(-limit,limit))
    axes[0].set_ylabel("Final test: progressive minus one-shot")
    fig.tight_layout();save(fig,"fig2_final_cue")
    # 3: absolute change and the signed ALIGNED/WRONG gap decomposition.
    fig=plt.figure(figsize=(7,4.6));gs=fig.add_gridspec(2,6,hspace=.5,wspace=1.2)
    for j,(metric,label) in enumerate(zip(METRICS,LABELS)):
        ax=fig.add_subplot(gs[0,j*2:(j+1)*2])
        vals=[temporal[metric][time]["absolute"]["values"]for time in TIMES]
        pairpoints(ax,vals,r"$|P-O|$" if j==0 else "");ax.set_title(label);ax.set_ylim(bottom=0)
        if j==2:fig.legend(*ax.get_legend_handles_labels(),ncol=6,fontsize=7,loc="upper center",bbox_to_anchor=(.52,1.035))
    for j,time in enumerate(TIMES):
        ax=fig.add_subplot(gs[1,j*3:(j+1)*3]);sub=[r for r in pairs if r['time']==time]
        x=np.arange(5)
        ax.bar(x-.15,[float(r['ALIGNED_accuracy_delta']) for r in sub],width=.3,color="#007a8a",label=r"$\Delta$ ALIGNED")
        ax.bar(x+.15,[float(r['WRONG_accuracy_delta']) for r in sub],width=.3,color="#d05c42",label=r"$\Delta$ WRONG")
        ax.scatter(x,[float(r['G_wrong_signed'])for r in sub],marker="D",c="black",s=13,label=r"$\Delta G_{wrong}$")
        refzero(ax);ax.set(xticks=x,xticklabels=SEEDS,xlabel="Training seed",title=["Decomposition at tail entry","Decomposition at completion"][j],ylim=(-.13,.13))
        if j==0:ax.set_ylabel("Development: P minus O");ax.legend(ncol=3,fontsize=6,loc="lower left")
    save(fig,"fig3_temporal_cue")
    # 4: direct P/O comparison and phase-aligned seed context on common axes.
    fig,axes=plt.subplots(1,3,figsize=(7,2.8),sharey=True)
    pairpoints(axes[0],[geometry[t]['paired_PO']['values']for t in TIMES],r"Stage-2 spatial $D=1-\mathrm{CKA}$")
    axes[0].set_title("Paired histories")
    for ax,time,title in zip(axes[1:],TIMES,["Tail-entry context","Final context"]):
        for j,kind in enumerate(['paired_PO','within_P','within_O','unmatched_PO']):
            v=geometry[time][kind]['values'];ax.scatter(np.linspace(j-.15,j+.15,len(v)),v,c=COLORS[j],s=12,alpha=.8)
            ax.plot([j-.22,j+.22],[np.mean(v)]*2,c='black',lw=.9)
        ax.set(xticks=range(4),xticklabels=['P/O','P/P','O/O','P/O\nunmatched'],title=title)
        ax.tick_params(axis='x',labelsize=6.5)
    axes[0].set_ylim(0,.18);fig.tight_layout();save(fig,'fig4_geometry')
    # 5: functional non-identity, with seed-pair context, not a null test.
    fig,axes=plt.subplots(1,3,figsize=(7,2.9));kinds=['paired_PO','within_P','within_O'];names=['P/O','P/P','O/O']
    for ax,metric,ylabel in [(axes[0],'disagreement','Prediction disagreement (%)'),(axes[2],'error_jaccard','Error-set Jaccard overlap')]:
        for j,k in enumerate(kinds):
            v=np.array(functional['CLEAN'][k][metric]['values'])*(100 if metric=='disagreement' else 1)
            ax.scatter(np.linspace(j-.13,j+.13,len(v)),v,c=COLORS[j],s=16)
            ax.plot([j-.23,j+.23],[v.mean()]*2,c='black',lw=.9)
        ax.set(xticks=range(3),xticklabels=names,ylabel=ylabel,ylim=(0,35 if metric=='disagreement' else 1))
    bottom=np.zeros(3)
    for field,label,color in [('both_correct','Both correct','#719f80'),('a_correct_b_wrong','Only A correct','#007a8a'),('b_correct_a_wrong','Only B correct','#d05c42'),('both_wrong','Both wrong','#b9b1cb')]:
        vals=np.array([functional['CLEAN'][k][field]['mean']for k in kinds])*100
        axes[1].bar(range(3),vals,bottom=bottom,color=color,label=label,width=.65);bottom+=vals
    axes[1].set(xticks=range(3),xticklabels=names,ylabel='Mean fraction of test images (%)',ylim=(0,100))
    axes[1].legend(loc='upper center',bbox_to_anchor=(.5,-.28),ncol=2,fontsize=6)
    for ax in axes:ax.set_xlabel('Compared models A/B')
    fig.tight_layout();save(fig,'fig5_functional')
    # 6: only actually measured per-epoch clean-development curves.
    fig,axes=plt.subplots(1,2,figsize=(7,2.5))
    for arm in [P,O]:
        for seed in SEEDS:
            h=[r for r in hist if r['arm']==arm and int(r['seed'])==seed and int(r['relative_epoch'])>=-40]
            for ax,field,scale in [(axes[0],'CLEAN_dev_accuracy',100),(axes[1],'CLEAN_dev_cross_entropy',1)]:
                ax.plot([int(r['relative_epoch'])for r in h],[float(r[field])*scale for r in h],color=ARM_COLORS[arm],lw=.65,alpha=.65,label=('Progressive' if arm==P else 'One-shot')if seed==SEEDS[0]else None)
    axes[0].set(ylabel='CLEAN development accuracy (%)',ylim=(0,100));axes[1].set(ylabel='CLEAN development CE (nats)',ylim=(0,None))
    for ax in axes:ax.axvline(0,c='.4',ls=':',lw=.8);ax.set(xlabel='Epoch relative to common-tail entry',xlim=(-40,80))
    axes[0].legend();fig.tight_layout();save(fig,'fig6_learning')
    # Additional schedule/exposure plots for the appendix.
    fig,axes=plt.subplots(1,3,figsize=(7,2.6))
    for arm in [P,O]:
        for seed in SEEDS:
            h=[r for r in hist if r['arm']==arm and int(r['seed'])==seed and int(r['relative_epoch'])>=-40]
            for ax,field in zip(axes,['learning_rate','blocks_after_epoch','added_stage4_age_epochs']):
                valid=[r for r in h if r[field]!=''];ax.plot([int(r['relative_epoch'])for r in valid],[float(r[field])for r in valid],color=ARM_COLORS[arm],alpha=.65,lw=.65,label=('Progressive'if arm==P else 'One-shot')if seed==11 else None)
    for ax,label in zip(axes,['Learning rate','Active blocks after epoch','Newest block age (epochs)']):
        ax.set(ylabel=label,xlabel='Epoch relative to tail entry',xlim=(-40,80),ylim=(0,None));ax.axvline(0,c='.4',ls=':',lw=.8)
    axes[0].legend();fig.tight_layout();save(fig,'fig7_optimization_schedule')
    fig,axes=plt.subplots(1,2,figsize=(7,2.5))
    for ax,field,label in zip(axes,['block_epochs','total_full_depth_epochs'],['Block-epochs (not FLOPs)','Total full-depth epochs']):
        for j,arm in enumerate([P,O]):
            v=[float(r[field])for r in exposure if r['arm']==arm];ax.scatter(np.arange(5)+(j-.5)*.14,v,c=ARM_COLORS[arm],s=20,label='Progressive'if arm==P else 'One-shot')
        ax.set(xticks=range(5),xticklabels=SEEDS,xlabel='Training seed',ylabel=label,ylim=(0,None))
    axes[0].legend();fig.tight_layout();save(fig,'fig8_exposure')
    print('Generated 8 vector PDF figures and 8 PNG previews from stored summaries.')


if __name__=='__main__':main()
