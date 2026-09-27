"""Obtain official CIFAR-100 train/meta only; never unlock the test loader."""
import argparse
from pathlib import Path
import sys
REPO=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(REPO/'src'))
from data import prepare_cifar100

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work-dir',type=Path,default=REPO/'runs/reproduction')
    args=parser.parse_args()
    result=prepare_cifar100(args.work_dir/'data/raw',download=True)
    print('Verified official archive; train/meta prepared; test_opened:',result['test_opened'])

if __name__=='__main__':main()
