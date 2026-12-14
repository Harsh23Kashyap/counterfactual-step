# A closer local update does not beat the stronger controls

This is an independent, finite scalar-logistic specialization of Sekhari, Acharya, Kamath and Suresh, *Remember What You Want to Forget: Algorithms for Machine Unlearning*, arXiv:2103.03279v2. The entire29-page paper, references and appendices were read. It is not an author-code reproduction, natural-data benchmark or general model-unlearning certificate.

## What was frozen and run

Protocol 081742b and the numerical specification precede execution. The executed study is c08330c043c097f999b02d44cab1e156265507ff; results/execution.json binds the four executed source hashes. We enumerate every feasible binary-label deletion count for n = 16/64, regularization 1/8,1/2,2 and budgets 0,n/8,n/4:4614 cases over18 public configurations. Five fixed population probabilities yield90 binomial-weighted worst-deletion groups. No population probability is used to choose the update or regularizer. This is a complete authored finite grid, not a sample of real deletion requests.

The candidate is standard Halley with a conservative local bound guard. The source Newton center, two-Newton control and exact retained-summary center are separately computed. All four original arms use the same fixed public Gaussian noise scale for a nonempty request, including the exact retained counterfactual. Empty requests retain the original model and use zero noise. The same-scale comparison is essential; recomputing the counterfactual scale for an empty request would describe a different comparison.

## Center distance

Lower absolute distance to retained-sample numerical bisection is better. A win/loss requires a difference exceeding 1e-12.

| Guarded Halley compared with | Wins | Ties | Losses | Mean paired absolute-error difference |
|---|---:|---:|---:|---:|
| Source Newton |4008|438|168|−0.0018248767841868901|
| Two Newton steps | 0|348|4266|+0.00046813037448905216|
| Exact-summary center |0|348|4266|+0.0004780912121935697|

All4368 nonempty requests pass the guard;246 zero-deletion cases are unchanged. Thus this grid supplies no observed fallback case, even though the implementation has a fallback branch. No guard-bound or declared gamma-distance violations were found. That observation is restricted to this finite grid and numerical tolerances. Halley is not a new algorithm, and a closer center than one Newton step is not a privacy improvement.

The two-Newton arm has access to the exact retained count for its extra step. The local candidate receives only the original model artifact and deleted counts. That access distinction matters, but in this family the retained count is a constant-size sufficient statistic, making exact retraining efficient and available. We do not claim a better overall family-specific mechanism.

## Population loss is a different endpoint

Among90 fixed groups, candidate worst-deletion expected loss is lower than source Newton in 48, higher in 12, and tied within 1e-10 in 30. Each arm chooses its own worst feasible deleted-positive count for each original count. These groups are deterministic numerical expectations under five authored Bernoulli populations, not estimates of natural prevalence or confidence intervals. The selected-request website view instead compares all policies on the very same request.

Noise remains fixed across the original four arms. Population loss need not rank centers in the same order: moving closer to the retained empirical optimum need not move closer to the original population optimum. The site shows the clean original model and Bernoulli entropy as labelled references, not achieved guarantees.

## Post-run completeness correction

CONTROL_COMPLETENESS_NOTE.md explicitly records a control added after the first run: exact retained-count retraining without noise. It is exact output-equivalent retraining for this special sufficient-statistic family. It is not differential privacy for retained records, a general unlearning theorem, or necessarily a population-risk minimizer. The added audit checks23070case/populationvalues and90 groups using60-digit Decimal calculations. It does not alter any original result. Its point mass and risk reference stay visible beside the four original matched-noise arms.

## Independent validation and reproduction

A separate60-digit Decimal oracle checked every center, derivative, guard and bound. A40-digit mpmath 1.3.0 whole-real-line tanh-sinh calculation checked all12424 distinct actual Gaussian center/scale pairs against the runner's truncated adaptive-Simpson integration. Maximum disagreement was 3.482014676592371e-11; maximum original training-root error was 9.56e-16. There were no unresolved guard-threshold cases. The prospectively specified integral tolerance is 2e-9 plus the saved omitted-tail bound. All90population aggregates and all summary endpoints were independently checked.

A fresh run on the recorded runtime produced identical scientific bodies for the manifest, case payload, populations and summary. Container gzip timestamps, execution metadata and timing are not scientific equality. The full-field portability comparator uses the prospectively frozen absolute 2e-9/relative 1e-10 numerical tolerances while requiring exact keys, order, types and discrete decisions. Same-runtime byte identity does not imply cross-platform bit identity.

The application is a useful deletion-review desk: choose a feasible request, inspect center error and matched output noise separately, switch between same-request and population-worst views, step through the update, and export the complete source-bound numerical review. It does not accept arbitrary private training data or validate legal deletion requests.
