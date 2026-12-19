# The First 72 Hours of CRO

**Can an early A/B test result predict which group will lead among people who join later?**

[Néstor Montilla](https://github.com/nestor-mb) · Independent researcher · Preprint v1.1 · Not peer reviewed

[Read the paper](publication/manuscript.pdf) · [Supplement](publication/supplement.pdf) · [Resumen en español](publication/resumen.pdf) · [Reproduce the study](REPRODUCING.md) · [Cite](#citation)

The same group had the higher cumulative rate at the early reading and near day 14 in **36 of 43 ASOS experiments**. Could a team use that agreement to validate a forecast about new participants?

Consider two shoppers who both respond on Thursday. One entered on Tuesday, before Wednesday’s forecast. The other entered on Thursday. The dashboard adds two responses, but only one belongs to a new participant. ASOS published cumulative totals without the individual links needed to tell these cases apart.

## What the archive can tell us

| Question | Finding |
| --- | --- |
| Did the early order persist near day 14? | In 17 tests the variant stayed ahead, in 19 the control stayed ahead, and in 7 the order reversed. |
| Did it persist at the last available reading? | In 27 of 43 tests. The last observation time varied across tests. |
| Could the same data support opposite answers for later entrants? | Yes, in all 43 tests under the one-day checkpoint model with separate allocations by group through the two-week horizon. |
| What if the two groups had very similar response rates among participants still pending at the cutoff? | With a maximum gap of 0.10 percentage points, 28 tests still allowed either group to lead among later entrants. |

![Number of experiments allowing either group to lead among later entrants. From no cap to the tightest cap, the counts are 43, 39, 38, 33, 28, 20 and 9 out of 43.](docs/overview.png)

Each column tracks one experiment. Every row uses the same published counts. Only the assumed limit on the gap between groups changes. The archive cannot establish which limit is realistic. [Results by experiment](results/coupling.csv) · [Chart code](docs/overview.py)

**How large could the difference be?** Under the 0.10-point cap among pending participants, none of those 28 tests allowed both a lead of at least 0.10 points for A and a lead that large for B among new participants. An uncertain direction can involve a small difference.

## How the analysis works

The [ASOS archive](https://doi.org/10.17605/osf.io/64jsb) covers one retail business unit. Of 78 experiment IDs, 43 had one treatment and sufficient observations. We used one anonymous binary metric. The early reading was at 60 hours in 19 tests and 72 hours in 24. The target reading was at 13.5 or 14 days.

The analysis asks which entry and response histories can reproduce **every published reading** through the chosen horizon. It assumes participants remain in their assigned groups and each first response stays counted. A network flow algorithm assigns responses to eligible entry times and finds the lowest and highest possible differences among later entrants. These are possible histories with no probability attached.

The one-day limit applies to assigned measurement times. Actual individual delays are unknown. When we also require the model to fit readings beyond the two-week horizon, five experiments violate that limit. The other 38 still allow both directions with separate allocations by group.

[Worked example on page 6](publication/manuscript.pdf) · [Feasible ranges](figures/ranges.pdf) · [Sensitivity analyses](figures/sensitivity.pdf) · [Data dictionary](REPRODUCING.md#data-dictionary)

## A practical change for experimentation teams

Record the forecast when it is made. At the closing horizon, count **how many participants already enrolled but still pending at forecast time first responded afterwards**, separately for A and B. Subtract that count from the increase in responses in each group. Divide by the number of new entrants in that group.

This requires stable participant identifiers and consistent reporting. The [SQL example](panel.sql) illustrates the calculation on linked events. Its [tests](check_sql.py) use illustrative data. The ASOS file contains aggregate observations only.

> This exploratory analysis cannot establish a 72-hour stopping rule, a causal winner, or the revenue impact of a decision. The business meaning of the anonymous metric is unknown.

## Verify the results

From the repository root, use Python 3.12 to check the 86 constructed histories through the target horizon. This check uses the standard library and the included public data.

```bash
python verify_witness.py
```

For the complete analysis on Linux, including the sensitivity tests and figures, use a fresh copy.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
bash run.sh
python docs/overview.py
```

The [reproduction guide](REPRODUCING.md) covers the input data, validation checks, TeX build, protocols and file formats.

## Citation

Montilla, N. *Can Cumulative A/B Dashboards Validate Early Predictions for Later Entrants? Evidence from 43 ASOS Experiments*. Preprint, version 1.1. [Citation metadata](CITATION.cff) · [BibTeX](docs/citation.bib)

**Source data** · C. H. Bryan Liu, Ângelo Cardoso, Paul Couturier and Emma J. McCoy. [ASOS Digital Experiments Dataset](https://doi.org/10.17605/osf.io/64jsb), CC BY 4.0. [Dataset paper](https://arxiv.org/abs/2111.10198v2).

**Research process** · The later-entrant question arose after an exploratory pilot. The [local protocols](protocols/) document that sequence. There was no public preregistration. OpenAI ChatGPT and Codex contributed to literature searches, research design, mathematics, analysis, software, interpretation, writing and revision. Section 3.4 describes their use. Computational checks provide no independent peer review.

**Reuse** · The article, supplement, summary and original figures use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The original code uses [MIT](LICENSE). The ASOS source keeps its own CC BY 4.0 attribution. See [rights by component](RIGHTS.md).
