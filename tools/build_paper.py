"""Compile both manuscript variants without executing scientific code."""
import argparse
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--paper-root', type=Path, default=Path(__file__).resolve().parents[1] / 'paper')
    args = parser.parse_args()
    paper = args.paper_root.resolve()
    build = paper / 'build'
    build.mkdir(exist_ok=True)
    for source, target in [('main.tex', 'growth_history_tmlr_anonymous.pdf'),
                           ('preprint.tex', 'growth_history_preprint.pdf')]:
        if not (paper / source).exists():
            continue
        subprocess.run(['tectonic', '-X', 'compile', '--keep-logs', '--keep-intermediates',
                        '--outdir', str(build), source], cwd=paper, check=True)
        shutil.copyfile(build / Path(source).with_suffix('.pdf'), build / target)
        print(target, (build / target).stat().st_size)


if __name__ == '__main__':
    main()
