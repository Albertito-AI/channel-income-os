# Why does a video earning USD 80 per thousand views need an audit?

A high rate can be mathematically correct and still be a poor guide to the next
decision. In this lesson you will reconstruct two rates from the synthetic
Channel Income OS example and decide which questions to ask before using them.

## Start with the denominator

Open the [video export](sample_data/videos.csv) and find `vid008`, *A Tiny
Philosophy of Courage*. Its RPM column says USD 40.00. The
[action queue](docs/demo/action_queue.csv) gives an effective RPM of USD 80.00.
Can both numbers be transcribed correctly?

The [calculation](src/channel_income_os/models.py) uses estimated revenue
divided by views, multiplied by 1,000. With USD 1.60 from 20 views, that gives
`1.60 / 20 × 1,000 = 80`. The export really does say 40. The two figures
disagree, and the files alone cannot explain why. Reconcile the period, revenue
attribution and definitions before relying on the exported figure.

There is a second reason for caution. A change of just USD 0.20 in the amount
attributed to those same 20 views would shift effective RPM by USD 10. The
[classifier](src/channel_income_os/analysis.py) flags `REVENUE_AUDIT` because
revenue is positive, the sample falls below 25 views and effective RPM reaches
the top five per cent threshold. It does not test whether the two RPM fields
agree. Correcting the exported figure alone would leave that decision intact.

## Reconstruct the channel scenario

The [channel summary](sample_data/channel_summary.csv) covers 1 to 28 September
2026. It records USD 17.90 and 14,500 views. The [report](docs/demo/report.md)
displays USD 1.23 per thousand views. Keep the unrounded rate when reproducing
the USD 10,000 target scenario.

```text
Required views = 10,000 × 14,500 / 17.90 ≈ 8,100,559
```

This calculation asks how many views would be required if the rate held. It
does not say how quickly the channel could reach them or whether the mix of
viewers would remain the same.

## Try it

1. Sum the 12 entries in the video export. By how much do the views and revenue
   differ from the summary? Which denominator reproduces the report?
2. Suppose someone changes only the rights status of `vid008` to `hold`. Which
   decision comes first? Find a real example of that priority in the demo queue.
3. Give one reason why the result for `vid009` merits an experiment and describe
   what you would keep fixed.

## Answer key

1. The rows total 14,040 views and USD 17.90. The summary has 460 more views and
   the same revenue. The report uses 14,500. The difference calls for a check
   of export coverage, and does not establish why any views are missing.
2. `RIGHTS_HOLD` comes first, as it does for `vid004` in the demo. The earlier
   revenue question still needs investigation. A queue shows one priority per
   video.
3. `vid009` retains about 72.7% of its running time on average but has only 100
   views. Its `IMPROVE_DISCOVERY` label suggests a test. For example, compare
   one new thumbnail against the original, keeping the title and content fixed.
   Compare click-through rates over comparable windows and check retention too.
   Changes in traffic sources could still explain a difference.

All figures here are synthetic. Keep private exports out of public repositories.
See the [export guide](docs/EXPORT_GUIDE.md) for the expected inputs.
