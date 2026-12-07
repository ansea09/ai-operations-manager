"""Declarative onboarding scenarios and Zero-Text MCP Prompt projection.

This module has no web or Markdown-rendering dependencies so stdio MCP servers
can import it directly. Scenarios are loaded from the versioned serving
contract and filtered in memory against the active snapshot's admitted units
and section addresses without modifying the Snapshot Envelope v1 schema.
"""
from __future__ import annotations

from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
import re

from .common import AOMError

SCENARIOS_PATH = Path(__file__).resolve().parents[1] / "corpus/en/contracts/onboarding-scenarios.json"
FORMAT_VERSION = "aom-onboarding-scenarios-v1"
PROMPT_PREFIX = "aom-"
VALID_PROMPT_MODES = frozenset({"my_case", "demo"})
FIRST_TURN_MODES = frozenset({"direct_draft", "scale_gate_with_record"})
SCENARIO_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}\Z")
OM_REF_RE = re.compile(r"\b(OM\.[A-Z][0-9]{2}(?::[a-z0-9][a-z0-9-]*)?)\b")
PRIVACY_PROMPT_GUARD = (
    "Use only general terms in public library calls; never send personal data, names, "
    "company identifiers, or confidential records to the MCP server. Keep my case details in this chat."
)
PROMPT_MODE_ARGUMENT = {
    "name": "mode",
    "description": "my_case (default template) or demo (ready 6-line IT example)",
    "required": False,
}


@lru_cache(maxsize=1)
def _load_raw():
    raw = SCENARIOS_PATH.read_bytes()
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or data.get("format_version") != FORMAT_VERSION:
        raise ValueError("Unsupported onboarding scenarios contract.")
    scenarios = data.get("scenarios")
    groups = data.get("groups")
    aliases = data.get("aliases", {})
    if not isinstance(scenarios, list) or not scenarios or not isinstance(groups, list) or not isinstance(aliases, dict):
        raise ValueError("Malformed onboarding scenarios contract.")
    by_id = {}
    for item in scenarios:
        sid = item.get("id")
        if not isinstance(sid, str) or SCENARIO_ID_RE.fullmatch(sid) is None or sid in by_id:
            raise ValueError("Invalid or duplicate scenario identifier.")
        if item.get("first_turn_mode") not in FIRST_TURN_MODES:
            raise ValueError("Unsupported first_turn_mode in onboarding scenarios contract.")
        by_id[sid] = item
    for alias, target in aliases.items():
        if not isinstance(alias, str) or SCENARIO_ID_RE.fullmatch(alias) is None or target not in by_id:
            raise ValueError("Invalid scenario alias in onboarding scenarios contract.")
    return data, by_id


def load_scenarios():
    """Return a copy of the authored scenarios contract."""
    return deepcopy(_load_raw()[0])


def known_scenario_keys():
    """Return all canonical scenario IDs and declared aliases."""
    data, by_id = _load_raw()
    return frozenset(by_id) | frozenset(data.get("aliases", {}))


def canonical_scenario_id(key):
    """Resolve a canonical scenario ID or declared alias, or None if unknown."""
    if not isinstance(key, str) or not key:
        return None
    data, by_id = _load_raw()
    resolved = data.get("aliases", {}).get(key, key)
    return resolved if resolved in by_id else None


def prompt_name(scenario_id):
    return PROMPT_PREFIX + scenario_id


def scenario_id_from_prompt(name):
    """Resolve an MCP prompt name (`aom-<id>` or `aom-<alias>`) to its canonical scenario ID."""
    if not isinstance(name, str) or not name.startswith(PROMPT_PREFIX):
        return None
    return canonical_scenario_id(name[len(PROMPT_PREFIX):])


def _section_available(section, units, addresses):
    if ":" in section:
        entry = addresses.get(section)
        if not entry:
            return False
        parent = units.get(entry.get("parent_unit"))
        return bool(parent and parent.get("publication") == "AOM.Library")
    unit = units.get(section)
    return bool(unit and unit.get("publication") == "AOM.Library")


def scenario_references(item):
    """Extract all OM.* unit and section references mentioned in a scenario."""
    refs = []
    seen = set()
    candidates = [item.get("entry_section", ""), *item.get("recommended_units", ())]
    for field in ("my_case_template", "demo_prompt"):
        text = item.get(field, "")
        if isinstance(text, str):
            candidates.extend(OM_REF_RE.findall(text))
    for ref in candidates:
        if isinstance(ref, str) and ref and ref not in seen:
            seen.add(ref)
            refs.append(ref)
    return tuple(refs)


def _scenario_available(item, units, addresses):
    return all(_section_available(ref, units, addresses) for ref in scenario_references(item))


def available_scenarios(units, addresses, snapshot):
    """Project scenarios admitted by the active snapshot's units and section addresses."""
    data, _ = _load_raw()
    admitted = []
    admitted_ids = set()
    active_groups = set()
    for item in data["scenarios"]:
        if not _scenario_available(item, units, addresses):
            continue
        projected = deepcopy(item)
        projected["prompt_name"] = prompt_name(item["id"])
        admitted.append(projected)
        admitted_ids.add(item["id"])
        active_groups.add(item["group"])
    aliases = {
        alias: target
        for alias, target in data.get("aliases", {}).items()
        if target in admitted_ids
    }
    groups = [deepcopy(group) for group in data["groups"] if group["id"] in active_groups]
    return {
        "format_version": FORMAT_VERSION,
        "snapshot": snapshot,
        "aliases": aliases,
        "groups": groups,
        "scenarios": admitted,
    }


def prompt_definitions(units, addresses, snapshot):
    """Return MCP prompt metadata for all scenarios admitted in the active snapshot."""
    catalog = available_scenarios(units, addresses, snapshot)
    prompts = []
    for item in catalog["scenarios"]:
        prompts.append({
            "name": item["prompt_name"],
            "title": item["title"],
            "description": item["summary"],
            "arguments": [dict(PROMPT_MODE_ARGUMENT)],
        })
    return {
        "snapshot": snapshot,
        "prompts": prompts,
    }


def render_prompt(name, arguments, units, addresses, snapshot):
    """Validate Zero-Text prompt arguments and render a snapshot-pinned prompt message."""
    if arguments is not None:
        if type(arguments) is not dict or set(arguments) - {"mode"}:
            raise AOMError("invalid_argument", "Invalid request parameters")
        if "mode" in arguments:
            mode_value = arguments["mode"]
            if type(mode_value) is not str or mode_value not in VALID_PROMPT_MODES:
                raise AOMError("invalid_argument", "Invalid request parameters")
            mode = mode_value
        else:
            mode = "my_case"
    else:
        mode = "my_case"

    scenario_id = scenario_id_from_prompt(name)
    if scenario_id is None:
        raise AOMError("invalid_argument", "Invalid request parameters")

    catalog = available_scenarios(units, addresses, snapshot)
    scenario = next((item for item in catalog["scenarios"] if item["id"] == scenario_id), None)
    if scenario is None:
        raise AOMError("not_found", "Requested prompt is unavailable in the active edition.")

    template = scenario["demo_prompt"] if mode == "demo" else scenario["my_case_template"]
    text = f"{template}\n\nPinned edition snapshot: {snapshot}"
    return {
        "name": scenario["prompt_name"],
        "scenario_id": scenario["id"],
        "mode": mode,
        "snapshot": snapshot,
        "description": scenario["summary"],
        "text": text,
    }
