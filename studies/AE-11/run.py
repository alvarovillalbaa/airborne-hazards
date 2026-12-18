"""Offline burden sensitivity for synthetic civil rotorcraft encounters."""

from math import isclose
from random import Random
from statistics import median
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLAN = json.loads((HERE / "protocol.json").read_bytes())
INPUTS = [Path(__file__).resolve(), HERE / "protocol.json"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()



def archival_context():
    source = PLAN["observed"]
    rates = source["reports_per_100k_flight_h"]
    factors = PLAN["reporting_fractions"]
    ratios = [rates["2014"] / rates["2010"] * early / late for early in factors for late in factors]
    counts = source["events_1990_to_2016_02"]
    require(sum(counts["part_27"]) == 1233 and sum(counts["part_29"]) == 333, "table totals")
    return {"reported_rate_ratio": round(rates["2014"] / rates["2010"], 5),
            "reporting_sensitivity_ratio": [round(min(ratios), 5), round(max(ratios), 5)],
            "multiple_pct_known": {k: round(100 * (v[1] + v[2]) / sum(v[:3]), 4)
                                   for k, v in counts.items()}}


def stream(name):
    config = PLAN["environments"][name]
    rng = Random(config["seed"])
    for _ in range(config["windows"]):
        kind = rng.randrange(3) if rng.random() < PLAN["synthetic_prevalence"] else None
        background = rng.gauss(0, .35)
        coarse = background + rng.gauss(0, 1)
        local = background + rng.gauss(0, 1) + config["local_bias"]
        if kind is not None:
            coarse += (1.7, 1.0, 1.3)[kind]
            local += (2.5, 1.6, 2.0)[kind] * config["visibility"]
        # Time between the hypothetical observation and encounter, same for both arms.
        lead = rng.uniform(2, 18)
        yield kind, coarse, local, lead


def classify(events, label):
    a, b = PLAN["score_weights"][label]
    return [(kind, a * coarse + b * local, lead) for kind, coarse, local, lead in events]


def calibrate(events):
    negatives = sorted(score for kind, score, _ in events if kind is None)
    # Strictly below the cut is negative. Check both neighbors at the budget.
    cut = next(k / 10 for k in range(-50, 101)
               if negatives[-(len(negatives) * 30 // 1000 + 1)] < k / 10)
    require(1000 * sum(x >= cut for x in negatives) <= len(negatives) * 30, "budget")
    require(1000 * sum(x >= round(cut - .1, 1) for x in negatives) > len(negatives) * 30,
            "smallest qualifying threshold")
    return cut


def score(events, cut, delay):
    labels = PLAN["classes"]
    loads = PLAN["severity_weights"]
    by_kind = {name: {"miss": 0, "late": 0, "timely": 0} for name in labels}
    leads = []
    false_pos = true_neg = 0
    for kind, value, lead in events:
        if kind is None:
            false_pos += int(value >= cut)
            true_neg += int(value < cut)
        elif value < cut:
            by_kind[labels[kind]]["miss"] += 1
        else:
            leads.append(lead - delay)
            key = "timely" if lead - delay >= PLAN["timeliness_s"] else "late"
            by_kind[labels[kind]][key] += 1
    pos = sum(sum(c.values()) for c in by_kind.values())
    require(pos + false_pos + true_neg == len(events), "confusion accounting")
    misses = sum(c["miss"] + c["late"] for c in by_kind.values())
    burden = sum(loads[i] * (by_kind[k]["miss"] + by_kind[k]["late"]) for i, k in enumerate(labels))
    audit = [loads[kind] for kind, value, lead in events
             if kind is not None and not (value >= cut and lead >= delay + PLAN["timeliness_s"])]
    require(len(audit) == misses and sum(audit) == burden, "miss and burden audit")
    residual = [round(burden * (1 - relief), 4) for relief in PLAN["tolerance_effect"]]
    require(isclose(residual[1] / .6, residual[0]), "tolerance response")
    return {"positive": pos, "benign": true_neg + false_pos, "miss_or_late": misses,
            "false_alerts": false_pos, "per_1000": round(1000 * false_pos / (true_neg + false_pos), 5),
            "median_lead_s_on_alerted_positives": round(median(leads), 4) if leads else None,
            "residual_weighted_burden": residual, "by_kind": by_kind}


def campaign(pilot):
    train = list(stream("pilot"))
    cuts = {name: calibrate(classify(train, name)) for name in PLAN["score_weights"]}
    rows = []
    for env in PLAN["environments"]:
        if (env == "pilot") != pilot:
            continue
        tape = list(stream(env))
        last = {}
        for delay in PLAN["additional_latency_s"]:
            arms = {name: score(classify(tape, name), cut, delay) for name, cut in cuts.items()}
            for name, arm in arms.items():
                require(arm["miss_or_late"] >= last.get(name, 0), "latency monotonicity")
                last[name] = arm["miss_or_late"]
            gain = 1 - arms["combined"]["miss_or_late"] / arms["coarse"]["miss_or_late"]
            rows.append({"environment": env, "additional_delay_s": delay, "arms": arms,
                         "gain_pct": round(100 * gain, 3),
                         "pass": gain >= .15 and arms["combined"]["per_1000"] <= 30})
    require(len(rows) == (2 if pilot else 6), "environment and delay coverage")
    return {"summary": {"archive": archival_context(), "cuts": cuts, "comparisons": len(rows),
                        "passed": sum(r["pass"] for r in rows)}, "rows": rows}

def main():
    parser = argparse.ArgumentParser(description=PLAN["hypothesis"])
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("pilot", "capture", "verify"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    bindings = {str(f.relative_to(REPO)): digest(f) for f in INPUTS}
    data = {"study": PLAN["study"], "version": PLAN["version"], "inputs_sha256": bindings,
            "evidence": PLAN["evidence"], "pilot": campaign(True)}
    if args.pilot:
        print(json.dumps(data["pilot"]["summary"], sort_keys=True))
        return
    data["main"] = campaign(False)
    require(bindings == {str(f.relative_to(REPO)): digest(f) for f in INPUTS}, "inputs changed")
    path = HERE / "result.json"
    payload = encode(data)
    if args.capture:
        with path.open("xb") as file:
            file.write(payload)
    require(path.read_bytes() == payload, "replay differs from first capture")
    print(json.dumps(data["main"]["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
