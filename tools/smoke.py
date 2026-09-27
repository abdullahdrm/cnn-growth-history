"""Small synthetic validation; no training, data download or experiment writes."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import torch
import numpy as np
from model import DynamicCifarResNet
from metrics import linear_cka_direct_small

torch.set_num_threads(1)
torch.manual_seed(907)
model = DynamicCifarResNet().eval()
x = torch.randn(2, 3, 32, 32)
with torch.no_grad():
    before = model(x).clone()
    for stage in range(1, 5):
        model.grow(stage, fixed_x=x)
    after = model(x)
torch.testing.assert_close(before, after, atol=1e-5, rtol=1e-5)
assert after.shape == (2, 100)
features=np.random.default_rng(907).normal(size=(12,8))
assert abs(linear_cka_direct_small(features,features)-1)<1e-12
print('PASS: synthetic forward shape, four identity insertions and CKA; no training')
