"""Independently reproduce prediction comparisons from compact numeric arrays."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import numpy as np

SEEDS=[11,22,33,44,55]
P,O='PROGRESSIVE_P5','ONE_SHOT_P5'

def recompute(archive, output, reference=None):
    archive,output=Path(archive),Path(output);output.mkdir(parents=True,exist_ok=True)
    comparisons=[('paired_PO',f'{s}_{P}',f'{s}_{O}') for s in SEEDS]
    for arm,kind in [(P,'within_P'),(O,'within_O')]:
        comparisons.extend((kind,f'{a}_{arm}',f'{b}_{arm}') for a,b in itertools.combinations(SEEDS,2))
    rows=[]
    with np.load(archive,allow_pickle=False) as data:
        assert all(data[k].dtype.kind in 'iu' for k in data.files)
        y=data['targets'];assert len(y)==10000 and len(np.unique(data['sample_ids']))==len(y)
        for condition in ['CLEAN','WRONG']:
            for kind,a,b in comparisons:
                pa,pb=data[a+'__'+condition],data[b+'__'+condition]
                ea,eb=pa!=y,pb!=y
                row={'condition':condition,'kind':kind,'a':a,'b':b,'n':len(y),
                     'disagreement':float(np.mean(pa!=pb)),
                     'both_correct':float(np.mean(~ea & ~eb)),
                     'a_correct_b_wrong':float(np.mean(~ea & eb)),
                     'b_correct_a_wrong':float(np.mean(ea & ~eb)),
                     'both_wrong':float(np.mean(ea & eb)),
                     'both_wrong_different_predictions':float(np.mean(ea & eb & (pa!=pb))),
                     'error_jaccard':float(np.count_nonzero(ea & eb)/np.count_nonzero(ea | eb))}
                rows.append(row)
    error=0.
    if reference:
        with Path(reference).open() as f:old=list(csv.DictReader(f))
        lookup={(r['condition'],r['kind'],r['a'],r['b']):r for r in old}
        assert len(lookup)==len(rows)
        for r in rows:
            q=lookup[r['condition'],r['kind'],r['a'],r['b']]
            for k in list(r)[4:]:error=max(error,abs(float(r[k])-float(q[k])))
        assert error<1e-12,error
    with (output/'functional_pairs.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    report={'archive_sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'pairs':len(rows),'maximum_reference_difference':error,
            'no_model_execution':True,'status':'PASS'}
    (output/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--predictions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--reference',type=Path);a=p.parse_args();recompute(a.predictions,a.output,a.reference)
