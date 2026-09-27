# Research evidence and scope

Updated 2026-09-27. Primary-source pages were checked against bibliography titles,
authors and stated publication venues; cached full texts were used to inspect
the relevant methods, results, conclusions or limitations. “Full text inspected”
means relevant sections were read, not that every proof was independently
verified. No literature result is counted as an outcome of this experiment.

| Citation | Primary source | Reading status / relevant sections | Supported use and boundary |
|---|---|---|---|
| Krizhevsky 2009 | [Dataset owner](https://www.cs.toronto.edu/~kriz/cifar.html) | Official dataset documentation; not a full technical-report review | Fine/coarse hierarchy and official sizes; our split is our decision |
| He et al. 2016 | [ResNet](https://arxiv.org/abs/1512.03385) | Full text inspected: residual formulation, architecture and training | Residual architecture precedent; no growth superiority implication |
| Chen et al. 2016 | [Net2Net](https://arxiv.org/abs/1511.05641) | Full text inspected: Net2DeeperNet and function-preservation conditions | Function-preserving transformations precede this study |
| Wei et al. 2016 | [Network Morphism](https://proceedings.mlr.press/v48/wei16.html) | Full text inspected: morphism equations and nonlinearity | Architecture change with preserved function; distinct implementation |
| Smith et al. 2015 | [Gradual DropIn](https://arxiv.org/abs/1511.06951) | Full text inspected: layer mixing and conclusion; previously failed download recovered | Gradual layer introduction is prior work; not our P5 rule |
| Belilovsky et al. 2019 | [Greedy layerwise learning](https://arxiv.org/abs/1812.11446) | Full text inspected: auxiliary objectives and conclusion | Sequential local training differs from joint optimization of all active parameters |
| Wen et al. 2020 | [AutoGrow](https://arxiv.org/abs/1906.02909) | Full text inspected: growth policies, initialization comparison and conclusion; download recovered | Depth discovery and rapid growth precedents; plateau-based growth is not automatically preferable |
| Li et al. 2022 | [Automated progressive learning](https://openaccess.thecvf.com/content/CVPR2022/html/Li_Automated_Progressive_Learning_for_Efficient_Training_of_Vision_Transformers_CVPR_2022_paper.html) | Full text inspected: method and training-efficiency setting | Efficient ViT growth; not evidence for our cue-response outcome |
| Kornblith et al. 2019 | [CKA](https://proceedings.mlr.press/v97/kornblith19a.html) | Full text inspected: centered linear estimator and invariances | Geometric comparison; no identity or mechanism theorem |
| Nguyen et al. 2021 | [Wide/deep representations](https://arxiv.org/abs/2010.15327) | Full text inspected: CKA block structure and dominant components; interrupted PDF download completed | Architecture-dependent representation geometry; prompts cautious interpretation |
| Davari et al. 2022 | [CKA reliability](https://arxiv.org/abs/2210.16156) | Full text inspected: transformations and behavior-preserving examples | CKA can decouple from function; not proof CKA is universally invalid |
| Braun et al. 2025 | [Functional/representational dissociation](https://proceedings.mlr.press/v267/braun25a.html) | Full text inspected: two-layer linear setup and dissociation | Functional and representation comparisons differ; theory not transferred to our nonlinear ResNet |
| Achille et al. 2019 | [Critical periods](https://arxiv.org/abs/1711.08856) | Full text inspected: temporary input deficits and training-time interventions | Motivation for history effects; different intervention from growth |
| Kleinman et al. 2024 | [Deep-linear critical periods](https://arxiv.org/abs/2308.12221) | Full text inspected: deep-linear setting, depth/data dependencies and feature competition | Mechanistic precedent under restricted assumptions; no proof for BN/CNN training |
| Soudry et al. 2018 | [Implicit bias](https://jmlr.org/papers/v19/18-188.html) | Full text inspected: separability and loss assumptions, max-margin direction | Optimization selects solutions in a specified setting; not a direct theorem here |
| Saunshi et al. 2024 | [MIDAS](https://arxiv.org/abs/2409.19044) | Full text inspected: middle stacking, reasoning primitives and conclusion | Growth-induced bias already studied in language models |
| Kapl et al. 2025 | [Depth-grown model analysis](https://arxiv.org/abs/2512.08819) | Full text inspected: depth use, residual-stream analysis and discussion | Nearby mechanistic characterization; different models and task |
| Wang et al. 2025 | [When and how to grow](https://proceedings.mlr.press/v260/wang25a.html) | Full text inspected: schedule/operation and conclusion | Growth timing and preservation already studied; PMLR lists 2025 although PDF header says ACML 2024 |
| Kapl et al. 2026 | [Growing to looping](https://arxiv.org/abs/2602.16490) | Full text inspected: depth signatures, cooldown mixtures and conclusion | Recent growth/reasoning precedent; our tail observation is not a new general growth mechanism |
| Butkus et al. 2026 | [Breadth, depth, time](https://arxiv.org/abs/2605.25174) | Full text inspected: resource objectives, discussion and limitations | Resource-constrained solution diversity is prior work; not the same fixed-target CNN intervention |
| Lillo and Cheney 2026 | [Stability of growth](https://arxiv.org/abs/2605.15435) | Full text inspected: new capacity integration, matched-budget comparisons and conclusion | Especially relevant to block-age/optimization confounding; not evidence that our negative result is false |
| Geirhos et al. 2020 | [Shortcut learning](https://arxiv.org/abs/2004.07780) | Full text inspected: definition and evaluation discussion | Motivation for controlled cue changes; not evidence of general robustness |
| Sagawa et al. 2020 | [Group DRO](https://arxiv.org/abs/1911.08731) | Full text inspected: worst-group generalization/regularization | Average performance and subgroup robustness differ; we do not claim to reproduce Waterbirds |
| Xiao et al. 2020 | [Image backgrounds](https://arxiv.org/abs/2006.09994) | Full text inspected: foreground/background interventions and conclusion | Natural-context dependence precedent; a synthetic patch has narrower scope |

Additional 2025 search hit screened at abstract level: [Efficient stagewise
pretraining via progressive subnetworks (RAPTR)](https://proceedings.iclr.cc/paper_files/paper/2025/hash/b21ae5a5df83632324b61b595ab653b9-Abstract-Conference.html).
It reinforces the established nature of staged training and inductive-bias
questions; no detailed result from it is asserted in the manuscript.

The nearest 2025–2026 works rule out broad novelty statements about growth,
training-history bias, depth utilization, or resource-shaped representations.
The manuscript instead reports the specific shared-prefix, P5-versus-one-shot,
five-seed CIFAR-100 negative result. A targeted search cannot prove that no
identical comparison exists. No “first,” SOTA, or general mechanism claim is made.

Locally cached PDFs/texts are research inputs and are not redistributed in the
anonymous supplement or public repository. The publication audit records cache
hashes separately. Bibliography preprint entries deliberately retain their
verified arXiv status rather than guessing later acceptance.
