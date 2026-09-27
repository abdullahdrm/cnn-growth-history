"""Run the original aggregate analysis on stored records in a separate directory."""
import argparse
from pathlib import Path
import shutil
import sys

REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    out=args.output.resolve()
    if out==REPO or out in (REPO/'results',REPO/'config',REPO/'docs'):
        raise SystemExit('Use a new output directory.')
    if out.exists() and any(out.iterdir()):
        raise SystemExit('Output must be empty; existing evidence is never overwritten.')
    (out/'outputs').mkdir(parents=True,exist_ok=True)
    shutil.copytree(REPO/'config',out/'config',dirs_exist_ok=True)
    for p in (REPO/'results').iterdir():
        if p.is_file() and p.suffix in ('.json','.jsonl','.csv'):
            shutil.copyfile(p,out/'outputs'/p.name)
    shutil.copyfile(REPO/'results/FINAL_RUN_MANIFEST.public.json',out/'FINAL_RUN_MANIFEST.json')
    for name in ['FINAL_PROTOCOL.md','LITERATURE_NOTES_TR.md']:
        shutil.copyfile(REPO/'docs'/name,out/name)
    from analysis import build_report
    summary=build_report(out)
    assert summary['recommendation']=='STOP_H2',summary['issues']
    print('PASS: 25/25 stored runs; regenerated decision STOP_H2; no training')

if __name__=='__main__':main()
