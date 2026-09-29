"""Regenerate scientific final summaries from compact recorded data; no models."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from run_analysis import stats,SEEDS,P,O
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    with (a.results/'final_metrics.csv').open() as f:rows=list(csv.DictReader(f))
    lookup={(int(r['seed']),r['arm']):r for r in rows}
    fields=['CLEAN_accuracy','ALIGNED_accuracy','INDEPENDENT_accuracy','WRONG_accuracy','S_true','G_wrong','wrong_superclass_attraction','CLEAN_cross_entropy','G_clean','flip_rate']
    final={}
    for k in fields:
        final[k]={'arms':{m:stats([float(lookup[s,m][k]) for s in SEEDS]) for m in dict.fromkeys(r['arm'] for r in rows)},'paired':stats([float(lookup[s,P][k])-float(lookup[s,O][k]) for s in SEEDS])}
    screens={}
    for k,margin in [('S_true',.02),('G_wrong',.02),('wrong_superclass_attraction',.03)]:
        d=final[k]['paired'];consistent=sum(np.sign(v)==np.sign(d['mean']) for v in d['values'])
        screens[k]=bool(abs(d['mean'])>=margin and consistent>=4)
    with (a.results/'analysis_revision/v2/representation_pairs.csv').open() as f:reps=list(csv.DictReader(f))
    # Endpoint labels are preserved by the analysis pipeline.
    end=[r for r in reps if r['time']=='final_tail']
    assert len(end)==45, 'Expected final paired and seed-context geometry'
    ref=np.mean([np.mean([float(r['D']) for r in end if r['kind']==g]) for g in ['within_P','within_O']])
    paired=[float(r['D']) for r in end if r['kind']=='paired_PO']
    representation=bool(np.mean(paired)-ref>=.02 and sum(v>ref for v in paired)>=4)
    result={'final_endpoints':final,'prespecified_final_behavior_separation':any(screens.values()),'prespecified_final_representation_separation':representation,'behavior_components':screens,'stage2_paired_D':stats(paired),'stage2_symmetric_reference':float(ref)}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('Regenerated final scientific quantities from compact data; no training.')
if __name__=='__main__':main()
