# Can Cumulative A/B Dashboards Validate Early Predictions for Later Entrants?

[Manuscript](publication/manuscript.pdf) • [Supplement](publication/supplement.pdf) • [Resumen ejecutivo](publication/resumen.pdf) • [Figure 1](figures/ranges.pdf) • [Figure 2](figures/sensitivity.pdf)

**Néstor Montilla · Independent researcher · Version 2.0 · Preprint · Not peer reviewed**

This retrospective study is exploratory. Section 3.4 of the manuscript documents the extensive use of OpenAI ChatGPT and Codex, and of Anthropic's Claude in version 2.0, including research design, code, analysis, interpretation and writing. Reproduction checks use the same archive and do not constitute independent scientific review.

**Licensing**  See [RIGHTS.md](RIGHTS.md) for the scope of CC BY 4.0 for the article, the MIT license for the original research code and the independent CC BY 4.0 attribution of the ASOS data.

## What is identified?

The direction of an anonymized binary metric at 60 or 72 hours matched the day-14 cumulative sign in 36 of 43 experiments. In all 43 experiments, two compatible allocations yield opposite signs among later entrants under the one-day checkpoint model with free cross-arm allocation. With a cross-arm gap cap of 1 bp, only 9 remain ambiguous. At 10 bp, 28 remain ambiguous. Neither cap is estimated from individual data. Version 2.0 replaces the choice of a cap with the breakdown gap, the smallest difference that reverses the sign of the increment contrast. Constraining the complete time series with the one-day model is infeasible for five experiments. The paper explains why these are separate sensitivity analyses.

## Reproduce from a fresh copy

The original public aggregate CSV is included. Apart from dependency installation, the analysis runs offline. Run commands from the project root using Bash and Python 3.12.14 on Linux. Avoid Python optimization flags because checks use assertions.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    bash run.sh

This regenerates the 18 results CSVs, figures and ten table fragments, then compares them to results.sha256. It overwrites generated results in that copy. To check the files as delivered before rebuilding, run sha256sum -c input.sha256 and sha256sum -c results.sha256. An optional python download.py recovers the CSV from OSF only if missing and checks its SHA-256. A changed or unavailable remote file does not prevent offline analysis of the bundled input.

To rebuild the three PDFs as well, use bash run.sh --paper. Install XeLaTeX with Latin Modern, fontspec, amsmath, amssymb, booktabs, graphicx, xcolor, fancyhdr, hyperref and tabularx. Captions, examples, inline numbers, references and narrative are authored text. Recheck them when changing the analysis. PDF metadata and rendering can vary by installation. Sparse LP solutions need not be unique. For a solver producing another optimal allocation compare the bounds, verify the certificates and investigate before revising any expected hashes.

For the two allocation checks on the bundled results, Python's standard library suffices.

    python verify_witness.py
    python verify_witness.py --full

The first command validates two signed histories for each experiment through its selected target reading with a one-day ceiling. The second uses the entire published sequence and a ceiling of max(1, shortest feasible limit) per experiment, with the objective fixed at the original target. The five series requiring relaxation are reported separately in Table S2. Both scripts check positive counts, timing edges, capacities, response margins and strict rational signs. Histories are possible allocations of counts and contain no inferred identities.

The GitHub overview graphic can be regenerated with `python docs/overview.py` after the analysis. It draws directly from histories.csv and coupling.csv. It sits outside the original paper checksums.

## Version 2.0

- breakdown.py computes the breakdown gap, the chance tolerance, the overlap benchmark and responses that later entrants cannot supply. It checks the gap against every classification in coupling.csv.
- linked.py builds weekly windows from inputs/online_retail_days.csv, then simulates arms with a fixed seed. It takes a few seconds.
- prepare_linked.py rebuilds the customer-day extract from the original records and checks their SHA-256. The extract is bundled, so run.sh does not need it. The source used was the CSV copy in the databricks/Spark-The-Definitive-Guide repository, under data/retail-data/all.
- protocols/revision_2.md records what was added, why, and what was tried and left out.

| File in results/ | Meaning |
| --- | --- |
| breakdown.csv | D is the increment contrast in percentage points, g the early sign, sign the sign of D and r the larger ratio of pending units to later entrants. gap columns are breakdown gaps in basis points under a one-day limit and any delay. share columns are the largest feasible completion shares. chance columns are the tolerance at zero relative change, in basis points. overlap_match is the benchmark probability of agreement. se is the standard error of D in percentage points, blank when undefined. z14 and rel14 are the day-14 z score and relative difference in percent. |
| robust.csv | Settled signs by delay model and relative change, split by agreement with the early sign. |
| carryover.csv | For each arm, the reading with the largest share of later responses that later entrants cannot supply. |
| linked_windows.csv | Customer counts by entry and response period for each window. late counts responses after the cutoff by earlier entrants. seen_before is the share of entrants with purchases before the window. |
| linked.csv | Percentage agreement between signs in simulated arms. settled and wrong describe the any-delay screen at a relative change of 0 or 0.1. |

## Revision 1.1

After the first draft we added two exploratory checks, a shorter abstract and an expanded disclosure. The date printed in the manuscript is the version date. The deposit record supplies the public release date and persistent identifier when available.

- stress.py tests within-interval timing and thresholds on contrast magnitude. It checks capacities, eligibility, response totals and endpoints for all feasible solutions. See Supplement S5.
- results/intervals.csv uses either the target or full observation horizon for constraints. L is the within-interval delay cap. The target stays fixed at H. results/interval_witness.csv contains one-day positive flows with explicit entry and response_time assignments and event denoting the response checkpoint. Only jointly feasible cases appear.
- results/scale.csv uses cap_bp for the completion-share gap (10000 is unrestricted). Columns w10, w25, w50 and w100 indicate that the contrast reaches at least the indicated number of basis points in both directions. The original grid and horizon through H apply. These are separate sensitivity analyses.
- protocols/revision.md documents the two added probes. They were chosen after prior outcomes were known. The original pilot, audit and manuscript plans remain unchanged.

## Analysis map

- histories.py reads the source, restricts to single-treatment IDs before validating uniqueness of checkpoint times, reconstructs binary counts with decimal arithmetic, runs the matched pilot diagnostics and solves the constrained transport problems with SciPy HiGHS.
- extension.py imposes constraints beyond the target and checks a block-based lower bound on the shortest feasible limit against direct flow feasibility.
- coupling.py computes bounds under the cross-arm restriction with integer arithmetic. It compares with 500 small exhaustive problems. validate.py reverses the enumeration direction, checks 1,204 arm endpoints via a second integer flow algorithm and checks manuscript counts.
- panel.sql and check_sql.py implement and test the linked-record reporting example in SQLite. They are illustrative and are never applied to the ASOS aggregate archive.
- plots.py generates the figures, table fragments and Figure 1 row key. The editable sources are manuscript.tex, supplement.tex, resumen.tex and style.tex. Figure exports include both vector PDF and PNG.
- protocols/ includes the earlier local pilot plan in English, the earlier audit plan in Spanish and the manuscript-stage sensitivity plan. These documents record decisions, not a public preregistration. The audit followed inspection of earlier results. The full-history analysis was developed after the audit plan. The new cross-arm grid was recorded before computing its table but after all phase 11 outcomes were known. The editorial archive retains local Git history. The data and code release omits the private preparation materials. There is no independent timestamp certification.

## Data dictionary

Read experiment IDs as strings to keep leading zeroes. Times are elapsed days. Lowercase c and t denote control and treatment. Sign contrasts are treatment minus control. Limits of contrasts use percentage points. A basis point is 0.01 percentage points.

| File in results/ | Meaning |
| --- | --- |
| coverage.csv | One row per single-treatment ID. d, k, H, w and last give the observed times for nominal days 3, 7, 14, 28 and the final record. Blank means unavailable. |
| histories.csv | g, t7, t14 are early, day-7 and day-14 signs. hit and hit7 compare early and day-7 signs with day 14. hit28 and hitlast compare the early sign with those targets. contrast is the pilot Brier contrast. pre, window, prefix and full refer to through d, d to H, through H and the complete series. Suffix 0 checks monotonicity of n and s. Suffix 1 also checks n minus s. |
| supports.csv | Per arm, m is later enrollment, L and U bound the number of later-entrant responses with unrestricted lag. old counts pending units and added counts additional responses. |
| arms.csv | Original n, s at d and N, S at H. e, m, y, Amin, Amax, Bmin and Bmax follow paper equations 1–3 under a one-day grid through H. |
| lags.csv | Per experiment and maximum delay, feasibility, lower and upper contrast endpoints, sign if determined, forced match and possible match. Missing outputs mean infeasibility. |
| coupling.csv | bp limits the arm completion-share difference through H. 10000 corresponds to no constraint. low_bt, low_bc, high_bt and high_bc are attainable arm counts B for the extrema lo and hi. both indicates both strict signs. |
| extension.csv | L is a time limit. grid uses fixed limits, unlimited uses the full duration, minimum uses the shortest feasible limit, at_least_one floors the latter at one day. start, end, demand, capacity_at_1 describe a diagnostic block. Only violations at one day are used in Table S2. |
| witness.csv and full_witness.csv | Sparse positive flows. In each id, arm and world, people units enter at entry and respond at event. Unassigned entry capacity represents units without a response during the observation period. low and high attain opposite extrema for the later-entrant contrast. |
| figure_order.csv | Rank in Figure 1, experiment ID, panel A extrema, one-day compatibility through the last snapshot and panel B extrema. |

## Attribution and scope

Daqing Chen, [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The bundled extract is a modified version. See [RIGHTS.md](RIGHTS.md).

C. H. Bryan Liu, Ângelo Cardoso, Paul Couturier and Emma J. McCoy, [ASOS Digital Experiments Dataset](https://doi.org/10.17605/osf.io/64jsb), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Source CSV](https://osf.io/download/hq8sc/) • [Article](https://arxiv.org/abs/2111.10198v2). The input is the unmodified aggregate file. The analyses select metric 1, reconstruct counts from published moments, select time windows, restrict to a single treatment, construct hypothetical allocations, compute sensitivity bounds and plot the results. The file hash appears in input.sha256. No commercial interpretation of the underlying metric is known. The archive is from one business unit and is not representative of the company's operations.

Apart from the two attributed datasets, the repository excludes private logs, external article PDFs and policy simulations unrelated to the paper's estimand. The data license above applies to the cited data. The selected terms are recorded in [RIGHTS.md](RIGHTS.md).
