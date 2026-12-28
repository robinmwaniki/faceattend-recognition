# Confidence intervals for offline evaluation rates

The recognition evaluation package provides a Wilson score interval helper for
binomial proportions computed from aggregate integer counts. It can be used to
report uncertainty alongside FAR, FRR, APCER or BPCER counts after a governed
evaluation has been approved.

The default z-score corresponds to a two-sided nominal 95% interval. The
calculation accepts only successes and trials; it does not inspect raw scores,
images, embeddings, models or employee records. Boundary cases with zero or all
observed events produce non-degenerate intervals rather than a false claim of
certainty.

A confidence interval quantifies sampling uncertainty under the binomial
assumptions. It does not correct a biased or unrepresentative dataset, account
for repeated observations from the same identity, establish subgroup fairness,
select an operating threshold, or demonstrate production accuracy. Evaluation
reports must include the dataset governance, sampling unit, sample counts,
identity-disjoint split design and limitations. Do not treat synthetic test
fixtures as model-performance evidence.

This is an offline statistical utility only. It does not load a model, process
biometric data, enable recognition endpoints, or authorize biometric collection.
