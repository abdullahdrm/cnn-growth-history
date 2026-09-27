"""Run the original experiment in an explicitly separate reproduction directory."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument('--work-dir', type=Path, default=REPO/'runs/reproduction')
    args, remaining = parser.parse_known_args()
    work = args.work_dir.resolve()
    protected = [REPO, *(REPO/name for name in ('results','config','src','paper','docs','tests','tools','figures','audit'))]
    if any(work == p or p in work.parents for p in protected[1:]) or work == REPO:
        raise SystemExit('Choose a separate work directory, for example runs/reproduction.')
    if not ('--help' in remaining or '-h' in remaining):
        (work/'config').mkdir(parents=True,exist_ok=True)
        candidate=work/'config/final_candidate_config.json'
        if not candidate.exists():
            shutil.copyfile(REPO/'config/final_candidate_config.json',candidate)
    env=os.environ.copy()
    env['CNN_GROWTH_RUN_ROOT']=str(work)
    env['PYTHONPATH']=str(REPO/'src')
    env.setdefault('MPLCONFIGDIR',str(work/'mplconfig'))
    result=subprocess.run([sys.executable,str(REPO/'src/run_final.py'),*remaining],cwd=REPO,env=env)
    raise SystemExit(result.returncode)

if __name__=='__main__':
    main()
