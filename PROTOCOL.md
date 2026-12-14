# Guarded local updates, matched noise and population performance

## Question and scope

Can a guarded Halley proposal improve the paper's one-Newton-step center in a small regularized logistic family, while retaining the same declared Gaussian scale? Does any center improvement survive in expected population loss, and how does it compare with stronger controls?

This is an independent formula-based, one-dimensional specialization of the selected paper, not author-code execution, a deep-network experiment, an online-unlearning extension or a reproduction of a high-dimensional deletion-capacity theorem. Halley updates, sufficient statistics and residual bounds are established tools; novelty is not claimed. The practical addition is an inspectable decision desk separating center error, noise calibration and population loss. Do not call a small parameter error a general privacy certificate or claim compliance for real user data.

## Fixed family and complete finite cohort

Binary labels y in {0,1}, a single constant feature, base loss f(w,y)=softplus(w)−yw. Add regularization lambda*w²/2 during training and deletion. Let q=sigmoid(w). Then:

- gradient q−y+lambda*w;
- Hessian H=q(1−q)+lambda;
- third derivative T=q(1−q)(1−2q);
- global Hessian-Lipschitz bound M=1/(6*sqrt(3));
- base-loss Lipschitz constant L=1; regularized optimizers lie in |w|<=1/lambda, where 2L is a conservative regularized-loss bound.

Grid fixed before outcomes:

- original n in {16,64};
- lambda in {1/8,1/2,2};
- batch size m in {0,n/8,n/4};
- every original positive-label count k=0..n;
- every feasible deleted positive-label count j=max(0,m−(n−k))..min(k,m).

This is 18 public configurations and 4,614 full deletion-count cases. Count configurations represent sufficient statistics of authored binary-label datasets; they are not independent empirical samples. Preserve every boundary, zero-deletion case, guard fallback and regression. There is no random train/test selection or post-outcome hyperparameter tuning.

Compute the original regularized optimum by deterministic bisection of q+lambda*w=k/n on [−1/lambda,+1/lambda], stopping when the midpoint cannot change in binary64 (at most 200 iterations). Record its gradient residual. The exact-summary retained control solves the same equation with (k−j)/(n−m). It stores the positive count and total count, requiring constant memory for this special family and no raw retained examples. This strong structured-family control must remain visible; matching it is not a general-data exact-unlearning result.

## Fixed policies and access boundaries

Training artifact for the local policies contains only n, w_hat, H, T, and the numerical training-gradient residual. Deletion input contains m and j (the deleted batch's sufficient statistics), with lambda public. The source and candidate local-update functions must not receive k, the retained positive fraction, the exact retained optimum or population p. The checker/scorer may use those quantities.

1. Source-formula center: compute the retained Hessian by subtracting deleted curvature and renormalizing, as in equation (7), and use equation (8). Here curvature is label-independent, but retain the explicit source computation. The sum of deleted gradients is m*(q+lambda*w_hat)−j. No extra optimization step, clipping or outcome-dependent damping.
2. Candidate: a standard Halley proposal using the local retained gradient g0, Hessian H0 and third derivative T0 at w_hat. Include the stored numerical training residual: g0=(n*training_residual−deleted_gradient_sum)/(n−m). Set D=2*H0²−g0*T0 and h=−2*g0*H0/D. Require finite D>0, finite h, and |w_hat+h|<=1/lambda+1e−12.
3. Strong two-Newton control: start at the source center and take one additional Newton step with the exact retained count. This is a stronger sufficient-statistic control with additional retained-summary access, not an access-matched source method.
4. Exact-summary control: deterministic retained bisection. Its center error against the same retraining rule is zero by construction. No approximate policy can improve on that center endpoint.

For m=0, all four policies return the unchanged original training output and no update is attempted. This identity is compared against the same training algorithm, rather than treating numerical root residual as a deletion.

## Candidate guard and fixed noise

For a proposed displacement h, use the gradient Taylor/Hessian-Lipschitz bound and strong convexity to define

B(h) = (|g0+H0*h| + M*h²/2 + eta)/lambda,
eta = 1e−12*(1+|g0|+|H0*h|).

The small fixed padding is a numerical precaution, not a proof of all possible IEEE rounding. Independently check every accepted finite case against a high-precision retained root. Never describe this as a globally verified floating-point proof.

Fix epsilon=1 and delta=0.01. Use the conservative regularized-loss bound L_tilde=2 in the source expression:

gamma = 2*M*m²*L_tilde²/(lambda³*n²),
sigma = gamma*sqrt(2*ln(1.25/delta))/epsilon.

Accept the Halley proposal only if all domain checks pass and B(h)<=gamma; otherwise return the unchanged source-formula center with an explicit reason. Do not silently modify the proposal or select it using the exact retained optimum, population loss or future outcomes. Record source and proposal bounds, accepted/fallback state and true center errors separately.

All four output mechanisms use Gaussian noise with this same public configuration's sigma. The no-deletion counterfactual used for a given batch comparison is the exact retained center with the SAME sigma(n_public,m_public,lambda). Do not recompute it from an empty actual request or choose a smaller data-dependent scale. When the public budget m=0, sigma=0 and all outputs are the same unchanged model.

Verify finite-case center distances to the exact-summary output against gamma, with the numerical tolerance stated. This is an audit of these finite Gaussian comparisons under declared assumptions, not a distribution-free certificate for arbitrary models or an extension of the paper's theorem. No noise reduction or privacy improvement is claimed.

## Endpoints

Primary: paired absolute center error of candidate minus source over all 4,614 cases, with finite-grid mean and win/tie/loss counts using an absolute tie threshold 1e−12. Report the same comparison against strong two-Newton and exact-summary controls. Include every fallback and zero-deletion case; a better center than one source step must not be presented as better than exact-summary retraining. No confidence interval or natural prevalence estimate.

Secondary: guard acceptance/fallback reasons; violations of B as an empirical bound against an independently computed retained root; center-distance-versus-gamma checks; and all pre-/post-noise population-loss comparisons below. Any unexpected bound or invariant failure stops scoring and is preserved; do not tune the guard after seeing failures.

Population p is fixed to {1/10,1/4,1/2,3/4,9/10}. For each public configuration, p and policy, compute expected base-loss risk under W=mu+sigma*Z, Z standard normal:

E[f(W,Y)] = E[softplus(W)]−p*mu.

Integrate the Gaussian expectation deterministically with adaptive Simpson quadrature over Z in [−10,10], splitting at Z=−mu/sigma when interior, absolute tolerance 5e−11 per integral, maximum depth24 with failure if the requested tolerance remains unmet. Use stable softplus. Bound and record the omitted normal-tail contribution using softplus(x)<=ln2+|x| and Gaussian tail moments; do not equate truncation with exact whole-line integration. For sigma=0 evaluate directly. Symmetry may be used without rounding/bucketing model centers.

Average over k using exact rational binomial probabilities for each rational p, converting at the final weighted sum. Within each k choose the worst feasible deletion j separately for each policy, as in adversarial deletion risk. Store all case risk values and each worst-j choice so that this is not confused with a same-request causal comparison. There are 90 configuration/population groups. Compare excess base population loss with Bernoulli entropy, and show clean-original/no-deletion model risk separately. Do not select lambda or candidate acceptance using p or these risk values. Population behavior can differ from proximity to retraining; neither endpoint substitutes for the other.

## Provenance and validation gates

Commit this protocol before scientific implementation and outcomes, then commit the runner before executing. First results refuse overwrite; unexpected execution/checker/guard-bound/numerical failure preserves FIRST_FAILURE and stops scoring. No model, MPS/GPU, private data or paid API is used; do not overlap the existing Mert model process.

A separate oracle must regenerate all cases and access boundaries without importing the local-update implementation. Use Decimal with at least60digits for sigmoid/root/derivative and center checks, including symmetric/boundary cases and m=0. Check all primary endpoints, guard states, retained-root bounds and summary arithmetic. Independently validate Gaussian expectations (all unique center/scale pairs or a separately specified rigorous error bound) using an alternate integration scheme or high-precision quadrature, and verify all 90 weighted adversarial-risk groups. Freeze the chosen independent quadrature implementation before scoring. Do not claim full risk validation from a few sampled integrals.

Fresh empty-directory execution must reproduce every scientific body, with timing metadata excluded. A website must project all cases/configurations without filtering losses or fallbacks and check its shipped arithmetic against saved records.

## Application

Build a polished, distinct update-review desk. Begin with the actual result, then let a reader inspect a deletion batch, compare all four centers, see the fixed noise scale and gamma/bound, and examine the separate expected population-risk view. Include concise charts, a finite step-through explanation and JSON export with assumptions and the exact selected record. Explicitly state that no real-data or high-dimensional experiment is run and that the counterfactual uses matched noise. Native desktop/phone/keyboard/error/export checks and exact-head artifact/committed/hosted runtime verification are required before marking published. Record missing performance/accessibility evidence. No email, form or other outreach.
