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
FORMAT_VERSION = "aom-onboarding-scenarios-v2"
PROMPT_PREFIX = "aom-"
VALID_PROMPT_MODES = frozenset({"my_case", "demo"})
FIRST_TURN_MODES = frozenset({"direct_draft", "scale_gate_with_record"})
HUMAN_FACE_FIELDS = (
    "role_label",
    "title",
    "summary",
    "deliverable_badge",
    "action_label",
    "visible_prompt_body",
    "visible_demo_body",
)
AGENT_FACE_FIELDS = (
    "entry_section",
    "recommended_units",
    "recommended_max_bytes",
    "first_turn_mode",
    "my_case_template",
    "demo_prompt",
)
SCENARIO_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}\Z")
OM_REF_RE = re.compile(r"\b(OM\.[A-Z][0-9]{2}(?::[a-z0-9][a-z0-9-]*)?)\b")
PRIVACY_PROMPT_GUARD = (
    "Use only general terms in public library calls; never send personal data, names, "
    "company identifiers, or confidential records to the MCP server. Keep my case details in this chat."
)
PROMPT_MODE_ARGUMENT = {
    "name": "mode",
    "description": "my_case (default template) or demo (ready 6-line synthetic example)",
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
        if not isinstance(item, dict):
            raise ValueError("Malformed scenario entry in onboarding scenarios contract.")
        sid = item.get("id")
        if not isinstance(sid, str) or SCENARIO_ID_RE.fullmatch(sid) is None or sid in by_id:
            raise ValueError("Invalid or duplicate scenario identifier.")
        human_face = item.get("human_face")
        agent_face = item.get("agent_face")
        if not isinstance(human_face, dict) or not isinstance(agent_face, dict):
            raise ValueError("Scenario entry must define human_face and agent_face.")
        for field in HUMAN_FACE_FIELDS:
            if not isinstance(human_face.get(field), str) or not human_face[field].strip():
                raise ValueError(f"Malformed human_face.{field} in onboarding scenarios contract.")
        if agent_face.get("first_turn_mode") not in FIRST_TURN_MODES:
            raise ValueError("Unsupported first_turn_mode in onboarding scenarios contract.")
        if (
            not isinstance(agent_face.get("entry_section"), str)
            or not agent_face["entry_section"].strip()
            or not isinstance(agent_face.get("recommended_units"), list)
            or not agent_face["recommended_units"]
            or type(agent_face.get("recommended_max_bytes")) is not int
            or agent_face["recommended_max_bytes"] <= 0
            or not isinstance(agent_face.get("my_case_template"), str)
            or not agent_face["my_case_template"].strip()
            or not isinstance(agent_face.get("demo_prompt"), str)
            or not agent_face["demo_prompt"].strip()
        ):
            raise ValueError("Malformed agent_face in onboarding scenarios contract.")
        by_id[sid] = item
    for alias, target in aliases.items():
        if not isinstance(alias, str) or SCENARIO_ID_RE.fullmatch(alias) is None or target not in by_id:
            raise ValueError("Invalid scenario alias in onboarding scenarios contract.")
    return data, by_id


def _project_scenario(item):
    """Return a scenario dict with nested human_face/agent_face and flat compatibility fields."""
    human_face = deepcopy(item["human_face"])
    agent_face = deepcopy(item["agent_face"])
    return {
        "id": item["id"],
        "kind": item["kind"],
        "group": item["group"],
        "human_face": human_face,
        "agent_face": agent_face,
        "role_label": human_face["role_label"],
        "title": human_face["title"],
        "summary": human_face["summary"],
        "deliverable_badge": human_face["deliverable_badge"],
        "action_label": human_face["action_label"],
        "visible_prompt_body": human_face["visible_prompt_body"],
        "visible_demo_body": human_face["visible_demo_body"],
        "entry_section": agent_face["entry_section"],
        "recommended_units": list(agent_face["recommended_units"]),
        "recommended_max_bytes": agent_face["recommended_max_bytes"],
        "first_turn_mode": agent_face["first_turn_mode"],
        "my_case_template": agent_face["my_case_template"],
        "demo_prompt": agent_face["demo_prompt"],
        "prompt_name": prompt_name(item["id"]),
    }


def load_scenarios():
    """Return a copy of the authored scenarios contract with compatibility fields."""
    data = deepcopy(_load_raw()[0])
    data["scenarios"] = [_project_scenario(item) for item in data["scenarios"]]
    return data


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
    face = item.get("agent_face") if isinstance(item.get("agent_face"), dict) else item
    refs = []
    seen = set()
    candidates = [face.get("entry_section", ""), *face.get("recommended_units", ())]
    for field in ("my_case_template", "demo_prompt"):
        text = face.get(field, "")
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
        admitted.append(_project_scenario(item))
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


def toc_scenario_entries(units, addresses, snapshot):
    """Project admitted scenarios into compact table-of-contents entries with pinned requests."""
    catalog = available_scenarios(units, addresses, snapshot)
    entries = []
    for item in catalog["scenarios"]:
        entries.append({
            "id": item["id"],
            "prompt_name": item["prompt_name"],
            "kind": item["kind"],
            "group": item["group"],
            "title": item["title"],
            "summary": item["summary"],
            "entry_section": item["entry_section"],
            "recommended_units": list(item["recommended_units"]),
            "recommended_max_bytes": item["recommended_max_bytes"],
            "first_turn_mode": item["first_turn_mode"],
            "entry_request": {
                "tool": "read_section",
                "arguments": {
                    "publication": "AOM.Library",
                    "section": item["entry_section"],
                    "expected_snapshot": snapshot,
                },
            },
            "bundle_request": {
                "tool": "read_materials",
                "arguments": {
                    "publication": "AOM.Library",
                    "units": list(item["recommended_units"]),
                    "max_bytes": item["recommended_max_bytes"],
                    "expected_snapshot": snapshot,
                },
            },
        })
    return entries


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
