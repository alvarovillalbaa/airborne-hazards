# AE-11 · Civilian rotorcraft encounters and impact tolerance

**The investigation identified a prevention opportunity. It cannot establish
that a particular intervention would have saved this flight.** The
[NTSB's completed Hudson River investigation](https://www.ntsb.gov/investigations/Pages/ERA25MA171.aspx)
attributes the 10 April 2025 breakup near Jersey City to main-rotor blade
failure after collision with a bird, likely a brant goose, followed by severe
imbalance. It identifies insufficient bird-impact design requirements and
limitations of local forecasting as contributors. The
[December 2026 recommendations](https://www.ntsb.gov/safety/safety-recs/recletters/A-26-068-076.pdf)
address both impact tolerance and improved local forecasting. Their publication
does not demonstrate that a particular aircraft would survive the event.

## What the archive can tell us

The [FAA-hosted ARAC Rotorcraft Bird Strike Working Group report](https://www.faa.gov/regulations_policies/rulemaking/committees/documents/media/ARAC%20RBSWG%20Final%20Report.pdf#page=21)
reports 3.99 and 5.95 bird strikes per 100,000 flight hours in 2010 and
2014 near Figure 4. The reported rate ratio is 1.49. If reporting completeness
varies independently between 50, 75 and 100% in those years, the implied
ratio spans 0.75–2.98. The trend in underlying risk cannot be inferred
without evidence about reporting. These are historical rates, unrelated
to any particular operator.

In Table 2, 46 of 1,232 Part 27 events and 20 of 332 Part 29 events
with known counts involved multiple birds. Two unclassified reports remain
in the archive totals. Counts alone give no local crash probability.
A site-and-year holdout using the [FAA strike database](https://www.faa.gov/airports/airport_safety/wildlife)
would require compatible flight-hour denominators, reporting histories,
benign windows, time-aligned observations and review of missing cases.
We have no such validation sample.

## Synthetic comparison

We tested whether a hypothetical local information channel could reduce
missed or late encounters by 15% while keeping false alerts at or below
30 per 1,000 benign windows. Separate thresholds calibrated against 12,000
pilot windows remain fixed across three disjoint streams with 18,000 windows
each. Positive windows are deliberately enriched to 5%, including large
birds, smaller birds and other objects. Both scores use the same event
and background noise. No real sensor or pilot behavior is represented.

| Environment | Coarse misses or late | Combined misses or late | Combined false alerts per 1,000 | Relative reduction with 3 s delay |
|---|---:|---:|---:|---:|
| Estuary | 731 / 930 | 541 / 930 | 21.3 | 18.1% |
| City | 717 / 877 | 438 / 877 | 57.0 | 28.4% |
| Low visibility | 702 / 875 | 677 / 875 | 28.6 | 3.1% |

The middle columns use zero additional delay. Only the two estuary
comparisons cleared both requirements. The city channel introduced enough
bias to break the workload constraint. The low-visibility channel delivered
little benefit. The simulated signal quality, lead times and five-second
definition of timeliness are assumptions rather than alerting guidance.

An independent sensitivity credits hypothetical impact tolerance with
a 40% reduction in residual severity weight. For example, 1,144 weighted
estuary misses become 686.4 at zero additional delay. That reduction
is imposed by construction, with arbitrary weights and no crash, mortality
or blade-survival interpretation. A meaningful prevention assessment needs
both validated encounter forecasts and independently measured impact-tolerance
data. Keeping those questions separate avoids treating an alert as evidence
that a collision could have been avoided.

## Reproduction

From this directory, run `python3.12 -B run.py --verify`. The command recomputes
the pilot and main results, checks the registered invariants and compares all
bytes with [the first capture](result.json). The [protocol](protocol.json)
precedes that capture. The result records SHA-256 digests of the local inputs.
The calculations use the Python standard library offline. Each sensitivity case
is a point in the specified grid. Repeated conditions provide no additional
independent measurements.
