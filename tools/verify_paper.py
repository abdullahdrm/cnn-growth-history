"""Recompute manuscript aggregates and screen decisions from stored observations.

No model imports, training, downloads, or official-test access. This checks
aggregate records; it is not a replacement for the archived logits/Gram audit.
"""
import argparse
import hashlib
import itertools
import json
import re
from pathlib import Path

import numpy as np
from scipy.stats import t

SEEDS = [11, 22, 33, 44, 55]
P, O = 'PROGRESSIVE_P5', 'ONE_SHOT_P5'


def read(path):
    return json.loads(path.read_text())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-root', type=Path, required=True)
    parser.add_argument('--paper-root', type=Path, required=True)
    parser.add_argument('--audit-dir', type=Path, required=True)
    args = parser.parse_args()
    root, paper, auditdir = args.data_root, args.paper_root, args.audit_dir
    hash_checks = 0
    if (root/'FILE_SHA256.json').exists():
        for relative, expected in read(root/'FILE_SHA256.json').items():
            path = (root/relative).resolve()
            assert path.is_relative_to(root.resolve()), 'Unsafe manifest path'
            assert hashlib.sha256(path.read_bytes()).hexdigest() == expected, relative
            hash_checks += 1
    auditdir.mkdir(parents=True, exist_ok=True)
    result = root / ('results' if (root / 'results/evaluations.json').exists() else 'outputs')
    mp = root / 'FINAL_RUN_MANIFEST.json'
    if not mp.exists():
        mp = result / 'FINAL_RUN_MANIFEST.public.json'
    manifest, ev, rep, dev, cfg = [read(p) for p in [mp, result/'evaluations.json',
        result/'representations.json', result/'development_behavior.json', root/'config/final_locked_config.json']]
    numbers = read(paper/'paper_numbers.json')
    checks = []
    extra = []
    def check(label, observed, expected, tol=1e-11):
        error = float(np.max(np.abs(np.asarray(observed)-np.asarray(expected))))
        checks.append({'claim': label, 'maximum_error': error, 'tolerance': tol, 'passed': error <= tol})
        if error > tol:
            raise AssertionError((label, observed, expected))
    def stats(label, values, stored, independent=True):
        a = np.asarray(values, dtype=float)
        check(label+' values', stored['values'], a)
        for k,v in [('mean',a.mean()),('sd',a.std(ddof=1)),('min',a.min()),('max',a.max())]:
            check(label+' '+k,stored[k],v)
        if independent:
            half=t.ppf(.975,len(a)-1)*a.std(ddof=1)/np.sqrt(len(a))
            check(label+' CI',stored['ci95'],[a.mean()-half,a.mean()+half])
        else:
            assert 'ci95' not in stored, 'Dependent seed pairs must not have an iid t interval'
    def val(run, metric):
        if '.' in metric:
            a,b=metric.split('.');return ev[run][a][b]
        return ev[run][metric]
    assert len(ev)==25 and manifest['status']=='COMPLETE'
    assert hashlib.sha256(json.dumps(cfg,sort_keys=True,allow_nan=False).encode()).hexdigest()==manifest['config_hash']
    for metric, methods in numbers['behavior'].items():
        for method, summary in methods.items():
            stats(f'{method} {metric}',[val(f'{s}_{method}',metric) for s in SEEDS],summary)
        stats('paired '+metric,[val(f'{s}_{P}',metric)-val(f'{s}_{O}',metric) for s in SEEDS],numbers['paired_differences'][metric])
    for metric, endpoints in numbers['temporal'].items():
        for endpoint, summary in endpoints.items():
            stats('development '+metric+' '+endpoint,
                  [dev[f'{s}_{P}/{endpoint}'][metric]-dev[f'{s}_{O}/{endpoint}'][metric] for s in SEEDS],summary)
    # Verify the actual LaTeX macro text, not only its companion JSON.
    texmacros=dict(re.findall(r'\\newcommand\{\\(\w+)\}\{([^}]+)\}',(paper/'tables/numbers.tex').read_text()))
    for key,value in numbers['macros'].items():
        decimals=3 if key.startswith('Clean') else 5
        check('LaTeX macro '+key,float(texmacros[key]),value,.5*10**(-decimals)+1e-12)
    for row in numbers['geometry']:
        pairs=[r for r in rep['pairs'] if r['endpoint']==row['endpoint'] and r['layout']==row['layout']]
        def distance(a,b):
            return next(r['D'] for r in pairs if {r['a'],r['b']}=={a,b})
        stats('geometry paired '+row['endpoint']+'/'+row['layout'],
              [distance(f'{s}_{P}',f'{s}_{O}') for s in SEEDS],row['paired'])
        for method,summary in row['within'].items():
            stats('geometry within '+method+' '+row['endpoint']+'/'+row['layout'],
                  [distance(f'{s}_{method}',f'{u}_{method}') for s,u in itertools.combinations(SEEDS,2)],summary,False)
        check('symmetric reference '+row['endpoint']+'/'+row['layout'],row['reference'],
              (row['within'][P]['mean']+row['within'][O]['mean'])/2)
    for row in numbers['compute']:
        run=manifest['runs'][f"{row['seed']}_{row['method']}"]
        check('block epochs',row['block_epochs'],sum(sum(h['architecture']) for h in run['history']),0)
        full=run['epoch']-run['tail_start'] if row['method']==P else run['epoch']-run['growth_events'][0]['epoch'] if row['method']==O else run['epoch'] if row['method'].startswith('DEEP') else 0
        check('full depth epochs',row['full_depth_epochs'],full,0)
        check('physical wall time',row['physical_wall_hours'],run['wall_seconds']/3600)
    def claim(label,source,value,decimals=5):
        display=f'{value:.{decimals}f}'
        error=abs(float(display)-value)
        extra.append({'claim':label,'source':source,'value':value,'paper_value':display,
                      'absolute_difference':error,'rounding_tolerance':.5*10**(-decimals)+1e-12})
    behavior_pass=False
    for metric,margin in cfg['analysis']['behavior_margins'].items():
        ds=np.array([val(f'{s}_{P}',metric)-val(f'{s}_{O}',metric) for s in SEEDS])
        count=int(np.sum(ds*np.sign(ds.mean())>0))
        passed=abs(ds.mean())>=margin and count>=4
        behavior_pass |= passed
        claim(metric+' mean','evaluations.json: paired '+metric,float(ds.mean()))
        claim(metric+' same-sign seeds','evaluations.json: sign of paired '+metric,count,0)
        claim(metric+' screen margin','final_locked_config.json: analysis.behavior_margins.'+metric,margin,2)
    primary=next(r for r in numbers['geometry'] if r['endpoint']=='stage2' and r['layout']=='spatial')
    above=sum(v>primary['reference'] for v in primary['paired']['values'])
    excess=primary['paired']['mean']-primary['reference']
    representation_pass=excess>=.02 and above>=4
    assert not behavior_pass and not representation_pass
    original_summary=read(result/'final_summary.json')
    assert original_summary['recommendation']=='STOP_H2'
    claim('Primary reference','representations.json: symmetric within-P/O stage2 spatial D',primary['reference'])
    claim('Primary excess','representations.json: paired mean minus reference',excess)
    claim('Paired seeds above reference','representations.json: stage2 spatial pairs',above,0)
    for metric in ['G_clean','CLEAN.cross_entropy','INDEPENDENT.cross_entropy','WRONG.cross_entropy']:
        row=numbers['paired_differences'][metric]
        claim('Secondary difference '+metric,'evaluations.json: paired '+metric,row['mean'])
        for side,v in zip(['lower','upper'],row['ci95']):claim(metric+' CI '+side,'evaluations.json: paired t95 df4',v)
    for method in cfg['methods']:
        claim(method+' clean percent','evaluations.json: CLEAN.accuracy mean x100',numbers['behavior']['CLEAN.accuracy'][method]['mean']*100,3)
    claim('Clean gap percentage points','evaluations.json: paired CLEAN.accuracy mean x100',numbers['paired_differences']['CLEAN.accuracy']['mean']*100,3)
    for row in numbers['geometry']:
        for group,summary in [('paired',row['paired']),*row['within'].items()]:
            for field in ['mean','sd','min','max']:
                claim(f"Geometry {row['endpoint']}/{row['layout']} {group} {field}",
                      'representations.json: pairs filtered by endpoint/layout and run IDs',summary[field])
    for s in SEEDS:
        run=manifest['runs'][f'{s}_{P}']
        for event in run['growth_events']:
            assert not event['forced_growth'] and event['natural_plateau']
            claim(f'Seed {s} insertion epoch','FINAL_RUN_MANIFEST: growth_events.epoch',event['epoch'],0)
        claim(f'Seed {s} final epoch','FINAL_RUN_MANIFEST: epoch',run['epoch'],0)
    claim('Physical training/development hours','FINAL_RUN_MANIFEST: sum runs.wall_seconds /3600',sum(r['wall_seconds'] for r in manifest['runs'].values())/3600,3)
    ledger=result/'budget_ledger.jsonl'
    if ledger.exists():
        records=[json.loads(line) for line in ledger.read_text().splitlines()]
        claim('Inclusive completed invocation hours','budget_ledger.jsonl: event=invocation wall_seconds /3600',sum(r['wall_seconds'] for r in records if r['event']=='invocation')/3600,3)
    # Verify the hand-typeset palette against locked RGB arrays.
    palette=[]
    for line in (paper/'appendix.tex').read_text().splitlines():
        if re.match(r'^\d+&\d+&\d+&\d+&\d+',line):
            vals=[int(x) for x in re.findall(r'\d+',line)]
            palette.extend([(vals[0],vals[1:4]),(vals[4],vals[5:8])])
    assert len(palette)==20
    for i,rgb in sorted(palette):
        check(f'LaTeX palette {i}',rgb,cfg['cue']['palette_rgb_uint8'][i],0)
        for channel,value in zip('RGB',rgb):claim(f'Palette {i} {channel}',f'final_locked_config.json: cue.palette_rgb_uint8[{i}]',value,0)
    # Retain all original displayed entries, and extend coverage to text/ranges.
    recorded=read(paper/'numeric_audit.json')
    for row in recorded+extra:
        error=abs(float(row['paper_value'])-row['value'])
        assert error<=row['rounding_tolerance'],row
    audit=recorded+extra
    (auditdir/'numeric_checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    (auditdir/'numeric_claims.json').write_text(json.dumps(audit,indent=2)+'\n')
    lines=['# Manuscript numerical audit','','Aggregate records independently recomputed; no training or model evaluation.',
           '',f'Aggregate checks: {len(checks)} PASS. Displayed rounding checks: {len(audit)} PASS.',
           'Decision: STOP_H2. Behavioral screen: false. Representation screen: false.',
           '', '| Claim | Stored source field/row | Manuscript value | Decimals | Absolute error | Check |',
           '|---|---|---:|---:|---:|---|']
    for r in audit:
        decimals=len(str(r['paper_value']).split('.')[1]) if '.' in str(r['paper_value']) else 0
        lines.append(f"| {r['claim']} | `{r['source']}` | {r['paper_value']} | {decimals} | {r['absolute_difference']:.3g} | PASS |")
    lines+=['','Source locations: `results/` in the distribution mirrors the original `outputs/`; the public manifest is a sanitized copy.','See EVIDENCE_LEDGER.md for protocol constants, figure mappings, historical audit claims, and limits of this aggregate audit.']
    (auditdir/'MANUSCRIPT_NUMERIC_AUDIT.md').write_text('\n'.join(lines)+'\n')
    result={'status':'PASS','aggregate_checks':len(checks),'rounding_checks':len(audit),'recommendation':'STOP_H2',
            'behavior_screen':False,'representation_screen':False,'new_scientific_training':False,
            'distributed_file_hash_checks':hash_checks}
    (auditdir/'numeric_audit_summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))


if __name__=='__main__':
    main()
