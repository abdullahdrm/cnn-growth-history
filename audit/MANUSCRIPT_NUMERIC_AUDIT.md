# Manuscript numerical audit

Aggregate records independently recomputed; no training or model evaluation.

Aggregate checks: 802 PASS. Displayed rounding checks: 627 PASS.
Decision: STOP_H2. Behavioral screen: false. Representation screen: false.

| Claim | Stored source field/row | Manuscript value | Decimals | Absolute error | Check |
|---|---|---:|---:|---:|---|
| Table2 CLEAN.accuracy PROGRESSIVE_P5 mean | `evaluations[*].CLEAN.accuracy; five-seed mean` | 0.7149 | 4 | 4e-05 | PASS |
| Table2 CLEAN.accuracy PROGRESSIVE_P5 SD | `evaluations[*].CLEAN.accuracy; sample SD` | 0.0021 | 4 | 1.6e-05 | PASS |
| Table2 CLEAN.accuracy ONE_SHOT_P5 mean | `evaluations[*].CLEAN.accuracy; five-seed mean` | 0.7144 | 4 | 2e-05 | PASS |
| Table2 CLEAN.accuracy ONE_SHOT_P5 SD | `evaluations[*].CLEAN.accuracy; sample SD` | 0.0011 | 4 | 7.7e-06 | PASS |
| Table2 CLEAN.accuracy delta | `paired evaluations.CLEAN.accuracy` | 0.0005 | 4 | 2e-05 | PASS |
| CI CLEAN.accuracy low | `paired t95 df4 CLEAN.accuracy` | -0.0025 | 4 | 4.08e-05 | PASS |
| CI CLEAN.accuracy high | `paired t95 df4 CLEAN.accuracy` | 0.0035 | 4 | 7.83e-07 | PASS |
| Table2 CLEAN.cross_entropy PROGRESSIVE_P5 mean | `evaluations[*].CLEAN.cross_entropy; five-seed mean` | 1.2269 | 4 | 3.14e-05 | PASS |
| Table2 CLEAN.cross_entropy PROGRESSIVE_P5 SD | `evaluations[*].CLEAN.cross_entropy; sample SD` | 0.0101 | 4 | 1.98e-05 | PASS |
| Table2 CLEAN.cross_entropy ONE_SHOT_P5 mean | `evaluations[*].CLEAN.cross_entropy; five-seed mean` | 1.2089 | 4 | 2.32e-05 | PASS |
| Table2 CLEAN.cross_entropy ONE_SHOT_P5 SD | `evaluations[*].CLEAN.cross_entropy; sample SD` | 0.0095 | 4 | 4.06e-06 | PASS |
| Table2 CLEAN.cross_entropy delta | `paired evaluations.CLEAN.cross_entropy` | 0.0181 | 4 | 4.53e-05 | PASS |
| CI CLEAN.cross_entropy low | `paired t95 df4 CLEAN.cross_entropy` | 0.0017 | 4 | 1.71e-05 | PASS |
| CI CLEAN.cross_entropy high | `paired t95 df4 CLEAN.cross_entropy` | 0.0344 | 4 | 7.82e-06 | PASS |
| Table2 ALIGNED.accuracy PROGRESSIVE_P5 mean | `evaluations[*].ALIGNED.accuracy; five-seed mean` | 0.8215 | 4 | 4e-05 | PASS |
| Table2 ALIGNED.accuracy PROGRESSIVE_P5 SD | `evaluations[*].ALIGNED.accuracy; sample SD` | 0.0036 | 4 | 3.73e-05 | PASS |
| Table2 ALIGNED.accuracy ONE_SHOT_P5 mean | `evaluations[*].ALIGNED.accuracy; five-seed mean` | 0.8235 | 4 | 1.11e-16 | PASS |
| Table2 ALIGNED.accuracy ONE_SHOT_P5 SD | `evaluations[*].ALIGNED.accuracy; sample SD` | 0.0025 | 4 | 1e-05 | PASS |
| Table2 ALIGNED.accuracy delta | `paired evaluations.ALIGNED.accuracy` | -0.0020 | 4 | 4e-05 | PASS |
| CI ALIGNED.accuracy low | `paired t95 df4 ALIGNED.accuracy` | -0.0068 | 4 | 2.05e-05 | PASS |
| CI ALIGNED.accuracy high | `paired t95 df4 ALIGNED.accuracy` | 0.0027 | 4 | 4.05e-05 | PASS |
| Table2 ALIGNED.cross_entropy PROGRESSIVE_P5 mean | `evaluations[*].ALIGNED.cross_entropy; five-seed mean` | 0.7233 | 4 | 3.02e-05 | PASS |
| Table2 ALIGNED.cross_entropy PROGRESSIVE_P5 SD | `evaluations[*].ALIGNED.cross_entropy; sample SD` | 0.0082 | 4 | 2.44e-06 | PASS |
| Table2 ALIGNED.cross_entropy ONE_SHOT_P5 mean | `evaluations[*].ALIGNED.cross_entropy; five-seed mean` | 0.7098 | 4 | 5.25e-06 | PASS |
| Table2 ALIGNED.cross_entropy ONE_SHOT_P5 SD | `evaluations[*].ALIGNED.cross_entropy; sample SD` | 0.0117 | 4 | 4.98e-05 | PASS |
| Table2 ALIGNED.cross_entropy delta | `paired evaluations.ALIGNED.cross_entropy` | 0.0135 | 4 | 3.54e-05 | PASS |
| CI ALIGNED.cross_entropy low | `paired t95 df4 ALIGNED.cross_entropy` | -0.0029 | 4 | 3.22e-06 | PASS |
| CI ALIGNED.cross_entropy high | `paired t95 df4 ALIGNED.cross_entropy` | 0.0298 | 4 | 2.59e-05 | PASS |
| Table2 INDEPENDENT.accuracy PROGRESSIVE_P5 mean | `evaluations[*].INDEPENDENT.accuracy; five-seed mean` | 0.6985 | 4 | 4e-05 | PASS |
| Table2 INDEPENDENT.accuracy PROGRESSIVE_P5 SD | `evaluations[*].INDEPENDENT.accuracy; sample SD` | 0.0020 | 4 | 3.58e-05 | PASS |
| Table2 INDEPENDENT.accuracy ONE_SHOT_P5 mean | `evaluations[*].INDEPENDENT.accuracy; five-seed mean` | 0.6992 | 4 | 4e-05 | PASS |
| Table2 INDEPENDENT.accuracy ONE_SHOT_P5 SD | `evaluations[*].INDEPENDENT.accuracy; sample SD` | 0.0020 | 4 | 1.94e-05 | PASS |
| Table2 INDEPENDENT.accuracy delta | `paired evaluations.INDEPENDENT.accuracy` | -0.0007 | 4 | 3.26e-17 | PASS |
| CI INDEPENDENT.accuracy low | `paired t95 df4 INDEPENDENT.accuracy` | -0.0044 | 4 | 1.36e-05 | PASS |
| CI INDEPENDENT.accuracy high | `paired t95 df4 INDEPENDENT.accuracy` | 0.0030 | 4 | 1.36e-05 | PASS |
| Table2 INDEPENDENT.cross_entropy PROGRESSIVE_P5 mean | `evaluations[*].INDEPENDENT.cross_entropy; five-seed mean` | 1.3049 | 4 | 5.13e-06 | PASS |
| Table2 INDEPENDENT.cross_entropy PROGRESSIVE_P5 SD | `evaluations[*].INDEPENDENT.cross_entropy; sample SD` | 0.0056 | 4 | 9.44e-06 | PASS |
| Table2 INDEPENDENT.cross_entropy ONE_SHOT_P5 mean | `evaluations[*].INDEPENDENT.cross_entropy; five-seed mean` | 1.2830 | 4 | 2.78e-05 | PASS |
| Table2 INDEPENDENT.cross_entropy ONE_SHOT_P5 SD | `evaluations[*].INDEPENDENT.cross_entropy; sample SD` | 0.0051 | 4 | 4.17e-05 | PASS |
| Table2 INDEPENDENT.cross_entropy delta | `paired evaluations.INDEPENDENT.cross_entropy` | 0.0219 | 4 | 2.26e-05 | PASS |
| CI INDEPENDENT.cross_entropy low | `paired t95 df4 INDEPENDENT.cross_entropy` | 0.0142 | 4 | 1.52e-05 | PASS |
| CI INDEPENDENT.cross_entropy high | `paired t95 df4 INDEPENDENT.cross_entropy` | 0.0296 | 4 | 3.01e-05 | PASS |
| Table2 WRONG.accuracy PROGRESSIVE_P5 mean | `evaluations[*].WRONG.accuracy; five-seed mean` | 0.6756 | 4 | 4e-05 | PASS |
| Table2 WRONG.accuracy PROGRESSIVE_P5 SD | `evaluations[*].WRONG.accuracy; sample SD` | 0.0024 | 4 | 2.24e-05 | PASS |
| Table2 WRONG.accuracy ONE_SHOT_P5 mean | `evaluations[*].WRONG.accuracy; five-seed mean` | 0.6786 | 4 | 1.11e-16 | PASS |
| Table2 WRONG.accuracy ONE_SHOT_P5 SD | `evaluations[*].WRONG.accuracy; sample SD` | 0.0027 | 4 | 8.35e-06 | PASS |
| Table2 WRONG.accuracy delta | `paired evaluations.WRONG.accuracy` | -0.0030 | 4 | 4e-05 | PASS |
| CI WRONG.accuracy low | `paired t95 df4 WRONG.accuracy` | -0.0079 | 4 | 1.34e-05 | PASS |
| CI WRONG.accuracy high | `paired t95 df4 WRONG.accuracy` | 0.0020 | 4 | 3.34e-05 | PASS |
| Table2 WRONG.cross_entropy PROGRESSIVE_P5 mean | `evaluations[*].WRONG.cross_entropy; five-seed mean` | 1.4169 | 4 | 2.76e-05 | PASS |
| Table2 WRONG.cross_entropy PROGRESSIVE_P5 SD | `evaluations[*].WRONG.cross_entropy; sample SD` | 0.0106 | 4 | 2.19e-05 | PASS |
| Table2 WRONG.cross_entropy ONE_SHOT_P5 mean | `evaluations[*].WRONG.cross_entropy; five-seed mean` | 1.3967 | 4 | 3.52e-05 | PASS |
| Table2 WRONG.cross_entropy ONE_SHOT_P5 SD | `evaluations[*].WRONG.cross_entropy; sample SD` | 0.0091 | 4 | 3.79e-05 | PASS |
| Table2 WRONG.cross_entropy delta | `paired evaluations.WRONG.cross_entropy` | 0.0201 | 4 | 3.73e-05 | PASS |
| CI WRONG.cross_entropy low | `paired t95 df4 WRONG.cross_entropy` | 0.0064 | 4 | 4.77e-06 | PASS |
| CI WRONG.cross_entropy high | `paired t95 df4 WRONG.cross_entropy` | 0.0339 | 4 | 3.03e-05 | PASS |
| Table2 S_true PROGRESSIVE_P5 mean | `evaluations[*].S_true; five-seed mean` | 0.1626 | 4 | 3.87e-05 | PASS |
| Table2 S_true PROGRESSIVE_P5 SD | `evaluations[*].S_true; sample SD` | 0.0028 | 4 | 4.61e-05 | PASS |
| Table2 S_true ONE_SHOT_P5 mean | `evaluations[*].S_true; five-seed mean` | 0.1619 | 4 | 1.92e-05 | PASS |
| Table2 S_true ONE_SHOT_P5 SD | `evaluations[*].S_true; sample SD` | 0.0035 | 4 | 8.25e-06 | PASS |
| Table2 S_true delta | `paired evaluations.S_true` | 0.0007 | 4 | 1.95e-05 | PASS |
| CI S_true low | `paired t95 df4 S_true` | -0.0045 | 4 | 2.57e-05 | PASS |
| CI S_true high | `paired t95 df4 S_true` | 0.0060 | 4 | 3.53e-05 | PASS |
| Table2 G_wrong PROGRESSIVE_P5 mean | `evaluations[*].G_wrong; five-seed mean` | 0.1458 | 4 | 2e-05 | PASS |
| Table2 G_wrong PROGRESSIVE_P5 SD | `evaluations[*].G_wrong; sample SD` | 0.0024 | 4 | 1.53e-05 | PASS |
| Table2 G_wrong ONE_SHOT_P5 mean | `evaluations[*].G_wrong; five-seed mean` | 0.1449 | 4 | 2.78e-17 | PASS |
| Table2 G_wrong ONE_SHOT_P5 SD | `evaluations[*].G_wrong; sample SD` | 0.0040 | 4 | 8.12e-06 | PASS |
| Table2 G_wrong delta | `paired evaluations.G_wrong` | 0.0009 | 4 | 2e-05 | PASS |
| CI G_wrong low | `paired t95 df4 G_wrong` | -0.0022 | 4 | 2.28e-05 | PASS |
| CI G_wrong high | `paired t95 df4 G_wrong` | 0.0040 | 4 | 1.72e-05 | PASS |
| Table2 G_clean PROGRESSIVE_P5 mean | `evaluations[*].G_clean; five-seed mean` | 0.0393 | 4 | 0 | PASS |
| Table2 G_clean PROGRESSIVE_P5 SD | `evaluations[*].G_clean; sample SD` | 0.0029 | 4 | 1.3e-05 | PASS |
| Table2 G_clean ONE_SHOT_P5 mean | `evaluations[*].G_clean; five-seed mean` | 0.0358 | 4 | 2e-05 | PASS |
| Table2 G_clean ONE_SHOT_P5 SD | `evaluations[*].G_clean; sample SD` | 0.0021 | 4 | 3.1e-06 | PASS |
| Table2 G_clean delta | `paired evaluations.G_clean` | 0.0035 | 4 | 2e-05 | PASS |
| CI G_clean low | `paired t95 df4 G_clean` | 0.0006 | 4 | 2.45e-05 | PASS |
| CI G_clean high | `paired t95 df4 G_clean` | 0.0064 | 4 | 1.55e-05 | PASS |
| Table2 flip_rate PROGRESSIVE_P5 mean | `evaluations[*].flip_rate; five-seed mean` | 0.2122 | 4 | 2e-05 | PASS |
| Table2 flip_rate PROGRESSIVE_P5 SD | `evaluations[*].flip_rate; sample SD` | 0.0019 | 4 | 4.47e-06 | PASS |
| Table2 flip_rate ONE_SHOT_P5 mean | `evaluations[*].flip_rate; five-seed mean` | 0.2115 | 4 | 2.78e-17 | PASS |
| Table2 flip_rate ONE_SHOT_P5 SD | `evaluations[*].flip_rate; sample SD` | 0.0019 | 4 | 3.59e-05 | PASS |
| Table2 flip_rate delta | `paired evaluations.flip_rate` | 0.0007 | 4 | 2e-05 | PASS |
| CI flip_rate low | `paired t95 df4 flip_rate` | -0.0035 | 4 | 1.81e-05 | PASS |
| CI flip_rate high | `paired t95 df4 flip_rate` | 0.0049 | 4 | 2.19e-05 | PASS |
| Table2 wrong_superclass_attraction PROGRESSIVE_P5 mean | `evaluations[*].wrong_superclass_attraction; five-seed mean` | 0.0963 | 4 | 2e-05 | PASS |
| Table2 wrong_superclass_attraction PROGRESSIVE_P5 SD | `evaluations[*].wrong_superclass_attraction; sample SD` | 0.0017 | 4 | 1.57e-05 | PASS |
| Table2 wrong_superclass_attraction ONE_SHOT_P5 mean | `evaluations[*].wrong_superclass_attraction; five-seed mean` | 0.0979 | 4 | 2e-05 | PASS |
| Table2 wrong_superclass_attraction ONE_SHOT_P5 SD | `evaluations[*].wrong_superclass_attraction; sample SD` | 0.0021 | 4 | 4.41e-05 | PASS |
| Table2 wrong_superclass_attraction delta | `paired evaluations.wrong_superclass_attraction` | -0.0016 | 4 | 4e-05 | PASS |
| CI wrong_superclass_attraction low | `paired t95 df4 wrong_superclass_attraction` | -0.0051 | 4 | 2.27e-05 | PASS |
| CI wrong_superclass_attraction high | `paired t95 df4 wrong_superclass_attraction` | 0.0020 | 4 | 2.73e-06 | PASS |
| Table3 Paired P/O mean | `representations.pairs stage2/spatial` | 0.01929 | 5 | 3.54e-06 | PASS |
| Table3 Paired P/O sd | `representations.pairs stage2/spatial` | 0.00204 | 5 | 4.88e-06 | PASS |
| Table3 Within P mean | `representations.pairs stage2/spatial` | 0.02849 | 5 | 8.45e-07 | PASS |
| Table3 Within P sd | `representations.pairs stage2/spatial` | 0.00229 | 5 | 1.17e-06 | PASS |
| Table3 Within O mean | `representations.pairs stage2/spatial` | 0.02602 | 5 | 3.77e-06 | PASS |
| Table3 Within O sd | `representations.pairs stage2/spatial` | 0.00138 | 5 | 1.03e-07 | PASS |
| Table3 Within deep-random mean | `representations.pairs stage2/spatial` | 0.02212 | 5 | 2.27e-06 | PASS |
| Table3 Within deep-random sd | `representations.pairs stage2/spatial` | 0.00214 | 5 | 1.39e-06 | PASS |
| Table3 Within deep-zerores mean | `representations.pairs stage2/spatial` | 0.02519 | 5 | 3.84e-06 | PASS |
| Table3 Within deep-zerores sd | `representations.pairs stage2/spatial` | 0.00087 | 5 | 3.78e-06 | PASS |
| Appendix 11_PROGRESSIVE_P5 CLEAN accuracy | `evaluations.11_PROGRESSIVE_P5.CLEAN.accuracy` | 0.7115 | 4 | 0 | PASS |
| Appendix 11_PROGRESSIVE_P5 ALIGNED accuracy | `evaluations.11_PROGRESSIVE_P5.ALIGNED.accuracy` | 0.8175 | 4 | 0 | PASS |
| Appendix 11_PROGRESSIVE_P5 INDEPENDENT accuracy | `evaluations.11_PROGRESSIVE_P5.INDEPENDENT.accuracy` | 0.6962 | 4 | 0 | PASS |
| Appendix 11_PROGRESSIVE_P5 WRONG accuracy | `evaluations.11_PROGRESSIVE_P5.WRONG.accuracy` | 0.6744 | 4 | 0 | PASS |
| Appendix 11_PROGRESSIVE_P5 S_true | `evaluations.11_PROGRESSIVE_P5.S_true` | 0.1613 | 4 | 4.96e-05 | PASS |
| Appendix 11_PROGRESSIVE_P5 flip_rate | `evaluations.11_PROGRESSIVE_P5.flip_rate` | 0.2127 | 4 | 0 | PASS |
| Appendix 11_PROGRESSIVE_P5 wrong_superclass_attraction | `evaluations.11_PROGRESSIVE_P5.wrong_superclass_attraction` | 0.0968 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 CLEAN accuracy | `evaluations.11_ONE_SHOT_P5.CLEAN.accuracy` | 0.7143 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 ALIGNED accuracy | `evaluations.11_ONE_SHOT_P5.ALIGNED.accuracy` | 0.8252 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 INDEPENDENT accuracy | `evaluations.11_ONE_SHOT_P5.INDEPENDENT.accuracy` | 0.7022 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 WRONG accuracy | `evaluations.11_ONE_SHOT_P5.WRONG.accuracy` | 0.6812 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 S_true | `evaluations.11_ONE_SHOT_P5.S_true` | 0.1587 | 4 | 2.36e-05 | PASS |
| Appendix 11_ONE_SHOT_P5 flip_rate | `evaluations.11_ONE_SHOT_P5.flip_rate` | 0.2107 | 4 | 0 | PASS |
| Appendix 11_ONE_SHOT_P5 wrong_superclass_attraction | `evaluations.11_ONE_SHOT_P5.wrong_superclass_attraction` | 0.0946 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM CLEAN accuracy | `evaluations.11_DEEP_FROM_START_RANDOM.CLEAN.accuracy` | 0.7199 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM ALIGNED accuracy | `evaluations.11_DEEP_FROM_START_RANDOM.ALIGNED.accuracy` | 0.8197 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM INDEPENDENT accuracy | `evaluations.11_DEEP_FROM_START_RANDOM.INDEPENDENT.accuracy` | 0.7067 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM WRONG accuracy | `evaluations.11_DEEP_FROM_START_RANDOM.WRONG.accuracy` | 0.6815 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM S_true | `evaluations.11_DEEP_FROM_START_RANDOM.S_true` | 0.1548 | 4 | 3.07e-05 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM flip_rate | `evaluations.11_DEEP_FROM_START_RANDOM.flip_rate` | 0.2069 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_RANDOM wrong_superclass_attraction | `evaluations.11_DEEP_FROM_START_RANDOM.wrong_superclass_attraction` | 0.0892 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES CLEAN accuracy | `evaluations.11_DEEP_FROM_START_ZERORES.CLEAN.accuracy` | 0.7111 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES ALIGNED accuracy | `evaluations.11_DEEP_FROM_START_ZERORES.ALIGNED.accuracy` | 0.8194 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES INDEPENDENT accuracy | `evaluations.11_DEEP_FROM_START_ZERORES.INDEPENDENT.accuracy` | 0.6970 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES WRONG accuracy | `evaluations.11_DEEP_FROM_START_ZERORES.WRONG.accuracy` | 0.6730 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES S_true | `evaluations.11_DEEP_FROM_START_ZERORES.S_true` | 0.1624 | 4 | 2.37e-05 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES flip_rate | `evaluations.11_DEEP_FROM_START_ZERORES.flip_rate` | 0.2171 | 4 | 0 | PASS |
| Appendix 11_DEEP_FROM_START_ZERORES wrong_superclass_attraction | `evaluations.11_DEEP_FROM_START_ZERORES.wrong_superclass_attraction` | 0.0997 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE CLEAN accuracy | `evaluations.11_SHALLOW_CONTINUE.CLEAN.accuracy` | 0.6991 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE ALIGNED accuracy | `evaluations.11_SHALLOW_CONTINUE.ALIGNED.accuracy` | 0.8213 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE INDEPENDENT accuracy | `evaluations.11_SHALLOW_CONTINUE.INDEPENDENT.accuracy` | 0.6821 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE WRONG accuracy | `evaluations.11_SHALLOW_CONTINUE.WRONG.accuracy` | 0.6509 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE S_true | `evaluations.11_SHALLOW_CONTINUE.S_true` | 0.1809 | 4 | 1.72e-05 | PASS |
| Appendix 11_SHALLOW_CONTINUE flip_rate | `evaluations.11_SHALLOW_CONTINUE.flip_rate` | 0.2460 | 4 | 0 | PASS |
| Appendix 11_SHALLOW_CONTINUE wrong_superclass_attraction | `evaluations.11_SHALLOW_CONTINUE.wrong_superclass_attraction` | 0.1215 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 CLEAN accuracy | `evaluations.22_PROGRESSIVE_P5.CLEAN.accuracy` | 0.7156 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 ALIGNED accuracy | `evaluations.22_PROGRESSIVE_P5.ALIGNED.accuracy` | 0.8266 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 INDEPENDENT accuracy | `evaluations.22_PROGRESSIVE_P5.INDEPENDENT.accuracy` | 0.6984 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 WRONG accuracy | `evaluations.22_PROGRESSIVE_P5.WRONG.accuracy` | 0.6790 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 S_true | `evaluations.22_PROGRESSIVE_P5.S_true` | 0.1664 | 4 | 4.72e-05 | PASS |
| Appendix 22_PROGRESSIVE_P5 flip_rate | `evaluations.22_PROGRESSIVE_P5.flip_rate` | 0.2121 | 4 | 0 | PASS |
| Appendix 22_PROGRESSIVE_P5 wrong_superclass_attraction | `evaluations.22_PROGRESSIVE_P5.wrong_superclass_attraction` | 0.0962 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 CLEAN accuracy | `evaluations.22_ONE_SHOT_P5.CLEAN.accuracy` | 0.7127 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 ALIGNED accuracy | `evaluations.22_ONE_SHOT_P5.ALIGNED.accuracy` | 0.8238 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 INDEPENDENT accuracy | `evaluations.22_ONE_SHOT_P5.INDEPENDENT.accuracy` | 0.6979 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 WRONG accuracy | `evaluations.22_ONE_SHOT_P5.WRONG.accuracy` | 0.6755 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 S_true | `evaluations.22_ONE_SHOT_P5.S_true` | 0.1659 | 4 | 3.91e-05 | PASS |
| Appendix 22_ONE_SHOT_P5 flip_rate | `evaluations.22_ONE_SHOT_P5.flip_rate` | 0.2105 | 4 | 0 | PASS |
| Appendix 22_ONE_SHOT_P5 wrong_superclass_attraction | `evaluations.22_ONE_SHOT_P5.wrong_superclass_attraction` | 0.0990 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM CLEAN accuracy | `evaluations.22_DEEP_FROM_START_RANDOM.CLEAN.accuracy` | 0.7176 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM ALIGNED accuracy | `evaluations.22_DEEP_FROM_START_RANDOM.ALIGNED.accuracy` | 0.8195 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM INDEPENDENT accuracy | `evaluations.22_DEEP_FROM_START_RANDOM.INDEPENDENT.accuracy` | 0.7064 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM WRONG accuracy | `evaluations.22_DEEP_FROM_START_RANDOM.WRONG.accuracy` | 0.6852 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM S_true | `evaluations.22_DEEP_FROM_START_RANDOM.S_true` | 0.1528 | 4 | 2.77e-05 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM flip_rate | `evaluations.22_DEEP_FROM_START_RANDOM.flip_rate` | 0.2008 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_RANDOM wrong_superclass_attraction | `evaluations.22_DEEP_FROM_START_RANDOM.wrong_superclass_attraction` | 0.0852 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES CLEAN accuracy | `evaluations.22_DEEP_FROM_START_ZERORES.CLEAN.accuracy` | 0.7159 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES ALIGNED accuracy | `evaluations.22_DEEP_FROM_START_ZERORES.ALIGNED.accuracy` | 0.8280 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES INDEPENDENT accuracy | `evaluations.22_DEEP_FROM_START_ZERORES.INDEPENDENT.accuracy` | 0.7044 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES WRONG accuracy | `evaluations.22_DEEP_FROM_START_ZERORES.WRONG.accuracy` | 0.6806 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES S_true | `evaluations.22_DEEP_FROM_START_ZERORES.S_true` | 0.1662 | 4 | 2.12e-05 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES flip_rate | `evaluations.22_DEEP_FROM_START_ZERORES.flip_rate` | 0.2144 | 4 | 0 | PASS |
| Appendix 22_DEEP_FROM_START_ZERORES wrong_superclass_attraction | `evaluations.22_DEEP_FROM_START_ZERORES.wrong_superclass_attraction` | 0.0978 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE CLEAN accuracy | `evaluations.22_SHALLOW_CONTINUE.CLEAN.accuracy` | 0.6962 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE ALIGNED accuracy | `evaluations.22_SHALLOW_CONTINUE.ALIGNED.accuracy` | 0.8239 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE INDEPENDENT accuracy | `evaluations.22_SHALLOW_CONTINUE.INDEPENDENT.accuracy` | 0.6828 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE WRONG accuracy | `evaluations.22_SHALLOW_CONTINUE.WRONG.accuracy` | 0.6561 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE S_true | `evaluations.22_SHALLOW_CONTINUE.S_true` | 0.1796 | 4 | 2.11e-05 | PASS |
| Appendix 22_SHALLOW_CONTINUE flip_rate | `evaluations.22_SHALLOW_CONTINUE.flip_rate` | 0.2410 | 4 | 0 | PASS |
| Appendix 22_SHALLOW_CONTINUE wrong_superclass_attraction | `evaluations.22_SHALLOW_CONTINUE.wrong_superclass_attraction` | 0.1144 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 CLEAN accuracy | `evaluations.33_PROGRESSIVE_P5.CLEAN.accuracy` | 0.7156 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 ALIGNED accuracy | `evaluations.33_PROGRESSIVE_P5.ALIGNED.accuracy` | 0.8217 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 INDEPENDENT accuracy | `evaluations.33_PROGRESSIVE_P5.INDEPENDENT.accuracy` | 0.7008 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 WRONG accuracy | `evaluations.33_PROGRESSIVE_P5.WRONG.accuracy` | 0.6774 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 S_true | `evaluations.33_PROGRESSIVE_P5.S_true` | 0.1600 | 4 | 3.28e-05 | PASS |
| Appendix 33_PROGRESSIVE_P5 flip_rate | `evaluations.33_PROGRESSIVE_P5.flip_rate` | 0.2100 | 4 | 0 | PASS |
| Appendix 33_PROGRESSIVE_P5 wrong_superclass_attraction | `evaluations.33_PROGRESSIVE_P5.wrong_superclass_attraction` | 0.0946 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 CLEAN accuracy | `evaluations.33_ONE_SHOT_P5.CLEAN.accuracy` | 0.7154 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 ALIGNED accuracy | `evaluations.33_ONE_SHOT_P5.ALIGNED.accuracy` | 0.8229 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 INDEPENDENT accuracy | `evaluations.33_ONE_SHOT_P5.INDEPENDENT.accuracy` | 0.6995 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 WRONG accuracy | `evaluations.33_ONE_SHOT_P5.WRONG.accuracy` | 0.6812 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 S_true | `evaluations.33_ONE_SHOT_P5.S_true` | 0.1629 | 4 | 3.26e-05 | PASS |
| Appendix 33_ONE_SHOT_P5 flip_rate | `evaluations.33_ONE_SHOT_P5.flip_rate` | 0.2118 | 4 | 0 | PASS |
| Appendix 33_ONE_SHOT_P5 wrong_superclass_attraction | `evaluations.33_ONE_SHOT_P5.wrong_superclass_attraction` | 0.0971 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM CLEAN accuracy | `evaluations.33_DEEP_FROM_START_RANDOM.CLEAN.accuracy` | 0.7194 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM ALIGNED accuracy | `evaluations.33_DEEP_FROM_START_RANDOM.ALIGNED.accuracy` | 0.8244 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM INDEPENDENT accuracy | `evaluations.33_DEEP_FROM_START_RANDOM.INDEPENDENT.accuracy` | 0.7055 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM WRONG accuracy | `evaluations.33_DEEP_FROM_START_RANDOM.WRONG.accuracy` | 0.6815 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM S_true | `evaluations.33_DEEP_FROM_START_RANDOM.S_true` | 0.1575 | 4 | 3.73e-06 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM flip_rate | `evaluations.33_DEEP_FROM_START_RANDOM.flip_rate` | 0.2089 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_RANDOM wrong_superclass_attraction | `evaluations.33_DEEP_FROM_START_RANDOM.wrong_superclass_attraction` | 0.0942 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES CLEAN accuracy | `evaluations.33_DEEP_FROM_START_ZERORES.CLEAN.accuracy` | 0.7165 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES ALIGNED accuracy | `evaluations.33_DEEP_FROM_START_ZERORES.ALIGNED.accuracy` | 0.8232 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES INDEPENDENT accuracy | `evaluations.33_DEEP_FROM_START_ZERORES.INDEPENDENT.accuracy` | 0.7017 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES WRONG accuracy | `evaluations.33_DEEP_FROM_START_ZERORES.WRONG.accuracy` | 0.6805 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES S_true | `evaluations.33_DEEP_FROM_START_ZERORES.S_true` | 0.1615 | 4 | 4.02e-05 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES flip_rate | `evaluations.33_DEEP_FROM_START_ZERORES.flip_rate` | 0.2102 | 4 | 0 | PASS |
| Appendix 33_DEEP_FROM_START_ZERORES wrong_superclass_attraction | `evaluations.33_DEEP_FROM_START_ZERORES.wrong_superclass_attraction` | 0.0937 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE CLEAN accuracy | `evaluations.33_SHALLOW_CONTINUE.CLEAN.accuracy` | 0.7001 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE ALIGNED accuracy | `evaluations.33_SHALLOW_CONTINUE.ALIGNED.accuracy` | 0.8196 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE INDEPENDENT accuracy | `evaluations.33_SHALLOW_CONTINUE.INDEPENDENT.accuracy` | 0.6804 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE WRONG accuracy | `evaluations.33_SHALLOW_CONTINUE.WRONG.accuracy` | 0.6534 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE S_true | `evaluations.33_SHALLOW_CONTINUE.S_true` | 0.1787 | 4 | 3.2e-05 | PASS |
| Appendix 33_SHALLOW_CONTINUE flip_rate | `evaluations.33_SHALLOW_CONTINUE.flip_rate` | 0.2407 | 4 | 0 | PASS |
| Appendix 33_SHALLOW_CONTINUE wrong_superclass_attraction | `evaluations.33_SHALLOW_CONTINUE.wrong_superclass_attraction` | 0.1190 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 CLEAN accuracy | `evaluations.44_PROGRESSIVE_P5.CLEAN.accuracy` | 0.7149 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 ALIGNED accuracy | `evaluations.44_PROGRESSIVE_P5.ALIGNED.accuracy` | 0.8188 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 INDEPENDENT accuracy | `evaluations.44_PROGRESSIVE_P5.INDEPENDENT.accuracy` | 0.7002 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 WRONG accuracy | `evaluations.44_PROGRESSIVE_P5.WRONG.accuracy` | 0.6736 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 S_true | `evaluations.44_PROGRESSIVE_P5.S_true` | 0.1647 | 4 | 3.74e-05 | PASS |
| Appendix 44_PROGRESSIVE_P5 flip_rate | `evaluations.44_PROGRESSIVE_P5.flip_rate` | 0.2151 | 4 | 0 | PASS |
| Appendix 44_PROGRESSIVE_P5 wrong_superclass_attraction | `evaluations.44_PROGRESSIVE_P5.wrong_superclass_attraction` | 0.0989 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 CLEAN accuracy | `evaluations.44_ONE_SHOT_P5.CLEAN.accuracy` | 0.7154 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 ALIGNED accuracy | `evaluations.44_ONE_SHOT_P5.ALIGNED.accuracy` | 0.8196 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 INDEPENDENT accuracy | `evaluations.44_ONE_SHOT_P5.INDEPENDENT.accuracy` | 0.6997 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 WRONG accuracy | `evaluations.44_ONE_SHOT_P5.WRONG.accuracy` | 0.6789 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 S_true | `evaluations.44_ONE_SHOT_P5.S_true` | 0.1579 | 4 | 4.41e-05 | PASS |
| Appendix 44_ONE_SHOT_P5 flip_rate | `evaluations.44_ONE_SHOT_P5.flip_rate` | 0.2099 | 4 | 0 | PASS |
| Appendix 44_ONE_SHOT_P5 wrong_superclass_attraction | `evaluations.44_ONE_SHOT_P5.wrong_superclass_attraction` | 0.0985 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM CLEAN accuracy | `evaluations.44_DEEP_FROM_START_RANDOM.CLEAN.accuracy` | 0.7181 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM ALIGNED accuracy | `evaluations.44_DEEP_FROM_START_RANDOM.ALIGNED.accuracy` | 0.8235 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM INDEPENDENT accuracy | `evaluations.44_DEEP_FROM_START_RANDOM.INDEPENDENT.accuracy` | 0.7018 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM WRONG accuracy | `evaluations.44_DEEP_FROM_START_RANDOM.WRONG.accuracy` | 0.6816 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM S_true | `evaluations.44_DEEP_FROM_START_RANDOM.S_true` | 0.1559 | 4 | 3.9e-05 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM flip_rate | `evaluations.44_DEEP_FROM_START_RANDOM.flip_rate` | 0.2107 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_RANDOM wrong_superclass_attraction | `evaluations.44_DEEP_FROM_START_RANDOM.wrong_superclass_attraction` | 0.0895 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES CLEAN accuracy | `evaluations.44_DEEP_FROM_START_ZERORES.CLEAN.accuracy` | 0.7192 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES ALIGNED accuracy | `evaluations.44_DEEP_FROM_START_ZERORES.ALIGNED.accuracy` | 0.8305 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES INDEPENDENT accuracy | `evaluations.44_DEEP_FROM_START_ZERORES.INDEPENDENT.accuracy` | 0.7034 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES WRONG accuracy | `evaluations.44_DEEP_FROM_START_ZERORES.WRONG.accuracy` | 0.6818 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES S_true | `evaluations.44_DEEP_FROM_START_ZERORES.S_true` | 0.1641 | 4 | 3.34e-05 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES flip_rate | `evaluations.44_DEEP_FROM_START_ZERORES.flip_rate` | 0.2117 | 4 | 0 | PASS |
| Appendix 44_DEEP_FROM_START_ZERORES wrong_superclass_attraction | `evaluations.44_DEEP_FROM_START_ZERORES.wrong_superclass_attraction` | 0.0949 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE CLEAN accuracy | `evaluations.44_SHALLOW_CONTINUE.CLEAN.accuracy` | 0.6954 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE ALIGNED accuracy | `evaluations.44_SHALLOW_CONTINUE.ALIGNED.accuracy` | 0.8182 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE INDEPENDENT accuracy | `evaluations.44_SHALLOW_CONTINUE.INDEPENDENT.accuracy` | 0.6780 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE WRONG accuracy | `evaluations.44_SHALLOW_CONTINUE.WRONG.accuracy` | 0.6515 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE S_true | `evaluations.44_SHALLOW_CONTINUE.S_true` | 0.1781 | 4 | 1.27e-05 | PASS |
| Appendix 44_SHALLOW_CONTINUE flip_rate | `evaluations.44_SHALLOW_CONTINUE.flip_rate` | 0.2402 | 4 | 0 | PASS |
| Appendix 44_SHALLOW_CONTINUE wrong_superclass_attraction | `evaluations.44_SHALLOW_CONTINUE.wrong_superclass_attraction` | 0.1138 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 CLEAN accuracy | `evaluations.55_PROGRESSIVE_P5.CLEAN.accuracy` | 0.7171 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 ALIGNED accuracy | `evaluations.55_PROGRESSIVE_P5.ALIGNED.accuracy` | 0.8227 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 INDEPENDENT accuracy | `evaluations.55_PROGRESSIVE_P5.INDEPENDENT.accuracy` | 0.6971 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 WRONG accuracy | `evaluations.55_PROGRESSIVE_P5.WRONG.accuracy` | 0.6738 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 S_true | `evaluations.55_PROGRESSIVE_P5.S_true` | 0.1609 | 4 | 1.44e-05 | PASS |
| Appendix 55_PROGRESSIVE_P5 flip_rate | `evaluations.55_PROGRESSIVE_P5.flip_rate` | 0.2112 | 4 | 0 | PASS |
| Appendix 55_PROGRESSIVE_P5 wrong_superclass_attraction | `evaluations.55_PROGRESSIVE_P5.wrong_superclass_attraction` | 0.0951 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 CLEAN accuracy | `evaluations.55_ONE_SHOT_P5.CLEAN.accuracy` | 0.7143 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 ALIGNED accuracy | `evaluations.55_ONE_SHOT_P5.ALIGNED.accuracy` | 0.8260 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 INDEPENDENT accuracy | `evaluations.55_ONE_SHOT_P5.INDEPENDENT.accuracy` | 0.6969 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 WRONG accuracy | `evaluations.55_ONE_SHOT_P5.WRONG.accuracy` | 0.6762 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 S_true | `evaluations.55_ONE_SHOT_P5.S_true` | 0.1643 | 4 | 1.2e-05 | PASS |
| Appendix 55_ONE_SHOT_P5 flip_rate | `evaluations.55_ONE_SHOT_P5.flip_rate` | 0.2146 | 4 | 0 | PASS |
| Appendix 55_ONE_SHOT_P5 wrong_superclass_attraction | `evaluations.55_ONE_SHOT_P5.wrong_superclass_attraction` | 0.1002 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM CLEAN accuracy | `evaluations.55_DEEP_FROM_START_RANDOM.CLEAN.accuracy` | 0.7183 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM ALIGNED accuracy | `evaluations.55_DEEP_FROM_START_RANDOM.ALIGNED.accuracy` | 0.8209 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM INDEPENDENT accuracy | `evaluations.55_DEEP_FROM_START_RANDOM.INDEPENDENT.accuracy` | 0.7029 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM WRONG accuracy | `evaluations.55_DEEP_FROM_START_RANDOM.WRONG.accuracy` | 0.6849 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM S_true | `evaluations.55_DEEP_FROM_START_RANDOM.S_true` | 0.1564 | 4 | 1.4e-05 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM flip_rate | `evaluations.55_DEEP_FROM_START_RANDOM.flip_rate` | 0.2024 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_RANDOM wrong_superclass_attraction | `evaluations.55_DEEP_FROM_START_RANDOM.wrong_superclass_attraction` | 0.0902 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES CLEAN accuracy | `evaluations.55_DEEP_FROM_START_ZERORES.CLEAN.accuracy` | 0.7084 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES ALIGNED accuracy | `evaluations.55_DEEP_FROM_START_ZERORES.ALIGNED.accuracy` | 0.8206 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES INDEPENDENT accuracy | `evaluations.55_DEEP_FROM_START_ZERORES.INDEPENDENT.accuracy` | 0.6917 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES WRONG accuracy | `evaluations.55_DEEP_FROM_START_ZERORES.WRONG.accuracy` | 0.6729 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES S_true | `evaluations.55_DEEP_FROM_START_ZERORES.S_true` | 0.1641 | 4 | 2.79e-05 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES flip_rate | `evaluations.55_DEEP_FROM_START_ZERORES.flip_rate` | 0.2161 | 4 | 0 | PASS |
| Appendix 55_DEEP_FROM_START_ZERORES wrong_superclass_attraction | `evaluations.55_DEEP_FROM_START_ZERORES.wrong_superclass_attraction` | 0.0921 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE CLEAN accuracy | `evaluations.55_SHALLOW_CONTINUE.CLEAN.accuracy` | 0.6950 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE ALIGNED accuracy | `evaluations.55_SHALLOW_CONTINUE.ALIGNED.accuracy` | 0.8206 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE INDEPENDENT accuracy | `evaluations.55_SHALLOW_CONTINUE.INDEPENDENT.accuracy` | 0.6800 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE WRONG accuracy | `evaluations.55_SHALLOW_CONTINUE.WRONG.accuracy` | 0.6558 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE S_true | `evaluations.55_SHALLOW_CONTINUE.S_true` | 0.1810 | 4 | 3.17e-05 | PASS |
| Appendix 55_SHALLOW_CONTINUE flip_rate | `evaluations.55_SHALLOW_CONTINUE.flip_rate` | 0.2416 | 4 | 0 | PASS |
| Appendix 55_SHALLOW_CONTINUE wrong_superclass_attraction | `evaluations.55_SHALLOW_CONTINUE.wrong_superclass_attraction` | 0.1161 | 4 | 0 | PASS |
| Paired seed11 CLEAN.accuracy | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | -0.00280 | 5 | 2.47e-17 | PASS |
| Paired seed11 S_true | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | 0.00253 | 5 | 3.16e-06 | PASS |
| Paired seed11 G_wrong | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | -0.00090 | 5 | 1.19e-17 | PASS |
| Paired seed11 G_clean | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | 0.00400 | 5 | 3.47e-18 | PASS |
| Paired seed11 flip_rate | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | 0.00200 | 5 | 1.73e-18 | PASS |
| Paired seed11 wrong_superclass_attraction | `evaluations.11_PROGRESSIVE_P5 - 11_ONE_SHOT_P5` | 0.00220 | 5 | 6.51e-18 | PASS |
| Paired seed22 CLEAN.accuracy | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | 0.00290 | 5 | 1.39e-17 | PASS |
| Paired seed22 S_true | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | 0.00049 | 5 | 1.93e-06 | PASS |
| Paired seed22 G_wrong | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | -0.00070 | 5 | 3.39e-17 | PASS |
| Paired seed22 G_clean | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | -0.00060 | 5 | 4.5e-17 | PASS |
| Paired seed22 flip_rate | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | 0.00160 | 5 | 1.8e-17 | PASS |
| Paired seed22 wrong_superclass_attraction | `evaluations.22_PROGRESSIVE_P5 - 22_ONE_SHOT_P5` | -0.00280 | 5 | 1.08e-17 | PASS |
| Paired seed33 CLEAN.accuracy | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | 0.00020 | 5 | 2.2e-17 | PASS |
| Paired seed33 S_true | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | -0.00290 | 5 | 2.36e-07 | PASS |
| Paired seed33 G_wrong | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | 0.00260 | 5 | 4.68e-17 | PASS |
| Paired seed33 G_clean | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | 0.00400 | 5 | 3.47e-18 | PASS |
| Paired seed33 flip_rate | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | -0.00180 | 5 | 3.9e-18 | PASS |
| Paired seed33 wrong_superclass_attraction | `evaluations.33_PROGRESSIVE_P5 - 33_ONE_SHOT_P5` | -0.00250 | 5 | 2.17e-18 | PASS |
| Paired seed44 CLEAN.accuracy | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | -0.00050 | 5 | 5.59e-17 | PASS |
| Paired seed44 S_true | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | 0.00688 | 5 | 1.47e-06 | PASS |
| Paired seed44 G_wrong | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | 0.00450 | 5 | 5.12e-17 | PASS |
| Paired seed44 G_clean | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | 0.00480 | 5 | 8.41e-17 | PASS |
| Paired seed44 flip_rate | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | 0.00520 | 5 | 1.04e-17 | PASS |
| Paired seed44 wrong_superclass_attraction | `evaluations.44_PROGRESSIVE_P5 - 44_ONE_SHOT_P5` | 0.00040 | 5 | 2.44e-18 | PASS |
| Paired seed55 CLEAN.accuracy | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | 0.00280 | 5 | 8.63e-17 | PASS |
| Paired seed55 S_true | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | -0.00340 | 5 | 2.36e-06 | PASS |
| Paired seed55 G_wrong | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | -0.00090 | 5 | 9.91e-17 | PASS |
| Paired seed55 G_clean | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | 0.00520 | 5 | 1.73e-17 | PASS |
| Paired seed55 flip_rate | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | -0.00340 | 5 | 1.43e-17 | PASS |
| Paired seed55 wrong_superclass_attraction | `evaluations.55_PROGRESSIVE_P5 - 55_ONE_SHOT_P5` | -0.00510 | 5 | 6.94e-18 | PASS |
| Exposure seed11 PROGRESSIVE_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.11_PROGRESSIVE_P5.history / growth_events` | 891 | 0 | 0 | PASS |
| Exposure seed11 PROGRESSIVE_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.11_PROGRESSIVE_P5.history / growth_events` | 80 | 0 | 0 | PASS |
| Exposure seed11 ONE_SHOT_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.11_ONE_SHOT_P5.history / growth_events` | 932 | 0 | 0 | PASS |
| Exposure seed11 ONE_SHOT_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.11_ONE_SHOT_P5.history / growth_events` | 105 | 0 | 0 | PASS |
| Exposure seed22 PROGRESSIVE_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.22_PROGRESSIVE_P5.history / growth_events` | 961 | 0 | 0 | PASS |
| Exposure seed22 PROGRESSIVE_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.22_PROGRESSIVE_P5.history / growth_events` | 80 | 0 | 0 | PASS |
| Exposure seed22 ONE_SHOT_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.22_ONE_SHOT_P5.history / growth_events` | 1020 | 0 | 0 | PASS |
| Exposure seed22 ONE_SHOT_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.22_ONE_SHOT_P5.history / growth_events` | 112 | 0 | 0 | PASS |
| Exposure seed33 PROGRESSIVE_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.33_PROGRESSIVE_P5.history / growth_events` | 901 | 0 | 0 | PASS |
| Exposure seed33 PROGRESSIVE_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.33_PROGRESSIVE_P5.history / growth_events` | 80 | 0 | 0 | PASS |
| Exposure seed33 ONE_SHOT_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.33_ONE_SHOT_P5.history / growth_events` | 964 | 0 | 0 | PASS |
| Exposure seed33 ONE_SHOT_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.33_ONE_SHOT_P5.history / growth_events` | 112 | 0 | 0 | PASS |
| Exposure seed44 PROGRESSIVE_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.44_PROGRESSIVE_P5.history / growth_events` | 925 | 0 | 0 | PASS |
| Exposure seed44 PROGRESSIVE_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.44_PROGRESSIVE_P5.history / growth_events` | 80 | 0 | 0 | PASS |
| Exposure seed44 ONE_SHOT_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.44_ONE_SHOT_P5.history / growth_events` | 984 | 0 | 0 | PASS |
| Exposure seed44 ONE_SHOT_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.44_ONE_SHOT_P5.history / growth_events` | 108 | 0 | 0 | PASS |
| Exposure seed55 PROGRESSIVE_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.55_PROGRESSIVE_P5.history / growth_events` | 876 | 0 | 0 | PASS |
| Exposure seed55 PROGRESSIVE_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.55_PROGRESSIVE_P5.history / growth_events` | 80 | 0 | 0 | PASS |
| Exposure seed55 ONE_SHOT_P5 block_epochs | `FINAL_RUN_MANIFEST.runs.55_ONE_SHOT_P5.history / growth_events` | 940 | 0 | 0 | PASS |
| Exposure seed55 ONE_SHOT_P5 full_depth_epochs | `FINAL_RUN_MANIFEST.runs.55_ONE_SHOT_P5.history / growth_events` | 112 | 0 | 0 | PASS |
| Temporal seed11 S_true common_tail_start | `development_behavior.11_P/common_tail_start - 11_O/common_tail_start` | -0.02051 | 5 | 3.17e-06 | PASS |
| Temporal seed11 S_true final_tail | `development_behavior.11_P/final_tail - 11_O/final_tail` | -0.00284 | 5 | 4.5e-06 | PASS |
| Temporal seed11 G_wrong common_tail_start | `development_behavior.11_P/common_tail_start - 11_O/common_tail_start` | -0.01600 | 5 | 4.16e-17 | PASS |
| Temporal seed11 G_wrong final_tail | `development_behavior.11_P/final_tail - 11_O/final_tail` | -0.01160 | 5 | 5.55e-17 | PASS |
| Temporal seed11 wrong_superclass_attraction common_tail_start | `development_behavior.11_P/common_tail_start - 11_O/common_tail_start` | -0.00800 | 5 | 4.86e-17 | PASS |
| Temporal seed11 wrong_superclass_attraction final_tail | `development_behavior.11_P/final_tail - 11_O/final_tail` | -0.00420 | 5 | 4.34e-18 | PASS |
| Temporal seed22 S_true common_tail_start | `development_behavior.22_P/common_tail_start - 22_O/common_tail_start` | -0.04888 | 5 | 1.91e-06 | PASS |
| Temporal seed22 S_true final_tail | `development_behavior.22_P/final_tail - 22_O/final_tail` | 0.00655 | 5 | 2.05e-06 | PASS |
| Temporal seed22 G_wrong common_tail_start | `development_behavior.22_P/common_tail_start - 22_O/common_tail_start` | -0.05440 | 5 | 6.94e-18 | PASS |
| Temporal seed22 G_wrong final_tail | `development_behavior.22_P/final_tail - 22_O/final_tail` | 0.01600 | 5 | 9.71e-17 | PASS |
| Temporal seed22 wrong_superclass_attraction common_tail_start | `development_behavior.22_P/common_tail_start - 22_O/common_tail_start` | -0.01840 | 5 | 2.78e-17 | PASS |
| Temporal seed22 wrong_superclass_attraction final_tail | `development_behavior.22_P/final_tail - 22_O/final_tail` | 0.00760 | 5 | 4.34e-18 | PASS |
| Temporal seed33 S_true common_tail_start | `development_behavior.33_P/common_tail_start - 33_O/common_tail_start` | -0.04686 | 5 | 7.88e-07 | PASS |
| Temporal seed33 S_true final_tail | `development_behavior.33_P/final_tail - 33_O/final_tail` | 0.00015 | 5 | 2.1e-06 | PASS |
| Temporal seed33 G_wrong common_tail_start | `development_behavior.33_P/common_tail_start - 33_O/common_tail_start` | -0.06220 | 5 | 3.47e-17 | PASS |
| Temporal seed33 G_wrong final_tail | `development_behavior.33_P/final_tail - 33_O/final_tail` | 0.00720 | 5 | 9.54e-17 | PASS |
| Temporal seed33 wrong_superclass_attraction common_tail_start | `development_behavior.33_P/common_tail_start - 33_O/common_tail_start` | -0.13700 | 5 | 0 | PASS |
| Temporal seed33 wrong_superclass_attraction final_tail | `development_behavior.33_P/final_tail - 33_O/final_tail` | -0.00340 | 5 | 4.34e-19 | PASS |
| Temporal seed44 S_true common_tail_start | `development_behavior.44_P/common_tail_start - 44_O/common_tail_start` | -0.00511 | 5 | 3.01e-06 | PASS |
| Temporal seed44 S_true final_tail | `development_behavior.44_P/final_tail - 44_O/final_tail` | 0.00631 | 5 | 3.62e-06 | PASS |
| Temporal seed44 G_wrong common_tail_start | `development_behavior.44_P/common_tail_start - 44_O/common_tail_start` | 0.00960 | 5 | 1.73e-18 | PASS |
| Temporal seed44 G_wrong final_tail | `development_behavior.44_P/final_tail - 44_O/final_tail` | 0.01000 | 5 | 8.67e-18 | PASS |
| Temporal seed44 wrong_superclass_attraction common_tail_start | `development_behavior.44_P/common_tail_start - 44_O/common_tail_start` | 0.02100 | 5 | 1.73e-17 | PASS |
| Temporal seed44 wrong_superclass_attraction final_tail | `development_behavior.44_P/final_tail - 44_O/final_tail` | -0.00240 | 5 | 4.34e-19 | PASS |
| Temporal seed55 S_true common_tail_start | `development_behavior.55_P/common_tail_start - 55_O/common_tail_start` | -0.02260 | 5 | 1.3e-06 | PASS |
| Temporal seed55 S_true final_tail | `development_behavior.55_P/final_tail - 55_O/final_tail` | -0.00768 | 5 | 9.88e-08 | PASS |
| Temporal seed55 G_wrong common_tail_start | `development_behavior.55_P/common_tail_start - 55_O/common_tail_start` | -0.03200 | 5 | 2.78e-17 | PASS |
| Temporal seed55 G_wrong final_tail | `development_behavior.55_P/final_tail - 55_O/final_tail` | -0.00920 | 5 | 1.39e-17 | PASS |
| Temporal seed55 wrong_superclass_attraction common_tail_start | `development_behavior.55_P/common_tail_start - 55_O/common_tail_start` | -0.04600 | 5 | 4.16e-17 | PASS |
| Temporal seed55 wrong_superclass_attraction final_tail | `development_behavior.55_P/final_tail - 55_O/final_tail` | -0.00680 | 5 | 8.67e-19 | PASS |
| Text macro CleanP | `generated paper_numbers.json/macros/CleanP` | 71.494 | 3 | 0 | PASS |
| Text macro CleanO | `generated paper_numbers.json/macros/CleanO` | 71.442 | 3 | 1.42e-14 | PASS |
| Text macro DeltaS | `generated paper_numbers.json/macros/DeltaS` | 0.00072 | 5 | 4.71e-07 | PASS |
| Text macro DeltaG | `generated paper_numbers.json/macros/DeltaG` | 0.00092 | 5 | 9.65e-18 | PASS |
| Text macro DeltaAttraction | `generated paper_numbers.json/macros/DeltaAttraction` | -0.00156 | 5 | 3.04e-18 | PASS |
| Text macro PairedD | `generated paper_numbers.json/macros/PairedD` | 0.01929 | 5 | 3.54e-06 | PASS |
| Text macro SeedReference | `generated paper_numbers.json/macros/SeedReference` | 0.02725 | 5 | 2.69e-06 | PASS |
| Text macro DExcess | `generated paper_numbers.json/macros/DExcess` | -0.00796 | 5 | 8.43e-07 | PASS |
| Text macro DevSStart | `generated paper_numbers.json/macros/DevSStart` | -0.02879 | 5 | 1.25e-06 | PASS |
| Text macro DevSEnd | `generated paper_numbers.json/macros/DevSEnd` | 0.00050 | 5 | 1.23e-06 | PASS |
| Text macro DevGStart | `generated paper_numbers.json/macros/DevGStart` | -0.03100 | 5 | 6.94e-18 | PASS |
| Text macro DevGEnd | `generated paper_numbers.json/macros/DevGEnd` | 0.00248 | 5 | 1.56e-17 | PASS |
| Text macro DevAStart | `generated paper_numbers.json/macros/DevAStart` | -0.03768 | 5 | 6.94e-18 | PASS |
| Text macro DevAEnd | `generated paper_numbers.json/macros/DevAEnd` | -0.00184 | 5 | 0 | PASS |
| S_true mean | `evaluations.json: paired S_true` | 0.00072 | 5 | 4.71e-07 | PASS |
| S_true same-sign seeds | `evaluations.json: sign of paired S_true` | 3 | 0 | 0 | PASS |
| S_true screen margin | `final_locked_config.json: analysis.behavior_margins.S_true` | 0.02 | 2 | 0 | PASS |
| G_wrong mean | `evaluations.json: paired G_wrong` | 0.00092 | 5 | 9.65e-18 | PASS |
| G_wrong same-sign seeds | `evaluations.json: sign of paired G_wrong` | 2 | 0 | 0 | PASS |
| G_wrong screen margin | `final_locked_config.json: analysis.behavior_margins.G_wrong` | 0.02 | 2 | 0 | PASS |
| wrong_superclass_attraction mean | `evaluations.json: paired wrong_superclass_attraction` | -0.00156 | 5 | 3.04e-18 | PASS |
| wrong_superclass_attraction same-sign seeds | `evaluations.json: sign of paired wrong_superclass_attraction` | 3 | 0 | 0 | PASS |
| wrong_superclass_attraction screen margin | `final_locked_config.json: analysis.behavior_margins.wrong_superclass_attraction` | 0.03 | 2 | 0 | PASS |
| Primary reference | `representations.json: symmetric within-P/O stage2 spatial D` | 0.02725 | 5 | 2.69e-06 | PASS |
| Primary excess | `representations.json: paired mean minus reference` | -0.00796 | 5 | 8.43e-07 | PASS |
| Paired seeds above reference | `representations.json: stage2 spatial pairs` | 0 | 0 | 0 | PASS |
| Secondary difference G_clean | `evaluations.json: paired G_clean` | 0.00348 | 5 | 2.82e-17 | PASS |
| G_clean CI lower | `evaluations.json: paired t95 df4` | 0.00058 | 5 | 4.54e-06 | PASS |
| G_clean CI upper | `evaluations.json: paired t95 df4` | 0.00638 | 5 | 4.54e-06 | PASS |
| Secondary difference CLEAN.cross_entropy | `evaluations.json: paired CLEAN.cross_entropy` | 0.01805 | 5 | 4.65e-06 | PASS |
| CLEAN.cross_entropy CI lower | `evaluations.json: paired t95 df4` | 0.00172 | 5 | 2.88e-06 | PASS |
| CLEAN.cross_entropy CI upper | `evaluations.json: paired t95 df4` | 0.03439 | 5 | 2.18e-06 | PASS |
| Secondary difference INDEPENDENT.cross_entropy | `evaluations.json: paired INDEPENDENT.cross_entropy` | 0.02188 | 5 | 2.65e-06 | PASS |
| INDEPENDENT.cross_entropy CI lower | `evaluations.json: paired t95 df4` | 0.01418 | 5 | 4.83e-06 | PASS |
| INDEPENDENT.cross_entropy CI upper | `evaluations.json: paired t95 df4` | 0.02957 | 5 | 1.2e-07 | PASS |
| Secondary difference WRONG.cross_entropy | `evaluations.json: paired WRONG.cross_entropy` | 0.02014 | 5 | 2.75e-06 | PASS |
| WRONG.cross_entropy CI lower | `evaluations.json: paired t95 df4` | 0.00640 | 5 | 4.77e-06 | PASS |
| WRONG.cross_entropy CI upper | `evaluations.json: paired t95 df4` | 0.03387 | 5 | 2.72e-07 | PASS |
| PROGRESSIVE_P5 clean percent | `evaluations.json: CLEAN.accuracy mean x100` | 71.494 | 3 | 0 | PASS |
| ONE_SHOT_P5 clean percent | `evaluations.json: CLEAN.accuracy mean x100` | 71.442 | 3 | 1.42e-14 | PASS |
| DEEP_FROM_START_RANDOM clean percent | `evaluations.json: CLEAN.accuracy mean x100` | 71.866 | 3 | 1.42e-14 | PASS |
| DEEP_FROM_START_ZERORES clean percent | `evaluations.json: CLEAN.accuracy mean x100` | 71.422 | 3 | 0 | PASS |
| SHALLOW_CONTINUE clean percent | `evaluations.json: CLEAN.accuracy mean x100` | 69.716 | 3 | 0 | PASS |
| Clean gap percentage points | `evaluations.json: paired CLEAN.accuracy mean x100` | 0.052 | 3 | 3.5e-15 | PASS |
| Geometry stem/spatial paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00578 | 5 | 1.03e-06 | PASS |
| Geometry stem/spatial paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00199 | 5 | 4.89e-06 | PASS |
| Geometry stem/spatial paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00279 | 5 | 2.07e-06 | PASS |
| Geometry stem/spatial paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00786 | 5 | 2.91e-06 | PASS |
| Geometry stem/spatial PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00657 | 5 | 7.64e-07 | PASS |
| Geometry stem/spatial PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00216 | 5 | 1.55e-06 | PASS |
| Geometry stem/spatial PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00439 | 5 | 2.23e-06 | PASS |
| Geometry stem/spatial PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01057 | 5 | 4.41e-06 | PASS |
| Geometry stem/spatial ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01056 | 5 | 3.14e-06 | PASS |
| Geometry stem/spatial ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00370 | 5 | 2.97e-06 | PASS |
| Geometry stem/spatial ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00610 | 5 | 1.55e-06 | PASS |
| Geometry stem/spatial ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01723 | 5 | 2.95e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00660 | 5 | 1.15e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00252 | 5 | 4.6e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00373 | 5 | 5.11e-09 | PASS |
| Geometry stem/spatial DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01272 | 5 | 2.87e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00910 | 5 | 7.3e-07 | PASS |
| Geometry stem/spatial DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00314 | 5 | 4.78e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00501 | 5 | 4.51e-06 | PASS |
| Geometry stem/spatial DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01584 | 5 | 1.07e-06 | PASS |
| Geometry stage1/spatial paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00628 | 5 | 4.63e-06 | PASS |
| Geometry stage1/spatial paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00094 | 5 | 1.63e-06 | PASS |
| Geometry stage1/spatial paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00507 | 5 | 1.37e-06 | PASS |
| Geometry stage1/spatial paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00741 | 5 | 1.53e-06 | PASS |
| Geometry stage1/spatial PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01390 | 5 | 6.67e-08 | PASS |
| Geometry stage1/spatial PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00239 | 5 | 4.26e-06 | PASS |
| Geometry stage1/spatial PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01057 | 5 | 1.57e-06 | PASS |
| Geometry stage1/spatial PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01888 | 5 | 1.1e-07 | PASS |
| Geometry stage1/spatial ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01346 | 5 | 4.48e-06 | PASS |
| Geometry stage1/spatial ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00208 | 5 | 3.37e-07 | PASS |
| Geometry stage1/spatial ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00998 | 5 | 1.87e-07 | PASS |
| Geometry stage1/spatial ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01722 | 5 | 2.19e-06 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01099 | 5 | 4.8e-06 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00154 | 5 | 3.48e-10 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00828 | 5 | 4.72e-07 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01329 | 5 | 3.6e-06 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01283 | 5 | 3.92e-06 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00310 | 5 | 2.05e-07 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00886 | 5 | 4.41e-06 | PASS |
| Geometry stage1/spatial DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01766 | 5 | 4.15e-06 | PASS |
| Geometry stage2/spatial paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01929 | 5 | 3.54e-06 | PASS |
| Geometry stage2/spatial paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00204 | 5 | 4.88e-06 | PASS |
| Geometry stage2/spatial paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01713 | 5 | 4.21e-06 | PASS |
| Geometry stage2/spatial paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02194 | 5 | 3.85e-07 | PASS |
| Geometry stage2/spatial PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02849 | 5 | 8.45e-07 | PASS |
| Geometry stage2/spatial PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00229 | 5 | 1.17e-06 | PASS |
| Geometry stage2/spatial PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02534 | 5 | 3.43e-06 | PASS |
| Geometry stage2/spatial PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03243 | 5 | 3.98e-08 | PASS |
| Geometry stage2/spatial ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02602 | 5 | 3.77e-06 | PASS |
| Geometry stage2/spatial ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00138 | 5 | 1.03e-07 | PASS |
| Geometry stage2/spatial ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02452 | 5 | 1.29e-06 | PASS |
| Geometry stage2/spatial ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02839 | 5 | 3.37e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02212 | 5 | 2.27e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00214 | 5 | 1.39e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01910 | 5 | 1.68e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02574 | 5 | 3.69e-07 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02519 | 5 | 3.84e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00087 | 5 | 3.78e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02432 | 5 | 2.06e-06 | PASS |
| Geometry stage2/spatial DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02710 | 5 | 2.48e-06 | PASS |
| Geometry stage3/spatial paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.09497 | 5 | 4.12e-06 | PASS |
| Geometry stage3/spatial paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00434 | 5 | 3.06e-06 | PASS |
| Geometry stage3/spatial paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.08995 | 5 | 3.51e-06 | PASS |
| Geometry stage3/spatial paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10173 | 5 | 2.04e-06 | PASS |
| Geometry stage3/spatial PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.11435 | 5 | 1.77e-06 | PASS |
| Geometry stage3/spatial PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00182 | 5 | 2.59e-06 | PASS |
| Geometry stage3/spatial PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.11196 | 5 | 4.46e-06 | PASS |
| Geometry stage3/spatial PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.11750 | 5 | 2.96e-06 | PASS |
| Geometry stage3/spatial ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10767 | 5 | 1.66e-06 | PASS |
| Geometry stage3/spatial ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00150 | 5 | 1.84e-06 | PASS |
| Geometry stage3/spatial ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10451 | 5 | 2.37e-07 | PASS |
| Geometry stage3/spatial ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10965 | 5 | 1.99e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.06633 | 5 | 2.45e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00101 | 5 | 2.28e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.06407 | 5 | 2.35e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.06730 | 5 | 2.96e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10200 | 5 | 4.26e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00139 | 5 | 1.4e-06 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.09949 | 5 | 7.31e-07 | PASS |
| Geometry stage3/spatial DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.10370 | 5 | 4.98e-06 | PASS |
| Geometry stage4/spatial paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.17707 | 5 | 2.5e-06 | PASS |
| Geometry stage4/spatial paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00530 | 5 | 7.18e-07 | PASS |
| Geometry stage4/spatial paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.17203 | 5 | 1.28e-07 | PASS |
| Geometry stage4/spatial paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.18601 | 5 | 1.29e-06 | PASS |
| Geometry stage4/spatial PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.21082 | 5 | 4.81e-06 | PASS |
| Geometry stage4/spatial PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00183 | 5 | 4.5e-06 | PASS |
| Geometry stage4/spatial PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20821 | 5 | 3.36e-06 | PASS |
| Geometry stage4/spatial PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.21371 | 5 | 1.1e-06 | PASS |
| Geometry stage4/spatial ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20583 | 5 | 3.82e-07 | PASS |
| Geometry stage4/spatial ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00169 | 5 | 4.98e-06 | PASS |
| Geometry stage4/spatial ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20344 | 5 | 3.97e-06 | PASS |
| Geometry stage4/spatial ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20826 | 5 | 2.76e-07 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.24261 | 5 | 4.93e-06 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00222 | 5 | 2.58e-06 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.23941 | 5 | 2.74e-07 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.24575 | 5 | 1.86e-07 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20117 | 5 | 4.97e-06 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00243 | 5 | 4.18e-06 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.19704 | 5 | 2.81e-06 | PASS |
| Geometry stage4/spatial DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20446 | 5 | 4.42e-06 | PASS |
| Geometry stage2/gap paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02002 | 5 | 4.34e-06 | PASS |
| Geometry stage2/gap paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00299 | 5 | 4.45e-06 | PASS |
| Geometry stage2/gap paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01720 | 5 | 9.24e-07 | PASS |
| Geometry stage2/gap paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02512 | 5 | 2.43e-06 | PASS |
| Geometry stage2/gap PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03586 | 5 | 8.45e-08 | PASS |
| Geometry stage2/gap PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00612 | 5 | 3.49e-06 | PASS |
| Geometry stage2/gap PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02769 | 5 | 3.18e-06 | PASS |
| Geometry stage2/gap PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.04481 | 5 | 7.49e-07 | PASS |
| Geometry stage2/gap ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03052 | 5 | 7.02e-07 | PASS |
| Geometry stage2/gap ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00420 | 5 | 2.06e-06 | PASS |
| Geometry stage2/gap ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02602 | 5 | 2.13e-06 | PASS |
| Geometry stage2/gap ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03765 | 5 | 2.52e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02375 | 5 | 2.02e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00469 | 5 | 3.17e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.01829 | 5 | 2.36e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03288 | 5 | 2.3e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02855 | 5 | 2.85e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00230 | 5 | 3.37e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.02544 | 5 | 4.38e-06 | PASS |
| Geometry stage2/gap DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.03228 | 5 | 2.49e-06 | PASS |
| Geometry gap/gap paired mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.17584 | 5 | 3.27e-06 | PASS |
| Geometry gap/gap paired sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00531 | 5 | 1.63e-06 | PASS |
| Geometry gap/gap paired min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.17126 | 5 | 3.98e-06 | PASS |
| Geometry gap/gap paired max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.18492 | 5 | 4.5e-06 | PASS |
| Geometry gap/gap PROGRESSIVE_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20889 | 5 | 1.14e-07 | PASS |
| Geometry gap/gap PROGRESSIVE_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00197 | 5 | 4.4e-06 | PASS |
| Geometry gap/gap PROGRESSIVE_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20604 | 5 | 4.4e-06 | PASS |
| Geometry gap/gap PROGRESSIVE_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.21212 | 5 | 1.66e-07 | PASS |
| Geometry gap/gap ONE_SHOT_P5 mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20564 | 5 | 2.39e-06 | PASS |
| Geometry gap/gap ONE_SHOT_P5 sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00198 | 5 | 1.41e-07 | PASS |
| Geometry gap/gap ONE_SHOT_P5 min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20273 | 5 | 4.67e-06 | PASS |
| Geometry gap/gap ONE_SHOT_P5 max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20816 | 5 | 1.76e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_RANDOM mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.24061 | 5 | 1.56e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_RANDOM sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00228 | 5 | 4.61e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_RANDOM min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.23733 | 5 | 4.28e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_RANDOM max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.24367 | 5 | 2.27e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_ZERORES mean | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20229 | 5 | 2.77e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_ZERORES sd | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.00243 | 5 | 4.27e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_ZERORES min | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.19799 | 5 | 4.32e-06 | PASS |
| Geometry gap/gap DEEP_FROM_START_ZERORES max | `representations.json: pairs filtered by endpoint/layout and run IDs` | 0.20532 | 5 | 1.5e-06 | PASS |
| Seed 11 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 23 | 0 | 0 | PASS |
| Seed 11 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 28 | 0 | 0 | PASS |
| Seed 11 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 34 | 0 | 0 | PASS |
| Seed 11 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 48 | 0 | 0 | PASS |
| Seed 11 final epoch | `FINAL_RUN_MANIFEST: epoch` | 128 | 0 | 0 | PASS |
| Seed 22 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 31 | 0 | 0 | PASS |
| Seed 22 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 40 | 0 | 0 | PASS |
| Seed 22 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 49 | 0 | 0 | PASS |
| Seed 22 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 63 | 0 | 0 | PASS |
| Seed 22 final epoch | `FINAL_RUN_MANIFEST: epoch` | 143 | 0 | 0 | PASS |
| Seed 33 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 17 | 0 | 0 | PASS |
| Seed 33 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 25 | 0 | 0 | PASS |
| Seed 33 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 40 | 0 | 0 | PASS |
| Seed 33 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 49 | 0 | 0 | PASS |
| Seed 33 final epoch | `FINAL_RUN_MANIFEST: epoch` | 129 | 0 | 0 | PASS |
| Seed 44 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 30 | 0 | 0 | PASS |
| Seed 44 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 39 | 0 | 0 | PASS |
| Seed 44 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 52 | 0 | 0 | PASS |
| Seed 44 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 58 | 0 | 0 | PASS |
| Seed 44 final epoch | `FINAL_RUN_MANIFEST: epoch` | 138 | 0 | 0 | PASS |
| Seed 55 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 11 | 0 | 0 | PASS |
| Seed 55 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 21 | 0 | 0 | PASS |
| Seed 55 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 33 | 0 | 0 | PASS |
| Seed 55 insertion epoch | `FINAL_RUN_MANIFEST: growth_events.epoch` | 43 | 0 | 0 | PASS |
| Seed 55 final epoch | `FINAL_RUN_MANIFEST: epoch` | 123 | 0 | 0 | PASS |
| Physical training/development hours | `FINAL_RUN_MANIFEST: sum runs.wall_seconds /3600` | 84.391 | 3 | 0.000437 | PASS |
| Inclusive completed invocation hours | `budget_ledger.jsonl: event=invocation wall_seconds /3600` | 85.284 | 3 | 0.000423 | PASS |
| Palette 0 R | `final_locked_config.json: cue.palette_rgb_uint8[0]` | 230 | 0 | 0 | PASS |
| Palette 0 G | `final_locked_config.json: cue.palette_rgb_uint8[0]` | 25 | 0 | 0 | PASS |
| Palette 0 B | `final_locked_config.json: cue.palette_rgb_uint8[0]` | 75 | 0 | 0 | PASS |
| Palette 1 R | `final_locked_config.json: cue.palette_rgb_uint8[1]` | 60 | 0 | 0 | PASS |
| Palette 1 G | `final_locked_config.json: cue.palette_rgb_uint8[1]` | 180 | 0 | 0 | PASS |
| Palette 1 B | `final_locked_config.json: cue.palette_rgb_uint8[1]` | 75 | 0 | 0 | PASS |
| Palette 2 R | `final_locked_config.json: cue.palette_rgb_uint8[2]` | 255 | 0 | 0 | PASS |
| Palette 2 G | `final_locked_config.json: cue.palette_rgb_uint8[2]` | 225 | 0 | 0 | PASS |
| Palette 2 B | `final_locked_config.json: cue.palette_rgb_uint8[2]` | 25 | 0 | 0 | PASS |
| Palette 3 R | `final_locked_config.json: cue.palette_rgb_uint8[3]` | 0 | 0 | 0 | PASS |
| Palette 3 G | `final_locked_config.json: cue.palette_rgb_uint8[3]` | 130 | 0 | 0 | PASS |
| Palette 3 B | `final_locked_config.json: cue.palette_rgb_uint8[3]` | 200 | 0 | 0 | PASS |
| Palette 4 R | `final_locked_config.json: cue.palette_rgb_uint8[4]` | 245 | 0 | 0 | PASS |
| Palette 4 G | `final_locked_config.json: cue.palette_rgb_uint8[4]` | 130 | 0 | 0 | PASS |
| Palette 4 B | `final_locked_config.json: cue.palette_rgb_uint8[4]` | 48 | 0 | 0 | PASS |
| Palette 5 R | `final_locked_config.json: cue.palette_rgb_uint8[5]` | 145 | 0 | 0 | PASS |
| Palette 5 G | `final_locked_config.json: cue.palette_rgb_uint8[5]` | 30 | 0 | 0 | PASS |
| Palette 5 B | `final_locked_config.json: cue.palette_rgb_uint8[5]` | 180 | 0 | 0 | PASS |
| Palette 6 R | `final_locked_config.json: cue.palette_rgb_uint8[6]` | 70 | 0 | 0 | PASS |
| Palette 6 G | `final_locked_config.json: cue.palette_rgb_uint8[6]` | 240 | 0 | 0 | PASS |
| Palette 6 B | `final_locked_config.json: cue.palette_rgb_uint8[6]` | 240 | 0 | 0 | PASS |
| Palette 7 R | `final_locked_config.json: cue.palette_rgb_uint8[7]` | 240 | 0 | 0 | PASS |
| Palette 7 G | `final_locked_config.json: cue.palette_rgb_uint8[7]` | 50 | 0 | 0 | PASS |
| Palette 7 B | `final_locked_config.json: cue.palette_rgb_uint8[7]` | 230 | 0 | 0 | PASS |
| Palette 8 R | `final_locked_config.json: cue.palette_rgb_uint8[8]` | 210 | 0 | 0 | PASS |
| Palette 8 G | `final_locked_config.json: cue.palette_rgb_uint8[8]` | 245 | 0 | 0 | PASS |
| Palette 8 B | `final_locked_config.json: cue.palette_rgb_uint8[8]` | 60 | 0 | 0 | PASS |
| Palette 9 R | `final_locked_config.json: cue.palette_rgb_uint8[9]` | 250 | 0 | 0 | PASS |
| Palette 9 G | `final_locked_config.json: cue.palette_rgb_uint8[9]` | 190 | 0 | 0 | PASS |
| Palette 9 B | `final_locked_config.json: cue.palette_rgb_uint8[9]` | 212 | 0 | 0 | PASS |
| Palette 10 R | `final_locked_config.json: cue.palette_rgb_uint8[10]` | 0 | 0 | 0 | PASS |
| Palette 10 G | `final_locked_config.json: cue.palette_rgb_uint8[10]` | 128 | 0 | 0 | PASS |
| Palette 10 B | `final_locked_config.json: cue.palette_rgb_uint8[10]` | 128 | 0 | 0 | PASS |
| Palette 11 R | `final_locked_config.json: cue.palette_rgb_uint8[11]` | 220 | 0 | 0 | PASS |
| Palette 11 G | `final_locked_config.json: cue.palette_rgb_uint8[11]` | 190 | 0 | 0 | PASS |
| Palette 11 B | `final_locked_config.json: cue.palette_rgb_uint8[11]` | 255 | 0 | 0 | PASS |
| Palette 12 R | `final_locked_config.json: cue.palette_rgb_uint8[12]` | 170 | 0 | 0 | PASS |
| Palette 12 G | `final_locked_config.json: cue.palette_rgb_uint8[12]` | 110 | 0 | 0 | PASS |
| Palette 12 B | `final_locked_config.json: cue.palette_rgb_uint8[12]` | 40 | 0 | 0 | PASS |
| Palette 13 R | `final_locked_config.json: cue.palette_rgb_uint8[13]` | 255 | 0 | 0 | PASS |
| Palette 13 G | `final_locked_config.json: cue.palette_rgb_uint8[13]` | 250 | 0 | 0 | PASS |
| Palette 13 B | `final_locked_config.json: cue.palette_rgb_uint8[13]` | 200 | 0 | 0 | PASS |
| Palette 14 R | `final_locked_config.json: cue.palette_rgb_uint8[14]` | 128 | 0 | 0 | PASS |
| Palette 14 G | `final_locked_config.json: cue.palette_rgb_uint8[14]` | 0 | 0 | 0 | PASS |
| Palette 14 B | `final_locked_config.json: cue.palette_rgb_uint8[14]` | 0 | 0 | 0 | PASS |
| Palette 15 R | `final_locked_config.json: cue.palette_rgb_uint8[15]` | 170 | 0 | 0 | PASS |
| Palette 15 G | `final_locked_config.json: cue.palette_rgb_uint8[15]` | 255 | 0 | 0 | PASS |
| Palette 15 B | `final_locked_config.json: cue.palette_rgb_uint8[15]` | 195 | 0 | 0 | PASS |
| Palette 16 R | `final_locked_config.json: cue.palette_rgb_uint8[16]` | 128 | 0 | 0 | PASS |
| Palette 16 G | `final_locked_config.json: cue.palette_rgb_uint8[16]` | 128 | 0 | 0 | PASS |
| Palette 16 B | `final_locked_config.json: cue.palette_rgb_uint8[16]` | 0 | 0 | 0 | PASS |
| Palette 17 R | `final_locked_config.json: cue.palette_rgb_uint8[17]` | 255 | 0 | 0 | PASS |
| Palette 17 G | `final_locked_config.json: cue.palette_rgb_uint8[17]` | 215 | 0 | 0 | PASS |
| Palette 17 B | `final_locked_config.json: cue.palette_rgb_uint8[17]` | 180 | 0 | 0 | PASS |
| Palette 18 R | `final_locked_config.json: cue.palette_rgb_uint8[18]` | 0 | 0 | 0 | PASS |
| Palette 18 G | `final_locked_config.json: cue.palette_rgb_uint8[18]` | 0 | 0 | 0 | PASS |
| Palette 18 B | `final_locked_config.json: cue.palette_rgb_uint8[18]` | 128 | 0 | 0 | PASS |
| Palette 19 R | `final_locked_config.json: cue.palette_rgb_uint8[19]` | 128 | 0 | 0 | PASS |
| Palette 19 G | `final_locked_config.json: cue.palette_rgb_uint8[19]` | 128 | 0 | 0 | PASS |
| Palette 19 B | `final_locked_config.json: cue.palette_rgb_uint8[19]` | 128 | 0 | 0 | PASS |

Source locations: `results/` in the distribution mirrors the original `outputs/`; the public manifest is a sanitized copy.
See EVIDENCE_LEDGER.md for protocol constants, figure mappings, historical audit claims, and limits of this aggregate audit.
