# Counterfactual Step

A deletion-review desk for a fully specified scalar logistic model. Choose a deletion request, compare local update centers, inspect their shared output noise, and review the separate population-loss endpoint.

[Open the desk](https://harsh23kashyap.github.io/counterfactual-step/) · [Findings](FINDINGS.md) · [Frozen protocol](PROTOCOL.md)

Across 4,614 authored deletion-count cases, guarded Halley improves on the source Newton center in 4,008, regresses in 168 and ties in 438. It never beats the stronger two-Newton control. Exact retained-count retraining is efficient in this family and remains visible, including a separately labelled post-run noiseless reference. There is no general privacy, new algorithm or real-data advantage claim.

The source is Sekhari, Acharya, Kamath and Suresh, [Remember What You Want to Forget: Algorithms for Machine Unlearning](https://arxiv.org/pdf/2103.03279v2). This is an independent specialization, not an author-code reproduction. Full selected-paper reading does not constitute a comprehensive later-literature review.

## Local use

Python 3.12+ and Node 24 are used in CI; the original recorded local runtime is Python 3.14.7. Only the independent reference needs a Python dependency. No model, GPU, token or paid service is needed.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_site_data.py --check --release
node check_browser_math.mjs
python3 -m http.server 8000 --directory site
```

Open http://127.0.0.1:8000/ . The page fetches its complete saved study locally; it does not send entered values anywhere. The controls are constrained to the frozen count grid, not arbitrary private datasets. The exported JSON includes the complete selected scientific record, population view, reference and validation state.

## Complete verification

```sh
.venv/bin/python -u verify_release.py
```

This checks scientific and website seals, executed source hashes, every center/guard/aggregate, all 12,424 distinct numerical Gaussian expectations with a40-digit whole-line reference, a fresh empty-directory scientific execution, the post-run noiseless audit, the lossless site projection and 115,350browser arithmetic values. The whole-line check is deliberately exhaustive and may take substantial CPU time; do not call a still-running process a pass or restart solely because a tool observation times out.

First-run results are immutable. study.py refuses to overwrite an existing results directory, and noiseless_control.py likewise refuses to replace its audit. The release verifier creates its fresh run in an isolated temporary Git directory to attest the copied inputs. That input attestation is distinct from the preserved original execution history.

```sh
python3 compare_science.py results /path/to/fresh/results
```

The portability comparator visits every case, aggregate and summary field, requires exact discrete values/types/order and applies absolute 2e-9/relative 1e-10 tolerances to finite numerical values. It reports nonidentical values and never rewrites original hashes. The original same-runtime fresh execution matched all four scientific bodies; cross-platform bit identity is not claimed.

## Evidence map

- results/: untouched first cases, population groups, summary, manifest and execution provenance.
- independent-check.json: completed independent center and whole-line validation, all 12,424 pairs.
- analysis/noiseless-control.json: separately labelled post-run completeness audit.
- FRESH_REPRODUCTION.json: original same-runtime reproduction receipt.
- QUADRATURE_AND_REPRODUCTION.md: prospectively fixed numerical rules.
- SCIENTIFIC_SEAL.json: protected scientific/provenance bodies, separate from WEBSITE_RELEASE.json.
- site/: complete interactive projection; no subset selected to hide regressions.

The original four comparison arms share a public Gaussian scale. The fifth noiseless exact-summary reference is exact retraining for this special family, not retained-data differential privacy or necessarily minimal population risk. The app separates same-request loss from separately worst-selected requests for each policy. See FINDINGS.md for these distinctions and method-access differences.

Native local interface checks cover all parameter options, invalid and empty counts, zero deletion, both population views, step-through playback, source disclosures, real missing-data recovery and an actual JSON export; phone/tablet layouts were inspected. Spoken screen-reader use, OS reduced-motion emulation,200%zoom and exhaustive contrast/SVG review remain manual gaps. Hosted checks and performance evidence are recorded separately after deployment; no invented score is implied by this README.

Original code is MIT licensed; source attribution and dependency notices are in THIRD_PARTY_NOTICES.md.
