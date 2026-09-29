"""Exploratory control contrasts from recorded scalar measurements; no models."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np
from run_analysis import ARMS, METRICS, SEEDS, TIMES, P, O, stats


def analyze(root, out, final_metrics=None):
    root, out = Path(root), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    inputs = {}
    def rows(name):
        p = Path(final_metrics) if name=='final_metrics.csv' and final_metrics else root/name
        inputs[name] = hashlib.sha256(p.read_bytes()).hexdigest()
        with p.open() as f: return list(csv.DictReader(f))
    def save(name, data):
        (out/name).write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    def csvsave(name, data):
        with (out/name).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n'); w.writeheader(); w.writerows(data)
    final, dev, hist = rows('final_metrics.csv'), rows('development_metrics.csv'), rows('optimization_history.csv')
    F={(int(r['seed']),r['arm']):r for r in final}
    D={(int(r['seed']),r['arm'],r['time']):r for r in dev}
    temporal, raw = {}, []
    for a,b in itertools.combinations(ARMS,2):
        pair=a+' minus '+b; temporal[pair]={}
        for metric in METRICS:
            temporal[pair][metric]={}
            for time in TIMES:
                d=[float(D[s,a,time][metric])-float(D[s,b,time][metric]) for s in SEEDS]
                temporal[pair][metric][time]={'signed':stats(d),'absolute':stats(np.abs(d))}
                for seed,x in zip(SEEDS,d):raw.append({'arm_a':a,'arm_b':b,'metric':metric,'time':time,'seed':seed,'signed':x,'absolute':abs(x),'status':'exploratory_contrast'})
    csvsave('temporal_arm_pairs.csv',raw);save('temporal_arm_pairs.json',temporal)
    controls,raw={},[]
    for a,b in [(O,ARMS[3]),(P,ARMS[2]),(O,ARMS[2]),(P,ARMS[3])]:
        pair=a+' minus '+b;controls[pair]={}
        status='prespecified_secondary_comparison' if (a,b)==(O,ARMS[3]) else 'exploratory_context'
        for metric in ['CLEAN_accuracy','CLEAN_cross_entropy',*METRICS]:
            d=[float(F[s,a][metric])-float(F[s,b][metric]) for s in SEEDS]
            controls[pair][metric]={**stats(d),'positive':int((np.array(d)>0).sum()),'negative':int((np.array(d)<0).sum()),'status':status}
            for seed,x in zip(SEEDS,d):raw.append({'arm_a':a,'arm_b':b,'metric':metric,'seed':seed,'difference':x,'status':status})
    csvsave('control_contrasts.csv',raw);save('control_contrasts.json',controls)
    H={(int(r['seed']),r['arm'],int(r['relative_epoch'])):r for r in hist}
    windows={}
    for name,epochs in [('entry_inclusive',list(range(-10,1))),('final_five',list(range(76,81)))]:
        per_seed=[float(np.mean([abs(float(H[s,P,e]['CLEAN_dev_accuracy'])-float(H[s,O,e]['CLEAN_dev_accuracy'])) for e in epochs])) for s in SEEDS]
        windows[name]={'relative_epochs':epochs,'mean_absolute_PO_accuracy':stats(per_seed),
                       'within_window_sd':{arm:[float(np.std([float(H[s,arm,e]['CLEAN_dev_accuracy']) for e in epochs],ddof=1)) for s in SEEDS] for arm in [P,O]}}
    windows['interpretation']='Exploratory serially dependent learning windows, not a pure SGD-noise estimate; seed is the unit of replication.'
    save('optimization_windows.json',windows)
    save('control_analysis_metadata.json',{'version':2,'inputs_sha256':inputs,'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'outputs_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in out.iterdir() if p.name in ['control_contrasts.csv','control_contrasts.json','temporal_arm_pairs.csv','temporal_arm_pairs.json','optimization_windows.json']},
      'temporal_control_contrasts':'Exploratory, based on prespecified two-endpoint measurements',
      'training_executed':False,'model_forward_pass_executed':False})
    print('Derived all ten temporal arm comparisons and four final control contrasts from recorded values.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--final-metrics',type=Path);a=p.parse_args();analyze(a.results,a.output,a.final_metrics)
