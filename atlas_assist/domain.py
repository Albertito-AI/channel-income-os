"""Explain a click-through change across matched, disjoint traffic segments."""
from fractions import Fraction

DESCRIPTION = (
    "Separate a video's change in click-through rate (CTR) into traffic mix and "
    "within-segment changes. Supply every non-overlapping traffic segment, once, "
    "with impressions in both matched windows. Use percentage CTR, e.g. 4 for 4%."
)
_COUNT = {"type": "integer", "minimum": 1, "maximum": 10**12}
_RATE = {"type": "number", "minimum": 0, "maximum": 100}
_FIELDS = {
    "before_impressions": _COUNT, "after_impressions": _COUNT,
    "before_ctr_percent": _RATE, "after_ctr_percent": _RATE,
}
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["segments"],
    "properties": {"segments": {
        "type": "array", "minItems": 1, "maxItems": 50,
        "items": {"type": "object", "additionalProperties": False,
                  "required": list(_FIELDS), "properties": _FIELDS},
    }},
}
EXAMPLE = {"segments": [
    {"before_impressions": 900, "before_ctr_percent": 10,
     "after_impressions": 100, "after_ctr_percent": 11},
    {"before_impressions": 100, "before_ctr_percent": 2,
     "after_impressions": 900, "after_ctr_percent": 3},
]}


def analyse(data: dict) -> dict:
    """For weights w and rates r, delta(w*r) = mean(w)*delta(r) + mean(r)*delta(w)."""
    rows = data["segments"]
    n0 = sum(r["before_impressions"] for r in rows)
    n1 = sum(r["after_impressions"] for r in rows)
    before = after = within = mix = Fraction(0)
    changes = []
    contributions = []
    for i, row in enumerate(rows, start=1):
        w0 = Fraction(row["before_impressions"], n0)
        w1 = Fraction(row["after_impressions"], n1)
        r0 = Fraction(str(row["before_ctr_percent"]))
        r1 = Fraction(str(row["after_ctr_percent"]))
        before += w0 * r0
        after += w1 * r1
        changes.append(r1 - r0)
        rate_part = (w1 + w0) * (r1 - r0) / 2
        mix_part = (r1 + r0) * (w1 - w0) / 2
        within += rate_part
        mix += mix_part
        contributions.append({"segment": i, "within_pp": float(rate_part), "mix_pp": float(mix_part)})

    delta = after - before
    reversal = all(c * delta < 0 for c in changes)
    return {
        "before_ctr_percent": float(before), "after_ctr_percent": float(after),
        "change_pp": float(delta), "within_pp": float(within), "mix_pp": float(mix),
        "strict_reversal": reversal, "contributions": contributions,
        "next": (
            "Every segment moved against the aggregate. Compare traffic shares before judging packaging."
            if reversal else
            "Check segment coverage, window length and concurrent changes in the experiment ledger."
        ),
        "scope": ("Percentage points (pp) using midpoint weights and rates, one-based segment order. "
                  "Rounded input rates affect the result. No causal attribution or rights clearance."),
    }
