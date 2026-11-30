"""H5 · Honest count ranges: the frozen function (step 3).

Every count C4 prints gets a likely range, set by split conformal prediction on the 605 clean validation photos
(Plan_3_Honest_Count_Ranges.md, section 4). This file fits nothing: every q comes from ranges.json (per photo) or
question_ranges.json (per benchmark question), which step3_build.py wrote from validation files only.

    from count_ranges import count_range, sentence
    centre, low, high, note = count_range(r11_count=0, grader_count=52, source="other", hazard="quake")
    sentence(centre, low, high, note, source="other")
    # 'about 52 destroyed buildings (likely 9 to 95). Our two models disagree here; check this area by eye.'

    python count_ranges.py        runs the self-test: the plan's five worked examples (section 4)

Inputs, per photo:
  r11_count     blobs of the class in R11's map: 8-connected, at least 20 pixels (H2's rule)
  grader_count  SAM 3 outlines that the grader (seed 42, the one C4 uses) gives the class, at least 20 pixels
  source        "xBD" for xBD photos, "other" for all others (C4 uses R11 on xBD photos, the grader on the others)
  hazard        "quake", "wind", "water", "fire" or "other"; hazard_of(event_of(image_name)) gives it
  cls           "destroyed" (variant G) or "damaged" (variant G2)

Wording (plan section 8): "about {centre} (likely {low} to {high})", with "buildings" on the sharper photos and
"areas" on xBD photos, whose counts are patches of pixels. A 0 to 0 range is worded "none found". A range wider
than 10 adds "check this area by eye", and "our two models disagree here" only when the two counts differ.

The question-level ranges (question_range, blind_question_range) are for the O2 score only, never for reports:
the benchmark asks about a class only when the photo has some, so their true answers are always at least 1.
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = "sqrt(max(r11, grader)) + 1 + |r11 - grader|"
HAZARDS = ("quake", "wind", "water", "fire", "other")
SOURCES = ("xBD", "other")
_loaded = {}


# ---------------------------------------------------------------- shared pieces (as in the pilots)
def event_of(name):
    """turkey_earthquake1_post_573.png -> turkey_earthquake (copied from pilot_count_ranges.py)."""
    return re.sub(r"\d*(_\d+)?_post.*$", "", name)


def hazard_of(event):
    """An event's hazard group (copied from pilot_count_ranges.py)."""
    if "earthquake" in event:
        return "quake"
    if "hurricane" in event or "tornado" in event:
        return "wind"
    if "flood" in event or "tsunami" in event:
        return "water"
    if "fire" in event:
        return "fire"
    return "other"   # explosions, volcano


def scale(r11, grader):
    """Bigger counts and bigger disagreement between the two models both give a bigger scale."""
    return math.sqrt(max(r11, grader)) + 1 + abs(r11 - grader)


def centre_of(r11, grader, source):
    """C4's count: R11's on xBD photos, the grader's on the others."""
    return r11 if source == "xBD" else grader


def group_key(parts, r11, grader, source, hazard, busy_at, cls=None):
    """The calibration group, e.g. "quake|busy". Busy: either model counts busy_at or more."""
    value = {"hazard": hazard, "source": source, "class": cls,
             "busy": "busy" if max(r11, grader) >= busy_at else "calm"}
    return "|".join(value[p] for p in parts)


def bounds(centre, q, s):
    """[centre - q*s, centre + q*s], rounded inward to whole counts, never below 0 (as pilot_count_ranges_c4.ranges)."""
    return max(0, math.ceil(centre - q * s - 1e-9)), math.floor(centre + q * s + 1e-9)


def q_hat(scores, alpha):
    """Split-conformal quantile: the ceil((m+1)(1-alpha))-th smallest score; infinite when there are too few
    scores (fewer than 9 at alpha 0.10). As pilot_count_ranges.q_hat."""
    m = len(scores)
    k = math.ceil((m + 1) * (1 - alpha))
    return math.inf if k > m else sorted(scores)[k - 1]


def calibrate(truth, centre, s, keys, alpha):
    """q per group and pooled, from calibration rows. A group with an infinite q uses the pooled q (as
    pilot_count_ranges_c4.ranges). Used by step3_build.py to write the JSON files; never called on test data."""
    scores = [abs(t - c) / x for t, c, x in zip(truth, centre, s)]
    by_group = {}
    for k, e in zip(keys, scores):
        by_group.setdefault(k, []).append(e)
    q = {}
    for k in sorted(by_group):
        qg = q_hat(by_group[k], alpha)
        q[k] = {"n": len(by_group[k]), "q": qg if math.isfinite(qg) else None}
    return {"q_pooled": q_hat(scores, alpha), "q": q}


def q_of(table, key):
    """The group's q, or the pooled q when the group was too small or never seen in calibration."""
    entry = table["q"].get(key)
    return entry["q"] if entry is not None and entry["q"] is not None else table["q_pooled"]


def _load(name):
    if name not in _loaded:
        with open(os.path.join(HERE, name), encoding="utf-8") as fh:
            spec = json.load(fh)
        if spec.get("scale") != SCALE:
            raise ValueError(f"{name} was built for another scale: {spec.get('scale')!r}")
        _loaded[name] = spec
    return _loaded[name]


def _counts(r11_count, grader_count):
    if r11_count is None or grader_count is None:
        raise ValueError("both counts are needed. The ranges were calibrated with R11 and the grader together; "
                         "a range for one model alone (C1, plan section 10) is not frozen")
    r, g = int(r11_count), int(grader_count)
    if r != r11_count or g != grader_count or r < 0 or g < 0:
        raise ValueError(f"counts must be whole numbers, 0 or more: {r11_count!r}, {grader_count!r}")
    return r, g


def _check(source, hazard=None):
    if source not in SOURCES:
        raise ValueError(f"source must be one of {SOURCES}: {source!r}")
    if hazard is not None and hazard not in HAZARDS:
        raise ValueError(f"hazard must be one of {HAZARDS}: {hazard!r}")


# ---------------------------------------------------------------- per photo: the ranges that ship
def count_range(r11_count, grader_count, source, hazard, cls="destroyed"):
    """(centre, low, high, note) for one photo's count of one class. The centre is C4's count, so the range always
    contains the number the report prints. note is "none found", a "check by eye" note, or ""."""
    spec = _load("ranges.json")
    if cls not in spec["classes"]:
        raise ValueError(f"cls must be one of {tuple(spec['classes'])}: {cls!r}")
    _check(source, hazard)
    r, g = _counts(r11_count, grader_count)
    table = spec["classes"][cls]
    centre = centre_of(r, g, source)
    s = scale(r, g)
    low, high = bounds(centre, q_of(table, group_key(table["groups"], r, g, source, hazard, spec["busy_at"])), s)
    if low == 0 and high == 0:
        note = "none found"
    elif high - low > spec["check_by_eye_above"]:
        note = ("our two models disagree here; " if r != g else "") + "check this area by eye"
    else:
        note = ""
    return centre, low, high, note


def sentence(centre, low, high, note, source, cls="destroyed"):
    """The wording for reports and the website (plan section 8)."""
    unit = "area" if source == "xBD" else "building"
    if note == "none found":
        return f"No {cls} {unit}s found."
    text = f"about {centre} {cls} {unit}{'' if centre == 1 else 's'} (likely {low} to {high})"
    return text + (f". {note[0].upper()}{note[1:]}." if note else "")


# ---------------------------------------------------------------- per question: the O2 score only
def question_range(r11_count, grader_count, source, cls):
    """(centre, low, high) for one counting question, groups class x source. For the O2 score, never for reports."""
    spec = _load("question_ranges.json")
    _check(source)
    r, g = _counts(r11_count, grader_count)
    centre = centre_of(r, g, source)
    low, high = bounds(centre, q_of(spec["ours"], f"{cls}|{source}"), scale(r, g))
    return centre, low, high


def blind_question_range(source, hazard, cls):
    """(centre, low, high) from the blind rule, which never sees the photo: it knows the class, the source and the
    hazard, and its centre is the median true answer of its group. A group with fewer than 9 calibration questions
    uses the class x source median and the pooled q."""
    blind = _load("question_ranges.json")["blind"]
    _check(source, hazard)
    entry = blind["groups"].get(f"{cls}|{source}|{hazard}")
    if entry is not None and entry["q"] is not None:
        centre, q = entry["centre"], entry["q"]
    else:
        centre, q = blind["fallback_centre"][f"{cls}|{source}"], blind["q_pooled"]
    low, high = bounds(centre, q, 1.0)
    return centre, low, high


# ---------------------------------------------------------------- self-test
EXAMPLES = [  # plan section 4: image, source, truth, R11, grader -> centre, low, high
    ("turkey_earthquake1_post_573.png", "other", 30, 0, 52, 52, 9, 95),
    ("turkey_earthquake4_post_785.png", "other", 27, 0, 28, 28, 3, 53),
    ("portugal_wildfire_00000666_post_disaster.png", "xBD", 9, 12, 8, 12, 6, 18),
    ("hawaii_wildfire_post_995.png", "other", 121, 15, 166, 166, 34, 298),
    ("pinery_bushfire_00000022_post_disaster.png", "xBD", 0, 0, 0, 0, 0, 0),
]


def selftest():
    """The plan's five worked examples (destroyed, variant G), the "none found" wording and the input checks."""
    failures = []
    for image, source, truth, r, g, c_exp, lo_exp, hi_exp in EXAMPLES:
        hazard = hazard_of(event_of(image))
        centre, low, high, note = count_range(r, g, source, hazard, "destroyed")
        ok = (centre, low, high) == (c_exp, lo_exp, hi_exp) and low <= truth <= high
        print(f"  {'ok  ' if ok else 'FAIL'} {image:46s} {hazard:5s} -> {sentence(centre, low, high, note, source)}")
        if not ok:
            failures.append(image)
    _, low, high, note = count_range(0, 0, "xBD", "fire")
    if note != "none found" or sentence(0, low, high, note, "xBD") != "No destroyed areas found.":
        failures.append("none found wording")
    _, low, high, note = count_range(100, 100, "other", "quake")   # wide, but both models agree
    if high - low <= 10 or note != "check this area by eye":
        failures.append(f"wide range with agreeing models: {low}-{high}, note {note!r}")
    for bad in ((None, 3, "xBD", "fire"), (2, 3, "drone", "fire"), (2, 3, "xBD", "flood"), (2.5, 3, "xBD", "fire")):
        try:
            count_range(*bad)
            failures.append(f"accepted bad input {bad}")
        except ValueError:
            pass
    q = _load("ranges.json")["classes"]["destroyed"]["q"]
    shown = {k: round(q[k]["q"], 3) for k in ("quake|busy", "fire|busy", "fire|calm")}
    if shown != {"quake|busy": 0.729, "fire|busy": 0.804, "fire|calm": 0.5}:
        failures.append(f"q differs from the plan's section 4: {shown}")
    print(f"  self-test: {'PASSED' if not failures else 'FAILED: ' + '; '.join(failures)}")
    return not failures


if __name__ == "__main__":
    raise SystemExit(0 if selftest() else 1)
