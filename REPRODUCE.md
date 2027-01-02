# Channel income · Reproducibility exercise

**A report shows a blank revenue cell beside a genuine zero. Can the two rows be totalled?**

Use the [2 January 2027 source snapshot](https://github.com/Albertito-AI/channel-income-os/tree/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9). Write down your decision and the passage or value on which it depends before opening the guide.

<details>
<summary>Review the reasoning</summary>

Preserve the difference between unobserved revenue and an observed zero. Record the reporting period, unit and coverage beside any subtotal.

**Boundary of the conclusion**
Avoid projecting income from incomplete exports.

</details>

## Find the evidence

- [README.md](https://github.com/Albertito-AI/channel-income-os/blob/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9/README.md)
- [docs/METHODOLOGY.md](https://github.com/Albertito-AI/channel-income-os/blob/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9/docs/METHODOLOGY.md)
- [docs/EXPORT_GUIDE.md](https://github.com/Albertito-AI/channel-income-os/blob/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9/docs/EXPORT_GUIDE.md)
- [DISCLAIMER.md](https://github.com/Albertito-AI/channel-income-os/blob/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9/DISCLAIMER.md)
- [src/channel_income_os/ingest.py](https://github.com/Albertito-AI/channel-income-os/blob/9ed35d2144f57f7bcdab4b207ebc9ca81042cfc9/src/channel_income_os/ingest.py)

## Compare the workflow

Aggregate the same fictional income rows by month, separating an all-missing month from a recorded zero.

Use [pandas DataFrame.sum](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sum.html) as the reference point. Keep inputs and scoring criteria fixed. Record errors before comparing elapsed times.

- **Measure** Missing months preserved and differences in totals after rounding to the stated unit.
- **Scope** Set min_count to one. Use one currency, identical periods and no extrapolation.

This is a comparison design. It makes no claim of superiority.

## Check a local copy

The following command checks the selected bytes at the linked revision from the repository root using GNU coreutils. It reads local files only. If a file differs, check the revision and line endings before relying on it. A later revision may legitimately differ.

```sh
sha256sum --check <<'DIGESTS'
698ddf47df6596b98af8bce65318446185f32e15dcdc11081bd1ed4eaec6742d  README.md
b4288068824fe08764dd5dbaca50ec303986a96c46e0b08a6c7b48c1d606a08d  docs/METHODOLOGY.md
102b6c9801fa8018d0442a24127cabeaa5fc605e4a4ca3190be82ed212c5de54  docs/EXPORT_GUIDE.md
51ccfdc9467207c8e1a6eb848ef0e09a8e764173086c6648dff59ff5b2e17321  DISCLAIMER.md
242b8fe6ef43982ac78353c60e7282f39f25cdab36dce1f59a9cf4ffb98c3ea4  src/channel_income_os/ingest.py
DIGESTS
```

These digests check the selected files. They cannot establish the correctness of a decision. Keep your source revision, evidence, decision and any unresolved issue together.
