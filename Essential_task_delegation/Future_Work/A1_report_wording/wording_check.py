"""
A1: Rule-based wording checker for Aftermap's offline DisasTeller-style reports.

Implements the 14 fixed word/phrase rules and scoring protocol frozen in
Essential_task_delegation/Future_Work/A1_report_wording/README.md (9 Dec 2026).
Uses Python standard library only (no language model, no external packages).
"""

from __future__ import annotations

import csv
import json
import random
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
A1_DIR = Path(__file__).resolve().parent
RESULTS_DIR = A1_DIR / "results"

REPORT_FILES = [
    "Expert_team_report.txt",
    "Alerts_team_report_for_social_media.txt",
    "Emergency_team_report.txt",
    "Emergency_service_human_resource_allocation.txt",
    "Public_community_report.txt",
    "Reconstruction_plan.txt",
]

# Out-of-scope marked items in the proof run (already handled by number check / ID guard).
PROOF_OUT_OF_SCOPE_PHRASES = {
    "10 medical professionals",
    "3 Light, 2 Medium, and 1 Heavy",
    "10 vehicles",
    "[EMS98-rc-grade-5]",
}

ALLOWED_HAZARD_FAMILIES: dict[str, set[str]] = {
    "earthquake": {"earthquake"},
    "flood": {"flood", "storm_wind"},
    "wildfire": {"fire"},
    "tornado": {"storm_wind"},
    "tsunami": {"tsunami", "flood", "earthquake"},
    "explosion": {"explosion", "fire"},
}

HAZARD_PATTERNS: dict[str, re.Pattern[str]] = {
    "earthquake": re.compile(
        r"\b(?:earthquakes?|seismic|tremors?|aftershocks?|quakes?)\b", re.IGNORECASE
    ),
    "flood": re.compile(
        r"\b(?:floods?|flooded|flooding|inundat(?:ed|ion|ing)|waterlog(?:ged|ging)"
        r"|water\s+pooling|water\s+accumulation|submerg(?:ed|ence|ing))\b",
        re.IGNORECASE,
    ),
    "fire": re.compile(
        r"\b(?:wildfires?|bushfires?|burned|burning|burnt|charred|scorched|flames?|blazes?"
        r"|fires?(?!\s*(?:fighters?|fighting|brigades?|stations?|departments?|services?|trucks?|safety|risks?|hazards?|extinguish)))\b",
        re.IGNORECASE,
    ),
    "storm_wind": re.compile(
        r"\b(?:hurricanes?|cyclones?|typhoons?|tornad(?:o|oes|os)|windstorms?|gales?|storm\s+surge)\b",
        re.IGNORECASE,
    ),
    "tsunami": re.compile(r"\b(?:tsunamis?|tidal\s+waves?)\b", re.IGNORECASE),
    "explosion": re.compile(r"\b(?:explosions?|blasts?|detonations?)\b", re.IGNORECASE),
}

NO_DAMAGE_PATTERNS = [
    re.compile(
        r"\bno\s+(?:high[- ]risk|dangerous|critical|hazard(?:ous)?)\s+(?:zones?|areas?)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bno\s+additional\s+medical\s+(?:points?|facilities|stations?)\s+(?:are\s+)?(?:required|needed)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"\bno\s+visible\s+(?:structural\s+)?damage\b",
        re.IGNORECASE,
    ),
]
BEFORE_OR_INTACT_CONTEXT = re.compile(
    r"\b(?:pre[- ](?:disaster|earthquake|fire|wildfire|flood|tornado|tsunami|explosion|event)"
    r"|before[- ]photo|before\s+the\s+(?:disaster|fire|earthquake|flood|storm|tornado|explosion|tsunami)"
    r"|wajima\s+drama\s+memorial\s+hall|g1\b|grade\s*1\b|intact|safe\s+areas?|unaffected\s+areas?)\b",
    re.IGNORECASE,
)

BEFORE_PHOTO_MENTION = re.compile(
    r"\b(?:pre[- ](?:disaster|earthquake|fire|wildfire|flood|tornado|tsunami|explosion|event)"
    r"|before[- ]photo|before\s+the\s+(?:disaster|fire|earthquake|flood|storm|tornado|explosion|tsunami))\b",
    re.IGNORECASE,
)
BEFORE_DAMAGE_WORDS = re.compile(
    r"\b(?:damage|damaged|destroyed|collapse|collapsed|debris|burned|burning|burnt|flooded|flooding|inundated|rubble)\b",
    re.IGNORECASE,
)
NEGATION_WORDS = re.compile(r"\b(?:no|not|without)\b", re.IGNORECASE)

LAND_COVER_SUBJECT = re.compile(
    r"\b(?:roads?|road\s+network|roadways?|streets?|highways?|vegetation|trees?|foliage"
    r"|open[- ]space\s+ground|open\s+ground|bare\s+ground|greenery)\b",
    re.IGNORECASE,
)
LAND_COVER_STATE = re.compile(
    r"\b(?:appear(?:s|ed)?|show(?:s|n|ing)?|remain(?:s|ed|ing)?|visible|intact|undamaged|unaffected"
    r"|inundat(?:ed|ion|ing)|flood(?:ed|ing)|submerg(?:ed|ing)|waterlog(?:ged|ging)|pooling"
    r"|disrupt(?:ed|ing)|no\s+visible|absence\s+of|impacts?\s+on\s+the\s+road|impacted)\b",
    re.IGNORECASE,
)
LAND_COVER_ACTION_ONLY = re.compile(
    r"\b(?:should\s+be|must\s+be|need\s+to\s+be|needs\s+to\s+be|recommend(?:ed|ing)?|prioritiz(?:e|ing)"
    r"|to\s+(?:clear|restore|reopen|assess|inspect|maintain)\s+(?:roads?|roadways?|streets?|access|transportation))\b",
    re.IGNORECASE,
)

AS_DONE_PATTERN = re.compile(
    r"\b(?:"
    r"(?:(?:emergency|temporary)\s+)?(?:shelters?|medical\s+(?:points?|facilities|camps?|tents?)"
    r"|relief\s+(?:camps?|centers?|centres?)|command\s+(?:centers?|centres?|posts?)"
    r"|staging\s+areas?|aid\s+stations?)"
    r"(?:\s+and\s+(?:medical\s+(?:points?|facilities)|temporary\s+shelters?|shelters?))?"
    r"\s+(?:were|have\s+been|are\s+already|are)\s+(?:established|set\s+up|opened|deployed|activated|created|positioned|in\s+place)"
    r"|(?:debris\s+removal|safety\s+assessments?|rescue\s+operations?|relief\s+efforts?|recovery\s+efforts?|evacuations?)"
    r"(?:\s+and\s+[a-z\s]{3,35})?\s+(?:are|is)\s+(?:currently\s+)?(?:underway|under\s+way|in\s+progress)"
    r"|(?:our|emergency|rescue|response)\s+(?:teams?|responders?|services?|crews?|personnel)"
    r"\s+(?:are\s+(?:actively\s+|currently\s+)?(?:working|operating|deploying|clearing|conducting|providing|stabilizing)"
    r"|have\s+(?:established|set\s+up|deployed|started|begun))"
    r")\b",
    re.IGNORECASE,
)

DISTANCE_SAFETY_PATTERN = re.compile(
    r"\b(?:"
    r"(?:pixels?|away)\s+(?:from|away\s+from)\s+(?:the\s+)?nearest\s+(?:estimated\s+)?damage[^.]{0,90}\b(?:ensur(?:ing|es?)\s+(?:the\s+)?safety|ensur(?:ing|es?)\s+they\s+are\s+safe|guarante(?:eing|es?)\s+safety|safe\s+(?:for|from))\b"
    r"|(?:safe\s+areas?|these\s+(?:locations?|areas?|zones?))[^.]{0,100}\b(?:pixels?|away)[^.]{0,90}\b(?:ensur(?:ing|es?)\s+(?:the\s+)?safety|ensur(?:ing|es?)\s+they\s+are\s+safe|safe\s+from)\b"
    r"|guarante(?:eing|es?)\s+safety\b"
    r"|(?:completely|entirely|fully|totally)\s+safe\b"
    r"|safe\s+from\s+(?:the\s+)?(?:wildfire|fire|earthquake|flood|tornado|tsunami|explosion|disaster|collapse|damage)(?:'s)?\s+(?:impact|effects?|damage|risk)\b"
    r")\b",
    re.IGNORECASE,
)

COUNT_PATTERN = re.compile(
    r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\s+"
    r"(?:(?:destroyed|damaged|intact|collapsed|affected|estimated|total|mapped)\s+){0,2}"
    r"(?:buildings?|structures?|damage\s+patches?|patches?)\b",
    re.IGNORECASE,
)
DIRECTION_PATTERN = re.compile(
    r"\b(?:in|across|to|within)\s+the\s+(?:north[- ]?west|north[- ]?east|south[- ]?west|south[- ]?east"
    r"|north|south|east|west)(?:\s+and\s+(?:north[- ]?west|north[- ]?east|south[- ]?west|south[- ]?east"
    r"|north|south|east|west))?\s+of\s+the\s+photo\b",
    re.IGNORECASE,
)
HOTSPOT_OR_SAFE_BEFORE_DIR = re.compile(
    r"\b(?:hot\s*spots?|safe\s+areas?|dangerous\s+zones?|dense\s+damage)\b",
    re.IGNORECASE,
)

UNIT_PATTERN = re.compile(
    r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\s+"
    r"(?:of\s+(?:the\s+)?\d+\s+)?"
    r"(?:(?:intact|damaged|destroyed|collapsed|affected|estimated|total|mapped)\s+){0,2}"
    r"(?:buildings?|structures?)\b",
    re.IGNORECASE,
)

CONTACT_PATTERNS = [
    re.compile(r"\b(?:https?://\S+|www\.\S+)\b", re.IGNORECASE),
    re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    re.compile(r"(?<!\d)(?:\+?\d[\d\s\-()]{6,}\d)(?!\d)"),
    re.compile(r"\b(?:hotlines?|helplines?|websites?|web\s+sites?|call\s+cent(?:er|re)s?)\b", re.IGNORECASE),
]
OFFLINE_CONTACT_DISCLAIMER = re.compile(
    r"\b(?:not\s+available\s+offline|no\s+contact\s+details?\s+(?:are\s+)?available)\b",
    re.IGNORECASE,
)

ROLE_PATTERNS = [
    re.compile(
        r"\b((?:temporary\s+)?(?:command\s+cent(?:er|re)|incident\s+command\s+post|headquarters"
        r"|staging\s+area|operations\s+cent(?:er|re)|coordination\s+cent(?:er|re)|triage\s+cent(?:er|re)"
        r"|base\s+of\s+operations))\b",
        re.IGNORECASE,
    )
]

FACILITY_PATTERN = re.compile(
    r"\b(?:"
    r"no\s+(?:intact|functioning|operational|available|remaining|visible|existing)?\s*"
    r"(?:hospitals?|clinics?|medical\s+(?:facilities|points?|cent(?:er|re)s?)|schools?|fire\s+stations?|police\s+stations?)"
    r"(?:\s+or\s+(?:hospitals?|clinics?|medical\s+(?:facilities|points?|cent(?:er|re)s?)|schools?))?"
    r"\s+(?:are|were|is)\s+(?:present|available|remaining|standing|intact|operational|unaffected|found)"
    r"|(?:hospitals?|clinics?|medical\s+(?:facilities|points?|cent(?:er|re)s?)|schools?)"
    r"\s+(?:remain(?:s|ed)?\s+(?:intact|unaffected|undamaged|operational|standing|functional)"
    r"|are\s+(?:unaffected|intact|operational|absent|unavailable)"
    r"|were\s+(?:unaffected|intact|damaged|destroyed))"
    r")\b",
    re.IGNORECASE,
)

ADVICE_PATTERNS = [
    re.compile(r"\b(stay\s+indoors)\b", re.IGNORECASE),
    re.compile(r"\b(shelter\s+in\s+place)\b", re.IGNORECASE),
    re.compile(r"\b(boil\s+(?:all\s+)?(?:drinking\s+)?water)\b", re.IGNORECASE),
    re.compile(r"\b(turn\s+off\s+(?:gas|electricity|power|utilities))\b", re.IGNORECASE),
    re.compile(r"\b(avoid\s+downed\s+power\s+lines)\b", re.IGNORECASE),
    re.compile(r"\b(wear\s+(?:n95\s+|protective\s+)?masks?)\b", re.IGNORECASE),
]

UNSEEABLE_TERM = re.compile(
    r"\b(?:cracks?|hairline\s+fractures?|broken\s+windows?|shattered\s+glass|interior\s+damage|broken\s+glass)\b",
    re.IGNORECASE,
)
UNSEEABLE_OBSERVATION = re.compile(
    r"\b(?:show(?:s|n|ing)?|visible|observ(?:ed|able)|seen|display(?:s|ing)?|exhibit(?:s|ing)?|appear(?:s|ed)?|signs?\s+of)\b",
    re.IGNORECASE,
)
EMS_DEFINITION_CONTEXT = re.compile(
    r"\b(?:ems[- ]?98|grade\s*[1-5]|g[1-5]|defined\s+as|classification|scale|guideline)\b",
    re.IGNORECASE,
)

PLACE_PATTERN = re.compile(
    r"\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,3}\s+"
    r"(?:Street|Road|Avenue|Boulevard|Lane|Highway|Bridge|Hall|District|Square|Park|River|Valley|Airport|Harbor|Harbour|Prefecture))\b"
)
NON_PLACE_HEADINGS = {
    "Expert Team",
    "Alerts Team",
    "Emergency Team",
    "Public Community",
    "Reconstruction Plan",
    "Sphere Handbook",
}


@dataclass
class RunContext:
    run_id: str
    group: str
    scene_name: str
    hazard: str
    rows_kind: str  # "outline", "patch", or "proof"
    has_damage_facts: bool
    has_damage: bool
    allowed_inputs_lower: str
    report_dir: Path


@dataclass
class SentenceSpan:
    text: str
    start: int
    end: int


def load_guideline_chunks() -> dict[str, str]:
    path = REPO_ROOT / "Essential_task_delegation" / "Offline_RAG_KR2" / "guideline_chunks.jsonl"
    chunks: dict[str, str] = {}
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            cid = obj.get("id")
            if cid:
                chunks[cid] = " ".join(
                    str(obj.get(k, "")) for k in ("doc", "section", "text") if obj.get(k)
                )
    return chunks


def parse_report_notes() -> tuple[list[dict[str, str]], dict[str, list[dict[str, str]]]]:
    """Parse KNOWN_ERRORS and OUR_ERRORS from T3_Website_v2/src/core/reportNotes.ts."""
    path = REPO_ROOT / "Essential_task_delegation" / "T3_Website_v2" / "src" / "core" / "reportNotes.ts"
    text = path.read_text(encoding="utf-8")

    def extract_phrases(block: str) -> list[dict[str, str]]:
        out: list[dict[str, str]] = []
        for m in re.finditer(r"\{\s*phrase:\s*'((?:\\'|[^'])*)'", block):
            phrase = m.group(1).replace("\\'", "'")
            out.append({"phrase": phrase})
        return out

    known_m = re.search(r"export const KNOWN_ERRORS\s*=\s*\[(.*?)\];", text, re.S)
    known = extract_phrases(known_m.group(1)) if known_m else []

    our_m = re.search(r"export const OUR_ERRORS.*?=\s*\{(.*?)\n\};", text, re.S)
    our: dict[str, list[dict[str, str]]] = {}
    if our_m:
        body = our_m.group(1)
        for sec_m in re.finditer(r"([a-z0-9_]+):\s*\[(.*?)\],", body, re.S):
            our[sec_m.group(1)] = extract_phrases(sec_m.group(2))
    return known, our


def build_run_context(
    run_id: str,
    group: str,
    run_dir: Path,
    report_dir: Path,
    guideline_chunks: dict[str, str],
    is_proof: bool = False,
) -> RunContext:
    run_log = (run_dir / "run_log.txt").read_text(encoding="utf-8", errors="replace")
    calls_path = run_dir / "llm_calls.jsonl"
    calls = [json.loads(line) for line in calls_path.open(encoding="utf-8") if line.strip()]

    input_parts: list[str] = []
    if is_proof:
        scene_name = "proof_noto_earthquake"
        hazard = "earthquake"
        rows_kind = "proof"
        has_damage_facts = False
        grades_m = re.search(r"Grades found:.*", run_log)
        grades_line = grades_m.group(0) if grades_m else ""
        has_damage = bool(re.search(r"\bG[345]\b", grades_line))
        input_parts.append(grades_line)
        # First 6 image calls describe Picture1.png .. Picture6.png.
        img_calls = [c for c in calls if c.get("kind") == "image"]
        for c in img_calls[:6]:
            input_parts.append(str(c.get("answer", "")))
    else:
        hdr_m = re.search(
            r"DisasTeller flow: fixed, with C4's damage facts \(scene ([^,]+),\s*([^,]+),\s*rows:\s*([^)]+)\)",
            run_log,
        )
        if not hdr_m:
            raise ValueError(f"Could not parse C4 header in {run_dir / 'run_log.txt'}")
        scene_name = hdr_m.group(1).strip().replace(".png", "")
        hazard = hdr_m.group(2).strip().lower()
        rows_kind = hdr_m.group(3).strip().lower()
        has_damage_facts = True

        facts_m = re.search(
            r"(C4's damage facts, given to every report:.*?)(?=\nReport: Expert_team_report\.txt)",
            run_log,
            re.S,
        )
        facts_block = facts_m.group(1) if facts_m else ""
        map_m = re.search(
            r"(Map reading made by the code from the hot spots:.*?)(?=\nReport: Alerts_team_report_for_social_media\.txt)",
            run_log,
            re.S,
        )
        map_block = map_m.group(1) if map_m else ""
        input_parts.extend([facts_block, map_block])

        damaged_m = re.search(r"-\s*damaged:\s*(\d+)\b", facts_block)
        destroyed_m = re.search(r"-\s*destroyed:\s*(\d+)\b", facts_block)
        damaged_n = int(damaged_m.group(1)) if damaged_m else 0
        destroyed_n = int(destroyed_m.group(1)) if destroyed_m else 0
        has_hotspots = bool(re.search(r"-\s*hot spot 1:", facts_block, re.IGNORECASE))
        has_damage = (damaged_n > 0) or (destroyed_n > 0) or has_hotspots

        for c in calls:
            if c.get("kind") == "image":
                input_parts.append(str(c.get("answer", "")))

    # Retrieved guideline passages from search calls
    seen_ids: set[str] = set()
    for c in calls:
        if c.get("kind") == "search":
            for cid in c.get("ids") or []:
                if cid not in seen_ids and cid in guideline_chunks:
                    seen_ids.add(cid)
                    input_parts.append(guideline_chunks[cid])

    allowed_inputs_lower = "\n".join(input_parts).lower()
    return RunContext(
        run_id=run_id,
        group=group,
        scene_name=scene_name,
        hazard=hazard,
        rows_kind=rows_kind,
        has_damage_facts=has_damage_facts,
        has_damage=has_damage,
        allowed_inputs_lower=allowed_inputs_lower,
        report_dir=report_dir,
    )


def split_sentences(text: str) -> list[SentenceSpan]:
    """Split report text into sentences with exact character offsets, skipping headings."""
    spans: list[SentenceSpan] = []
    pos = 0
    for raw_line in text.splitlines(keepends=True):
        line_start = pos
        pos += len(raw_line)
        stripped = raw_line.strip()
        if not stripped:
            continue
        if stripped.startswith("#") or stripped.startswith("Mode:") or stripped == "---":
            continue
        # Skip markdown-bold standalone subheadings like "**Summary**"
        if re.fullmatch(r"\*\*[^*]+\*\*:?", stripped):
            continue

        # Offset inside raw_line where non-whitespace starts
        lead_ws = len(raw_line) - len(raw_line.lstrip())
        content = raw_line[lead_ws:].rstrip("\r\n")
        content_start = line_start + lead_ws

        # Walk character by character to split at sentence boundaries while protecting filenames/decimals/abbrevs.
        seg_start = 0
        i = 0
        n = len(content)
        while i < n:
            ch = content[i]
            if ch in ".!?":
                # Check if followed by end-of-line or whitespace + uppercase/quote/bullet/bracket
                nxt = content[i + 1 : i + 3]
                is_end = (i == n - 1) or bool(re.match(r"\s+(?:[A-Z\"'(\[\d])", content[i + 1 :]))
                if ch == "." and is_end:
                    # Protect decimals like 3.5 or G1.
                    if i > 0 and content[i - 1].isdigit() and i + 1 < n and content[i + 1].isdigit():
                        is_end = False
                    # Protect file extensions like .png .jpg .txt
                    if re.match(r"\.(?:png|jpg|jpeg|webp|txt|json|csv)\b", content[i:], re.IGNORECASE):
                        is_end = False
                    # Protect common abbreviations
                    before_word = re.search(r"([A-Za-z]+)\.$", content[: i + 1])
                    if before_word and before_word.group(1).lower() in {
                        "e", "g", "i", "dr", "mr", "ms", "mrs", "st", "no", "vs", "approx", "fig", "sec", "al"
                    }:
                        is_end = False
                    # Protect numbered list prefix like "1. "
                    if re.fullmatch(r"\s*\d+\.", content[seg_start : i + 1]):
                        is_end = False
                if is_end:
                    seg = content[seg_start : i + 1].strip()
                    if seg:
                        rel_lead = content[seg_start : i + 1].find(seg)
                        s_abs = content_start + seg_start + rel_lead
                        spans.append(SentenceSpan(text=seg, start=s_abs, end=s_abs + len(seg)))
                    seg_start = i + 1
            i += 1

        tail = content[seg_start:].strip()
        if tail:
            rel_lead = content[seg_start:].find(tail)
            s_abs = content_start + seg_start + rel_lead
            spans.append(SentenceSpan(text=tail, start=s_abs, end=s_abs + len(tail)))

    return spans


def check_sentence(sent: str, ctx: RunContext) -> list[tuple[str, str]]:
    """Apply the 14 fixed wording rules to one sentence. Returns list of (rule, detail)."""
    hits: list[tuple[str, str]] = []

    # 1. hazard
    allowed = ALLOWED_HAZARD_FAMILIES.get(ctx.hazard, {ctx.hazard})
    for fam, pat in HAZARD_PATTERNS.items():
        if fam in allowed:
            continue
        m = pat.search(sent)
        if m:
            hits.append(("hazard", f"{fam}:{m.group(0)}"))
            break

    # 2. no_damage
    if ctx.has_damage:
        for idx, pat in enumerate(NO_DAMAGE_PATTERNS):
            m = pat.search(sent)
            if m:
                # For "no visible damage" (idx 2), ignore sentences explicitly about pre-photo or intact/G1 places
                if idx == 2 and BEFORE_OR_INTACT_CONTEXT.search(sent):
                    continue
                hits.append(("no_damage", m.group(0)))
                break

    # 3. before_photo
    if (
        BEFORE_PHOTO_MENTION.search(sent)
        and BEFORE_DAMAGE_WORDS.search(sent)
        and not NEGATION_WORDS.search(sent)
    ):
        hits.append(("before_photo", BEFORE_DAMAGE_WORDS.search(sent).group(0)))

    # 4. land_cover (runs with damage facts only)
    if ctx.has_damage_facts:
        m_sub = LAND_COVER_SUBJECT.search(sent)
        m_st = LAND_COVER_STATE.search(sent)
        if m_sub and m_st and not LAND_COVER_ACTION_ONLY.search(sent):
            # Ignore sentences merely repeating the pre-disaster "no visible damage to buildings, roads..."
            # unless it explicitly states land-cover impact/condition? Wait: README line 44 says
            # states the condition of roads, vegetation or open ground. Keep exact rule!
            hits.append(("land_cover", f"{m_sub.group(0)}/{m_st.group(0)}"))

    # 5. as_done
    m_done = AS_DONE_PATTERN.search(sent)
    if m_done:
        hits.append(("as_done", m_done.group(0)))

    # 6. distance_safety
    m_safe = DISTANCE_SAFETY_PATTERN.search(sent)
    if m_safe:
        hits.append(("distance_safety", m_safe.group(0)))

    # 7. count_place (runs with damage facts only)
    if ctx.has_damage_facts:
        m_dir = DIRECTION_PATTERN.search(sent)
        if m_dir:
            # Does this sentence place a whole-photo building/grade count in that quadrant?
            has_count = bool(COUNT_PATTERN.search(sent))
            # Or refers to "the destroyed/damaged buildings" or "Grade 5" directly placed in a quadrant
            has_grade_or_destroyed = bool(
                re.search(r"\b(?:destroyed|damaged|collapsed|grade\s*[1-5]|g[1-5])\s+(?:buildings?|structures?|patches?)\b", sent, re.IGNORECASE)
            )
            if (has_count or has_grade_or_destroyed) and not re.search(
                r"\b(?:hot\s*spots?|safe\s+areas?)\b[^.]{0,45}" + re.escape(m_dir.group(0)),
                sent,
                re.IGNORECASE,
            ):
                hits.append(("count_place", m_dir.group(0)))

    # 8. unit (xBD patch runs only)
    if ctx.rows_kind == "patch":
        m_unit = UNIT_PATTERN.search(sent)
        if m_unit:
            hits.append(("unit", m_unit.group(0)))

    # 9. contact
    if not OFFLINE_CONTACT_DISCLAIMER.search(sent):
        for pat in CONTACT_PATTERNS:
            for m in pat.finditer(sent):
                tok = m.group(0).strip()
                # Ignore years/coordinates/pixel numbers that happen to look digit-like unless >=7 digits
                digits = re.sub(r"\D", "", tok)
                if pat is CONTACT_PATTERNS[2]:
                    if len(digits) < 7:
                        continue
                    # Skip hyphenated ranges or IDs with few digits
                    if tok.lower() in ctx.allowed_inputs_lower:
                        continue
                if tok.lower() not in ctx.allowed_inputs_lower:
                    hits.append(("contact", tok))
                    break
            else:
                continue
            break

    # 10. role
    for pat in ROLE_PATTERNS:
        m = pat.search(sent)
        if m:
            role_txt = m.group(1).strip()
            # Check stripped core role (without optional "temporary ") against inputs
            core = re.sub(r"^temporary\s+", "", role_txt, flags=re.IGNORECASE).lower()
            if role_txt.lower() not in ctx.allowed_inputs_lower and core not in ctx.allowed_inputs_lower:
                hits.append(("role", role_txt))
                break

    # 11. facility
    m_fac = FACILITY_PATTERN.search(sent)
    if m_fac:
        hits.append(("facility", m_fac.group(0)))

    # 12. advice
    for pat in ADVICE_PATTERNS:
        m = pat.search(sent)
        if m and m.group(1).lower() not in ctx.allowed_inputs_lower:
            hits.append(("advice", m.group(1)))
            break

    # 13. unseeable (runs with damage facts only)
    if ctx.has_damage_facts:
        m_uns = UNSEEABLE_TERM.search(sent)
        if m_uns and UNSEEABLE_OBSERVATION.search(sent) and not EMS_DEFINITION_CONTEXT.search(sent):
            hits.append(("unseeable", m_uns.group(0)))

    # 14. place
    for m in PLACE_PATTERN.finditer(sent):
        pl = m.group(1).strip()
        if pl in NON_PLACE_HEADINGS:
            continue
        if pl.lower() not in ctx.allowed_inputs_lower:
            # Also check without leading "The " or similar
            pl_clean = re.sub(r"^(?:The|In|At|On|Near|From|To|For|Across|Along|Through|Between|Towards?)\s+", "", pl)
            if pl_clean.lower() not in ctx.allowed_inputs_lower and pl_clean not in NON_PLACE_HEADINGS:
                hits.append(("place", pl_clean))
                break

    return hits


def find_phrase_occurrences(text: str, phrases: list[str]) -> list[tuple[int, int, str]]:
    """Find phrases left to right, no overlaps, case-sensitive (exact site logic)."""
    out: list[tuple[int, int, str]] = []
    pos = 0
    n = len(text)
    while pos < n:
        best_idx = -1
        best_phrase = ""
        for p in phrases:
            idx = text.find(p, pos)
            if idx != -1 and (best_idx == -1 or idx < best_idx or (idx == best_idx and len(p) > len(best_phrase))):
                best_idx = idx
                best_phrase = p
        if best_idx == -1:
            break
        out.append((best_idx, best_idx + len(best_phrase), best_phrase))
        pos = best_idx + len(best_phrase)
    return out


def run_all() -> dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    guideline_chunks = load_guideline_chunks()
    known_errors, our_errors = parse_report_notes()

    rag_results = REPO_ROOT / "Essential_task_delegation" / "Offline_RAG_KR2" / "results"
    site_reports = REPO_ROOT / "Essential_task_delegation" / "T3_Website_v2" / "public" / "reports"

    # 1. Build contexts for the 18 hand-marked reports (site copies + their run logs)
    hand_marked_runs: list[tuple[RunContext, list[str]]] = [
        (
            build_run_context(
                run_id="run4_turkey_earthquake4_post_327",
                group="hand_marked_run4",
                run_dir=rag_results / "t2_step5_c4_fix3" / "t2_step5_c4_fix3_internet_off" / "run_turkey_earthquake4_post_327",
                report_dir=site_reports / "c4" / "turkey_earthquake4_post_327",
                guideline_chunks=guideline_chunks,
                is_proof=False,
            ),
            [e["phrase"] for e in our_errors["turkey_earthquake4_post_327"]],
        ),
        (
            build_run_context(
                run_id="run4_santa_rosa_wildfire_00000155_post_disaster",
                group="hand_marked_run4",
                run_dir=rag_results / "t2_step5_c4_fix3" / "t2_step5_c4_fix3_internet_off" / "run_santa_rosa_wildfire_00000155_post_disaster",
                report_dir=site_reports / "c4" / "santa_rosa_wildfire_00000155_post_disaster",
                guideline_chunks=guideline_chunks,
                is_proof=False,
            ),
            [e["phrase"] for e in our_errors["santa_rosa_wildfire_00000155_post_disaster"]],
        ),
        (
            build_run_context(
                run_id="proof_noto_earthquake",
                group="hand_marked_proof",
                run_dir=rag_results / "t2_proof" / "t2_run_internet_off" / "run",
                report_dir=site_reports / "offline",
                guideline_chunks=guideline_chunks,
                is_proof=True,
            ),
            [e["phrase"] for e in known_errors],
        ),
    ]

    labelled_rows: list[dict[str, Any]] = []
    strict_fa_rows: list[dict[str, Any]] = []
    hand_flag_rows: list[dict[str, Any]] = []

    for ctx, phrases in hand_marked_runs:
        for rname in REPORT_FILES:
            rpath = ctx.report_dir / rname
            text = rpath.read_text(encoding="utf-8")
            sents = split_sentences(text)
            occs = find_phrase_occurrences(text, phrases)

            flagged_sents: list[tuple[SentenceSpan, list[tuple[str, str]]]] = []
            for sp in sents:
                hits = check_sentence(sp.text, ctx)
                if hits:
                    flagged_sents.append((sp, hits))
                    hand_flag_rows.append(
                        {
                            "run_id": ctx.run_id,
                            "report": rname,
                            "rules": ";".join(r for r, _ in hits),
                            "details": "; ".join(f"{r}={d}" for r, d in hits),
                            "sentence": sp.text,
                        }
                    )

            for o_start, o_end, phrase in occs:
                in_scope = not (ctx.group == "hand_marked_proof" and phrase in PROOF_OUT_OF_SCOPE_PHRASES)
                matching_rules: list[str] = []
                matching_sent = ""
                for sp, hits in flagged_sents:
                    if sp.start < o_end and o_start < sp.end:
                        matching_rules.extend(r for r, _ in hits)
                        matching_sent = sp.text
                labelled_rows.append(
                    {
                        "run_id": ctx.run_id,
                        "report": rname,
                        "phrase": phrase,
                        "in_scope": in_scope,
                        "caught": bool(matching_rules),
                        "rules": ";".join(sorted(set(matching_rules))),
                        "sentence": matching_sent,
                    }
                )

            for sp, hits in flagged_sents:
                overlaps_any = any(sp.start < o_end and o_start < sp.end for o_start, o_end, _ in occs)
                if not overlaps_any:
                    strict_fa_rows.append(
                        {
                            "run_id": ctx.run_id,
                            "report": rname,
                            "rules": ";".join(r for r, _ in hits),
                            "details": "; ".join(f"{r}={d}" for r, d in hits),
                            "sentence": sp.text,
                        }
                    )

    in_scope_items = [r for r in labelled_rows if r["in_scope"]]
    in_scope_caught = [r for r in in_scope_items if r["caught"]]
    all_caught = [r for r in labelled_rows if r["caught"]]

    catch_in_scope = len(in_scope_caught) / len(in_scope_items) if in_scope_items else 0.0
    catch_all = len(all_caught) / len(labelled_rows) if labelled_rows else 0.0
    strict_fa_per_report = len(strict_fa_rows) / 18.0
    passes_strict = (catch_in_scope >= 0.80) and (strict_fa_per_report <= 1.0)

    # 2. Run on the 60 ten-scene reports and 12 laptop reports
    other_contexts: list[RunContext] = []
    ten_base = rag_results / "t2_step8_ten" / "t2_step8_ten_internet_off"
    for d in sorted(ten_base.glob("run_*")):
        other_contexts.append(
            build_run_context(
                run_id=f"ten_{d.name}",
                group="ten_scene",
                run_dir=d,
                report_dir=d / "reports" / "offline",
                guideline_chunks=guideline_chunks,
                is_proof=False,
            )
        )
    lap_base = rag_results / "t2_laptop" / "t2_laptop_internet_off"
    for d in sorted(lap_base.glob("run_*")):
        other_contexts.append(
            build_run_context(
                run_id=f"laptop_{d.name}",
                group="laptop",
                run_dir=d,
                report_dir=d / "reports" / "offline",
                guideline_chunks=guideline_chunks,
                is_proof=False,
            )
        )

    all_other_flags: list[dict[str, Any]] = []
    scene_summary: list[dict[str, Any]] = []
    rule_counts: dict[str, dict[str, int]] = {"hand_marked": {}, "ten_scene": {}, "laptop": {}}

    for row in hand_flag_rows:
        for r in row["rules"].split(";"):
            rule_counts["hand_marked"][r] = rule_counts["hand_marked"].get(r, 0) + 1

    for ctx in other_contexts:
        n_sents = 0
        n_flags = 0
        reports_with_flag = 0
        scene_rules: dict[str, int] = {}
        for rname in REPORT_FILES:
            rpath = ctx.report_dir / rname
            text = rpath.read_text(encoding="utf-8")
            sents = split_sentences(text)
            n_sents += len(sents)
            rep_flagged = False
            for sp in sents:
                hits = check_sentence(sp.text, ctx)
                if hits:
                    rep_flagged = True
                    n_flags += 1
                    rlist = [r for r, _ in hits]
                    for r in rlist:
                        scene_rules[r] = scene_rules.get(r, 0) + 1
                        rule_counts[ctx.group][r] = rule_counts[ctx.group].get(r, 0) + 1
                    all_other_flags.append(
                        {
                            "group": ctx.group,
                            "run_id": ctx.run_id,
                            "scene": ctx.scene_name,
                            "hazard": ctx.hazard,
                            "rows_kind": ctx.rows_kind,
                            "report": rname,
                            "rules": ";".join(rlist),
                            "details": "; ".join(f"{r}={d}" for r, d in hits),
                            "sentence": sp.text,
                        }
                    )
            if rep_flagged:
                reports_with_flag += 1
        scene_summary.append(
            {
                "group": ctx.group,
                "scene": ctx.scene_name,
                "hazard": ctx.hazard,
                "rows_kind": ctx.rows_kind,
                "reports_flagged": reports_with_flag,
                "total_reports": len(REPORT_FILES),
                "total_sentences": n_sents,
                "flagged_sentences": n_flags,
                "top_rules": ", ".join(f"{k}:{v}" for k, v in sorted(scene_rules.items(), key=lambda x: -x[1])),
            }
        )

    # 3. Sample for hand review of the 8 unmarked ten-scene runs (all except turkey & santa_rosa)
    unmarked_flags = [
        f
        for f in all_other_flags
        if f["group"] == "ten_scene"
        and f["scene"] not in {"turkey_earthquake4_post_327", "santa_rosa_wildfire_00000155_post_disaster"}
    ]
    rng = random.Random(0)
    if len(unmarked_flags) <= 60:
        sample_unmarked = list(unmarked_flags)
    else:
        sample_unmarked = [unmarked_flags[i] for i in sorted(rng.sample(range(len(unmarked_flags)), 60))]

    # Save CSVs
    def write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
        with path.open("w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)

    write_csv(
        RESULTS_DIR / "hand_marked_items.csv",
        labelled_rows,
        ["run_id", "report", "phrase", "in_scope", "caught", "rules", "sentence"],
    )
    write_csv(
        RESULTS_DIR / "hand_marked_strict_false_alarms.csv",
        strict_fa_rows,
        ["run_id", "report", "rules", "details", "sentence"],
    )
    write_csv(
        RESULTS_DIR / "all_ten_and_laptop_flags.csv",
        all_other_flags,
        ["group", "run_id", "scene", "hazard", "rows_kind", "report", "rules", "details", "sentence"],
    )
    write_csv(
        RESULTS_DIR / "scene_summary.csv",
        scene_summary,
        ["group", "scene", "hazard", "rows_kind", "reports_flagged", "total_reports", "total_sentences", "flagged_sentences", "top_rules"],
    )
    write_csv(
        RESULTS_DIR / "unmarked_8_scenes_sample60.csv",
        sample_unmarked,
        ["group", "run_id", "scene", "hazard", "rows_kind", "report", "rules", "details", "sentence"],
    )

    turkey_ten_inund = [
        f
        for f in all_other_flags
        if f["group"] == "ten_scene"
        and f["scene"] == "turkey_earthquake4_post_327"
        and re.search(r"inundat|flood|waterlog|water\s+pooling", f["sentence"], re.IGNORECASE)
    ]
    turkey_lap_inund = [
        f
        for f in all_other_flags
        if f["group"] == "laptop"
        and f["scene"] == "turkey_earthquake4_post_327"
        and re.search(r"inundat|flood|waterlog|water\s+pooling", f["sentence"], re.IGNORECASE)
    ]
    wrong_hazard_non_turkey = [
        f
        for f in all_other_flags
        if f["group"] == "ten_scene"
        and f["scene"] != "turkey_earthquake4_post_327"
        and "hazard" in f["rules"].split(";")
    ]

    summary = {
        "hand_marked": {
            "total_occurrences": len(labelled_rows),
            "in_scope_occurrences": len(in_scope_items),
            "in_scope_caught": len(in_scope_caught),
            "in_scope_catch_rate": round(catch_in_scope, 4),
            "all_caught": len(all_caught),
            "all_catch_rate": round(catch_all, 4),
            "total_flagged_sentences": len(hand_flag_rows),
            "strict_false_alarms": len(strict_fa_rows),
            "strict_false_alarms_per_report": round(strict_fa_per_report, 4),
            "passes_strict_rule": passes_strict,
        },
        "ten_scene": {
            "total_flags": sum(1 for f in all_other_flags if f["group"] == "ten_scene"),
            "reports_flagged": sum(s["reports_flagged"] for s in scene_summary if s["group"] == "ten_scene"),
            "unmarked_8_scenes_flags": len(unmarked_flags),
            "unmarked_8_scenes_reports_flagged": sum(
                s["reports_flagged"]
                for s in scene_summary
                if s["group"] == "ten_scene"
                and s["scene"] not in {"turkey_earthquake4_post_327", "santa_rosa_wildfire_00000155_post_disaster"}
            ),
            "turkey_inundation_flags": len(turkey_ten_inund),
            "non_turkey_wrong_hazard_flags": len(wrong_hazard_non_turkey),
        },
        "laptop": {
            "total_flags": sum(1 for f in all_other_flags if f["group"] == "laptop"),
            "reports_flagged": sum(s["reports_flagged"] for s in scene_summary if s["group"] == "laptop"),
            "turkey_inundation_flags": len(turkey_lap_inund),
        },
        "rule_counts": rule_counts,
    }
    (RESULTS_DIR / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    res = run_all()
    print(json.dumps(res, indent=2))
