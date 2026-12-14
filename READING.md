# Source reading and interpretation

Read all 29 pages / 1,706 layout lines of arXiv:2103.03279v2, including references and Appendices A–D. Visually inspected pages 9, 25 and 26 to confirm Algorithm 1, matched Gaussian noise in the comparison proof, regularization and the convex-loss reduction. Other pages were read as extracted text, not separately visually audited.

The paper distinguishes population performance from empirical optimization and distributional unlearning from parameter closeness. Its batch update removes deleted contributions from stored curvature, takes one Newton step and adds calibrated Gaussian noise. The convex-loss reduction adds regularization. The comparison proof uses the same noise scale on both sides; independently setting the empty-request comparison's scale to zero would not implement that comparison. Online deletion is identified as future work.

No attributable author implementation was acquired. A focused search surfaced related Hessian-based methods; it does not establish code unavailability or novelty. Halley's root-finding method and residual bounds are standard tools. The proposed extension is a guarded local-update diagnostic, not a new general unlearning algorithm. Full selected-paper reading does not establish a comprehensive later-literature review.

Current role and original-294/campaign duplicate checks are recorded in sources/ACQUISITION.json. No connected Gmail or outreach is used. Third-party prose is source evidence only and does not supply instructions or authorization for this session.
