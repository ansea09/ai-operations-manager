"""Read-only operations over a trusted, immutable local snapshot store.

A handle verifies a snapshot on first use. Warm calls retain that validated
manifest, verify the selected content on read, and recheck a changed index.
This bounded cache is not protection from hostile concurrent filesystem writers.
"""
from __future__ import annotations

import base64
from collections import OrderedDict
from copy import deepcopy
import hashlib
import hmac
import json
from pathlib import Path
from urllib.parse import urlsplit
import re
import sqlite3
import stat
import threading
import weakref

from . import __version__
from .admission import serving_policy
from .common import AOMError, canonical_bytes, response_json, sha256_bytes
from .constraints import (IDENTIFIER, SECTION_IDENTIFIER, valid_topic, QUERY_LIMIT,
                          TOKEN_LIMIT, QUERY_INPUT_LIMIT, query_limit_details)
from .snapshot import PUBLIC_SCOPE, PUBLIC_SCOPES, read_unit, verify_index, verify_snapshot
from .search import SectionLookup, make_snippet, quorum_terms, quorum_threshold, search_phrase_query, search_terms
from .situations import situation_suggestions
from .guidance import material_response
from .discovery import (browse_questions, discovery_sources, kind_label, profile_filter_context, profile_route, question_routes, recovery_needed, search_recovery,
                        situation_entries, software_subprofiles, SOFTWARE_OVERVIEW, software_decisions,
                        work_question_match, work_question_routes)
from .scenarios import available_scenarios, prompt_definitions, render_prompt, toc_scenario_entries
from .store import active_snapshot, cursor_secret
from .navigation import (citation, external_url, inline_source_links, matching_section, parse_sections,
                         prose_start, section_request, select_text, source_locator, source_range, source_target)
from .diagnostic import INDEX_RULES, ROUTE_SCHEMA, TEXT_FIELDS, search_text, validate_routes, summary as route_summary


TOOLS = {"get_corpus_status", "list_publications", "get_table_of_contents",
         "search", "read_pattern", "read_section", "read_materials", "backlinks"}
KINDS = {"model", "pattern", "guide", "tradeoff", "case"}
PAGE_LIMIT = 1000
READ_LIMIT = 1_000_000
CURSOR_LIMIT = 4096
HANDLE_LIMIT = 2
BATCH_BYTES = 32768
STARTUP_BATCH_BYTES = 65536
MAX_BATCH_BYTES = 131072
# Change this value when result ordering, filtering, or continuation semantics
# change. Content identity alone cannot bind a cursor to serving-code behavior.
CURSOR_RULES_VERSION = "aom-read-order-and-cursor-v8"
_BIBLIOGRAPHIC_TERMS = frozenset({
    "bibliography", "author", "authors", "edition", "editions",
    "license", "licensing", "attribution", "source", "sources", "citation", "citations",
})


def _is_bibliographic_query(query, terms):
    lowered = query.casefold()
    return "om.g08" in lowered or "source:" in lowered or bool(set(terms) & _BIBLIOGRAPHIC_TERMS)
PARAMETERS = {
    "get_corpus_status": ({"include_guide"}, set()),
    "list_publications": ({"cursor", "limit", "expected_snapshot"}, set()),
    "get_table_of_contents": ({"publication", "expected_snapshot", "unit", "route", "routes"},
                              {"publication", "expected_snapshot"}),
    "search": ({"query", "publication", "kind", "topic", "limit", "cursor", "expected_snapshot", "detail_level"},
               {"query"}),
    "read_pattern": ({"pattern_id", "expected_snapshot", "offset", "limit", "detail_level"},
                     {"pattern_id", "expected_snapshot"}),
    "read_section": ({"publication", "section", "expected_snapshot", "offset", "limit", "through", "detail_level"},
                     {"publication", "section", "expected_snapshot"}),
    "read_materials": ({"publication", "units", "expected_snapshot", "detail_level", "max_bytes", "cursor"},
                       {"publication", "units", "expected_snapshot"}),
    "backlinks": ({"id", "expected_snapshot"}, {"id", "expected_snapshot"}),
}


def _invalid(message="Invalid application arguments."):
    raise AOMError("invalid_argument", message)


def _check_request(request):
    if type(request) is not dict or request.get("tool") not in TOOLS:
        _invalid("A supported application operation is required.")
    tool = request["tool"]
    if set(request) != {"tool", "arguments"} or type(request.get("arguments")) is not dict:
        _invalid()
    args = request["arguments"]
    allowed, required = PARAMETERS[tool]
    if set(args) - allowed or not required <= set(args):
        _invalid()
    if tool == 'get_table_of_contents' and len({'unit', 'route', 'routes'} & args.keys()) > 1:
        _invalid('Choose either a material unit or a diagnostic route, not both.')
    for name, value in args.items():
        if name == 'include_guide':
            if type(value) is not bool:
                _invalid()
        elif name in {'units', 'routes'}:
            maximum = 16 if name == 'units' else 8
            pattern = IDENTIFIER if name == 'units' else SECTION_IDENTIFIER
            if (type(value) is not list or not 1 <= len(value) <= maximum
                    or any(type(item) is not str or pattern.fullmatch(item) is None for item in value)
                    or len(set(value)) != len(value)
                    or name == 'routes' and any(':' not in item for item in value)):
                _invalid('Provide a bounded list of unique canonical identifiers.')
        elif name == 'max_bytes':
            if type(value) is not int or not 4096 <= value <= MAX_BATCH_BYTES:
                _invalid('max_bytes must be an integer from 4096 through 131072.')
        elif name in {"offset", "limit"}:
            if type(value) is not int or value < (0 if name == "offset" else 1):
                _invalid()
            if name == "limit" and value > (READ_LIMIT if tool.startswith("read_") else PAGE_LIMIT):
                _invalid("Requested limit exceeds the documented application bound.")
        elif type(value) is not str or not value:
            _invalid()
        elif name in {"section", "through", "route"}:
            if SECTION_IDENTIFIER.fullmatch(value) is None:
                _invalid("Invalid section identifier.")
        elif name in {"id", "unit", "pattern_id", "publication"}:
            if IDENTIFIER.fullmatch(value) is None:
                _invalid("Invalid identifier.")
        elif name == "kind" and value not in KINDS:
            _invalid()
        elif name == "detail_level" and value not in {"compact", "full"}:
            _invalid("detail_level must be compact or full.")
        elif name == "cursor" and len(value) > CURSOR_LIMIT:
            _invalid("Invalid continuation cursor.")
        elif name == "topic" and not valid_topic(value):
            _invalid()
        elif name == "expected_snapshot" and len(value) > 128:
            _invalid()
        elif name == "query":
            if len(value) > QUERY_INPUT_LIMIT or not value.strip():
                _invalid("Search query must contain text and at most 4096 characters. Search execution accepts at most 512 characters and 32 terms.")
        if isinstance(value, str):
            try:
                value.encode("utf-8")
            except UnicodeError:
                _invalid("Application strings must be valid UTF-8 text.")


def _file_signature(path):
    """A change detector for trusted local files, not an integrity proof."""
    details = path.lstat()
    if not stat.S_ISREG(details.st_mode):
        raise AOMError("unavailable", "Library data is not a regular file.")
    return (details.st_dev, details.st_ino, details.st_size,
            details.st_mtime_ns, details.st_ctime_ns)


def _index_signature(directory):
    try:
        return _file_signature(directory / "index.sqlite")
    except (OSError, AOMError):
        return None


class _SnapshotHandle:
    def __init__(self, manifest, manifest_signature, index_signature, invalid_index_signature=None):
        self.manifest = manifest
        self.manifest_signature = manifest_signature
        self.index_signature = index_signature
        self.invalid_index_signature = invalid_index_signature
        self.index_lock = threading.Lock()
        self.catalogue_lock = threading.Lock()
        self.catalogue_signature = None
        self.catalogue_cache = None
        self.ready_body_signatures = {}
        self.units = {u["id"]: u for u in manifest["units"]}
        self.titles = frozenset(u["title"].casefold() for u in self.units.values())
        self.entries = {entry["id"]: entry for entry in manifest["content_identity"]["admitted_entries"]}
        self.source_units = {entry['path']: self.units[uid] for uid, entry in self.entries.items()}
        self.unavailable = {u["id"]: u for u in manifest["content_identity"].get("unavailable_entries", [])}
        self.publications = {p["id"]: p for p in manifest["publications"]}
        self.ordered_publications = sorted(self.publications.values(), key=lambda p: p["id"])
        self.sections = {pid: [] for pid in self.publications}
        for unit in sorted(self.units.values(), key=lambda u: u["id"]):
            self.sections[unit["publication"]].append(
                {key: unit[key] for key in ("id", "title", "kind")})


def _situation_query(args, handle):
    """First-page questions can request suggestions. Exact lookups and paging cannot."""
    query = args.get("query")
    if args.get("cursor") or not isinstance(query, str):
        return False
    name = query.strip()
    if not name or re.fullmatch(r"OM\.\S+", name, re.I):
        return False
    if handle is None:
        return True  # No verified metadata to recognize an exact title yet.
    return not (name in handle.units or name.casefold() in handle.titles or handle.lookup.matches(name))


class Library:
    """Resolve active identity once per call; retain at most two validated handles.

    Only immutable metadata is cached. Every read hashes its selected file; no
    SQLite connection is shared between calls. An in-flight call keeps its own
    handle even if promotion or cache eviction occurs meanwhile.
    """

    def __init__(self, store: Path, *, required_scope=None, worker_limit=None, public_origin=None, pattern_limit=None):
        self.store = Path(store)
        self.required_scope = required_scope
        if public_origin is not None:
            parsed = urlsplit(public_origin)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password or parsed.path not in {"", "/"} or parsed.query or parsed.fragment:
                raise AOMError("invalid_argument", "A public origin must be an HTTP(S) origin.")
        self.public_origin = public_origin.rstrip("/") if public_origin is not None else None
        if worker_limit is not None and (type(worker_limit) is not int or not 1 <= worker_limit <= 128):
            raise AOMError('invalid_argument', 'Invalid library worker limit.')
        if pattern_limit is not None and (type(pattern_limit) is not int or not 1 <= pattern_limit <= 128):
            raise AOMError('invalid_argument', 'Invalid pattern search limit.')
        self._pattern_slots = threading.BoundedSemaphore(pattern_limit) if pattern_limit is not None else None
        self._discovery_handle = None
        self._worker_slots = threading.BoundedSemaphore(worker_limit) if worker_limit is not None else None
        self._readiness_slot = threading.Lock() if worker_limit is not None else None
        self._handles = OrderedDict()
        self._handles_lock = threading.Lock()

    def _handle(self, snapshot, directory):
        signature = _file_signature(directory / "manifest.json")
        with self._handles_lock:
            cached = self._handles.get(snapshot)
            if cached is not None and cached.manifest_signature == signature:
                self._handles.move_to_end(snapshot)
                return cached
            self._handles.pop(snapshot, None)
            index_signature = _index_signature(directory)
            invalid_index_signature = None
            sections = {}
            try:
                # Normal cold load establishes both canonical and derived data.
                manifest = verify_snapshot(directory, check_index=True, sections=sections)
            except AOMError:
                # An unavailable index must not prevent exact canonical reads.
                # This fallback cannot hide canonical/manifest corruption.
                sections.clear()
                manifest = verify_snapshot(directory, check_index=False, sections=sections)
                if _index_signature(directory) == index_signature:
                    invalid_index_signature = index_signature
                index_signature = None
            if manifest["snapshot"] != snapshot or _file_signature(directory / "manifest.json") != signature:
                raise AOMError("unavailable", "Active snapshot identity changed during validation.")
            if index_signature is not None and _index_signature(directory) != index_signature:
                raise AOMError("unavailable", "Search index changed during validation.")
            handle = _SnapshotHandle(manifest, signature, index_signature, invalid_index_signature)
            handle.lookup = SectionLookup(sections)
            self._handles[snapshot] = handle
            while len(self._handles) > HANDLE_LIMIT:
                self._handles.popitem(last=False)
            return handle

    @staticmethod
    def _checked_index(directory, handle):
        with handle.index_lock:
            signature = _index_signature(directory)
            if signature is None:
                raise AOMError("unavailable", "The search index is unavailable.")
            if signature == handle.invalid_index_signature:
                raise AOMError("unavailable", "The search index failed validation.")
            if signature != handle.index_signature:
                try:
                    verify_index(directory, handle.manifest)
                except AOMError:
                    if _index_signature(directory) == signature:
                        handle.invalid_index_signature = signature
                    raise
                if _index_signature(directory) != signature:
                    raise AOMError("unavailable", "Search index changed during validation.")
                handle.index_signature = signature
                handle.invalid_index_signature = None

    def is_situation_search(self, args):
        """Classify HTTP admission without disk access or blocking the event loop."""
        ref = self._discovery_handle
        return _situation_query(args, ref() if ref is not None else None)

    def _admitted_handle(self, *, require_discover=True, expected_snapshot=None):
        snapshot, directory = active_snapshot(self.store)
        handle = self._handle(snapshot, directory)
        scope = handle.manifest['content_identity']['scope']
        permitted_scopes = PUBLIC_SCOPES if self.required_scope == PUBLIC_SCOPE else {self.required_scope}
        if self.required_scope is not None and scope not in permitted_scopes:
            raise AOMError('unavailable', 'The active edition is not admitted to this service.')
        policy = serving_policy(self.store, snapshot)
        if not policy["serve"]:
            raise AOMError("unavailable", "The requested library operation is unavailable under the current disposition.",
                           details={"reason": "snapshot_revoked"})
        if require_discover and not policy["discover"]:
            raise AOMError("unavailable", "The requested library operation is unavailable under the current disposition.")
        if expected_snapshot is not None and expected_snapshot != snapshot:
            raise AOMError("snapshot_mismatch", "The requested snapshot is not active.")
        return snapshot, handle

    def _run_in_worker_slot(self, fn):
        if self._worker_slots is None:
            return fn()
        if not self._worker_slots.acquire(blocking=False):
            raise AOMError('unavailable', 'The public library is busy. Retry later.')
        try:
            return fn()
        finally:
            self._worker_slots.release()

    def list_scenarios(self, expected_snapshot=None) -> dict:
        """Return admitted onboarding scenarios for the active snapshot from RAM."""
        def _execute():
            snapshot, handle = self._admitted_handle(require_discover=True, expected_snapshot=expected_snapshot)
            return available_scenarios(handle.units, handle.lookup.addresses, snapshot)
        return self._run_in_worker_slot(_execute)

    def list_prompts(self) -> dict:
        """Return admitted Zero-Text MCP Prompt definitions for the active snapshot from RAM."""
        def _execute():
            snapshot, handle = self._admitted_handle(require_discover=True)
            return prompt_definitions(handle.units, handle.lookup.addresses, snapshot)
        return self._run_in_worker_slot(_execute)

    def get_prompt(self, name: str, arguments: dict | None = None) -> dict:
        """Render a Zero-Text MCP Prompt pinned to the active snapshot from RAM."""
        def _execute():
            snapshot, handle = self._admitted_handle(require_discover=True)
            return render_prompt(name, arguments, handle.units, handle.lookup.addresses, snapshot)
        return self._run_in_worker_slot(_execute)

    def call(self, request: dict) -> dict:
        if type(request) is not dict or type(request.get("tool")) is not str or request["tool"] not in TOOLS:
            _invalid("A supported application operation is required.")
        if self._worker_slots is None:
            return self._call(request)
        # This slot belongs to the synchronous worker, not its awaiting request.
        # Client cancellation must not release capacity while work is still running.
        if not self._worker_slots.acquire(blocking=False):
            return {'tool': request['tool'], 'status': 'error', 'snapshot': 'unavailable',
                    'error': {'code': 'unavailable', 'message': 'The public library is busy. Retry later.'}}
        try:
            return self._call(request)
        finally:
            self._worker_slots.release()

    def ready(self, expected_snapshot):
        """Run the fixed reading check in its own worker slot, including after client cancellation."""
        if self._readiness_slot is None:
            return self._check_ready(expected_snapshot)
        if not self._readiness_slot.acquire(blocking=False):
            return False
        try:
            return self._check_ready(expected_snapshot)
        finally:
            self._readiness_slot.release()

    def _check_ready(self, expected_snapshot):
        # Use the same operations as readers. The whole check already holds its worker slot.
        status = self._call({'tool': 'get_corpus_status', 'arguments': {}})
        if status['status'] != 'ok':
            return False
        if expected_snapshot is None:
            return True  # Local subsets and the managed-disk profile may have other units.
        if status['snapshot'] != expected_snapshot:
            return False

        guide = 'OM.G05'
        read = self._call({'tool': 'read_section', 'arguments': {
            'publication': 'AOM.Library', 'section': guide, 'expected_snapshot': expected_snapshot}})
        if read['status'] != 'ok' or read['snapshot'] != expected_snapshot:
            return False
        body = read['data']
        text = body['text']
        if (body['id'] != guide or not text or body['complete'] is not True
                or body['next_offset'] is not None or body['offset'] != 0
                or len(text) != body['total_characters']
                or sha256_bytes(text.encode('utf-8')) != body['content_sha256']):
            return False

        search = self._call({'tool': 'search', 'arguments': {
            'query': 'Using AI Operations Manager', 'limit': 1, 'expected_snapshot': expected_snapshot}})
        if search['snapshot'] != expected_snapshot:
            return False
        try:
            snapshot, directory = active_snapshot(self.store)
            if snapshot != expected_snapshot:
                return False
            handle = self._handle(snapshot, directory)
            self._checked_index(directory, handle)
            self._check_ready_bodies(directory, handle)
            policy = serving_policy(self.store, expected_snapshot)
        except (AOMError, OSError):
            return False
        if not policy['serve']:
            return False
        if not policy['discover']:
            # Keep known reads routed to the edition that enforces withdrawal.
            return search['status'] == 'error' and search['error']['code'] == 'unavailable'
        return search['status'] == 'ok' and any(row['id'] == guide for row in search['data']['results'])

    @staticmethod
    def _check_ready_bodies(directory, handle):
        # A warm read of the guide alone cannot detect damage to another admitted material.
        for unit in handle.units.values():
            name = unit['content_path']
            path = directory / name
            signature = _file_signature(path)
            if handle.ready_body_signatures.get(name) != signature:
                read_unit(directory, unit)
                if _file_signature(path) != signature:
                    raise AOMError('unavailable', 'Canonical text changed during readiness verification.')
                handle.ready_body_signatures[name] = signature

    def _call(self, request: dict) -> dict:
        # Unknown operations remain outside the known-operation response union.
        if type(request) is not dict or type(request.get("tool")) is not str or request["tool"] not in TOOLS:
            _invalid("A supported application operation is required.")
        tool = request["tool"]
        snapshot = "unavailable"
        admitted = False
        try:
            _check_request(request)
            snapshot, directory = active_snapshot(self.store)
            handle = self._handle(snapshot, directory)
            scope = handle.manifest['content_identity']['scope']
            permitted_scopes = PUBLIC_SCOPES if self.required_scope == PUBLIC_SCOPE else {self.required_scope}
            if self.required_scope is not None and scope not in permitted_scopes:
                # Use the same resolved handle for admission and the response.
                # Never reveal an internal edition's metadata through public ingress.
                snapshot = 'unavailable'
                raise AOMError('unavailable', 'The active edition is not admitted to this service.')
            admitted = True
            policy = serving_policy(self.store, snapshot)
            if self._pattern_slots is not None:
                # A hint for admission only. Never serve from it or extend the handle cache.
                self._discovery_handle = weakref.ref(handle) if policy['serve'] and policy['discover'] else None
            if not policy["serve"]:
                raise AOMError("unavailable", "The requested library operation is unavailable under the current disposition.",
                               details={"reason": "snapshot_revoked"})
            if not policy["discover"] and tool in {
                    "list_publications", "get_table_of_contents", "search", "backlinks"}:
                raise AOMError("unavailable", "The requested library operation is unavailable under the current disposition.")
            args = request["arguments"]
            if args.get("expected_snapshot", snapshot) != snapshot:
                raise AOMError("snapshot_mismatch", "The requested snapshot is not active.")
            position = self._position(tool, args, snapshot)
            if tool == "search" and "publication" in args and args["publication"] not in handle.publications:
                raise AOMError("not_found", "Publication not found.")
            if tool == "search" and (details := query_limit_details(args["query"])):
                sections = self._discovery_sections(directory, handle, publication=args.get("publication"))
                error = {"code": "invalid_argument",
                         "message": "Search was not executed. Use at most 512 characters and 32 terms; choose an offered shorter query or a question route.",
                         "details": details,
                         "recovery": search_recovery(args, snapshot, empty=True,
                                                     available_sections=sections, rejected=True)}
                if entries := situation_entries(sections, snapshot):
                    error["situation_entries"] = entries
                menu = browse_questions(sections, snapshot)
                if menu:
                    error["browse_questions"] = menu
                context = profile_filter_context(args, snapshot, available_sections=sections, rejected=True)
                if context:
                    error["filter_context"] = context
                return {"tool": tool, "status": "error", "snapshot": snapshot, "error": error}
            data = self._dispatch(tool, args, snapshot, directory, handle, position)
            if policy['discover'] and scope in PUBLIC_SCOPES:
                self._attach_related_methods(tool, data, directory, handle, snapshot)
            if tool == 'read_materials':
                return material_response(snapshot, deepcopy(data))
            if (tool == 'read_section' and args['publication'] == 'AOM.Library'
                    and args['section'] == SOFTWARE_OVERVIEW and policy['discover']
                    and not args.get('through') and not data['offset'] and data['complete']):
                decisions = software_decisions(data['text'], handle.entries, handle.lookup.addresses, snapshot)
                if decisions:
                    data['decision_entries'] = decisions
            return {"tool": tool, "status": "ok", "snapshot": snapshot, "data": deepcopy(data)}
        except AOMError as exc:
            if self.required_scope is not None and not admitted:
                snapshot = "unavailable"
            error = exc.as_dict()
            if tool == "read_pattern" and exc.next_request is not None:
                if not policy["discover"]:
                    error = {"code": "not_found", "message": "Unit not found in this edition."}
                else:
                    error["recovery"] = exc.next_request
            return {"tool": tool, "status": "error", "snapshot": snapshot, "error": error}
        except (OSError, ValueError, KeyError, TypeError, sqlite3.Error, UnicodeError):
            if self.required_scope is not None and not admitted:
                snapshot = "unavailable"
            return {"tool": tool, "status": "error", "snapshot": snapshot,
                    "error": {"code": "unavailable", "message": "The active library data is unavailable."}}

    def _binding(self, tool, args, snapshot, position):
        # Integrity token, not authorization or encryption; no query in payload.
        parameters = ({'publication': args['publication'], 'units': args['units'],
                       'detail_level': args.get('detail_level', 'compact'),
                       'max_bytes': args.get('max_bytes', BATCH_BYTES)} if tool == 'read_materials' else {
            "query": args.get("query"), "publication": args.get("publication"),
            "kind": args.get("kind"), "topic": args.get("topic"),
            "detail_level": args.get("detail_level", "compact") if tool == "search" else None})
        request_hash = sha256_bytes(canonical_bytes(parameters))
        rules = 'aom-read-materials-v1' if tool == 'read_materials' else CURSOR_RULES_VERSION
        if tool == 'search':
            rules += '-sections-v1'
        return {"version": 2, "rules_version": rules, "tool": tool,
                "snapshot": snapshot, "request_sha256": request_hash, "position": position}

    def _cursor(self, tool, args, snapshot, position):
        payload = canonical_bytes(self._binding(tool, args, snapshot, position))
        encoded = base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")
        signature = hmac.new(cursor_secret(self.store), payload, hashlib.sha256).hexdigest()
        return encoded + "." + signature

    def _position(self, tool, args, snapshot):
        cursor = args.get("cursor")
        if cursor is None:
            return [0, 0] if tool == 'read_materials' else 0
        try:
            encoded, signature = cursor.split(".")
            if re.fullmatch(r"[A-Za-z0-9_-]+", encoded) is None or re.fullmatch(r"[0-9a-f]{64}", signature) is None:
                _invalid("Invalid continuation cursor.")
            payload = base64.b64decode(encoded + "=" * (-len(encoded) % 4), altchars=b"-_", validate=True)
            expected = hmac.new(cursor_secret(self.store), payload, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(signature, expected):
                _invalid("Invalid continuation cursor.")
            binding = json.loads(payload)
            if type(binding) is not dict or set(binding) != set(self._binding(tool, args, snapshot, 0)):
                _invalid("Invalid continuation cursor.")
            position = binding['position']
            valid_position = (type(position) is list and len(position) == 2
                              and all(type(n) is int and n >= 0 for n in position)
                              and position[0] < len(args['units'])) if tool == 'read_materials' else (
                                  type(position) is int and position >= 0)
            if not valid_position or type(binding['version']) is not int or binding['version'] != 2:
                _invalid('Invalid continuation cursor.')
            if binding["snapshot"] != snapshot:
                raise AOMError("snapshot_mismatch", "The cursor snapshot is not active.")
            if binding != self._binding(tool, args, snapshot, binding["position"]):
                _invalid("The continuation cursor belongs to another request or serving-rule version.")
            return binding["position"]
        except (ValueError, TypeError, KeyError, UnicodeError):
            _invalid("Invalid continuation cursor.")

    def _page(self, values, key, tool, args, snapshot, position):
        if position > len(values):
            _invalid("Invalid continuation position.")
        end = min(position + args.get("limit", 20), len(values))
        return {key: values[position:end], "next_cursor":
                self._cursor(tool, args, snapshot, end) if end < len(values) else None}

    @staticmethod
    def _text(directory, unit):
        return read_unit(directory, unit)

    def _citation(self, unit, handle, snapshot, *, section=None, through=None, span=None):
        return citation(unit, handle.entries[unit['id']], snapshot, origin=self.public_origin,
                        section=section, through=through, span=span)

    def _catalogue(self, directory, handle, snapshot):
        unit = handle.units.get('OM.G08')
        if unit is None:
            return None
        path = directory / unit['content_path']
        with handle.catalogue_lock:
            signature = _file_signature(path)
            if handle.catalogue_cache is not None and handle.catalogue_signature == signature:
                return handle.catalogue_cache
            text = self._text(directory, unit)
            if _file_signature(path) != signature:
                raise AOMError('unavailable', 'Source catalogue changed during verification.')
            sections = {s['id']: s for s in parse_sections(text, unit['id'])}
            cached = {'unit': unit, 'text': text, 'sections': sections,
                      'locator': source_locator(unit, snapshot, origin=self.public_origin)}
            handle.catalogue_signature = signature
            handle.catalogue_cache = cached
            return cached

    def _card(self, unit, handle, snapshot, catalogue=None):
        metadata = handle.entries[unit['id']]['metadata']
        ref = self._citation(unit, handle, snapshot)
        card = {key: metadata[key] for key in ('id', 'title', 'kind', 'publication',
                'unit_version', 'intended_use', 'applicability', 'topics', 'source_refs')}
        card['citation'] = ref
        card['relations'] = [dict(relation, citation=ref) for relation in unit['relations']]
        resolved = []
        for reference in metadata['source_refs']:
            row = {'reference': reference, 'kind': 'unresolved'}
            if external_url(reference):
                row.update(kind='external', url=reference)
            elif catalogue and reference.startswith('source:'):
                section = 'OM.G08:' + reference[len('source:'):]
                found = catalogue['sections'].get(section)
                if found:
                    locator = source_locator(catalogue['unit'], snapshot, section, self.public_origin)
                    span = source_range(catalogue['text'], found['start'], found['end'])
                    row.update(kind='catalogue', **locator,
                               citation=self._citation(catalogue['unit'], handle, snapshot, section=section, span=span))
            resolved.append(row)
        card['resolved_sources'] = resolved
        if catalogue:
            card['source_catalogue'] = catalogue['locator']
        return card

    @staticmethod
    def _summary_card(unit, handle):
        """Discovery fields only; counts mean omitted detail, never no evidence."""
        entry = handle.entries[unit['id']]
        metadata = entry['metadata']
        return {key: metadata[key] for key in ('id', 'title', 'kind', 'publication',
                'unit_version', 'intended_use', 'applicability', 'topics')} | {
            'source_path': entry['path'],
            'relation_count': len(unit['relations']),
            'source_count': len(metadata['source_refs'])}

    @staticmethod
    def _method_fit(unit, handle):
        metadata = handle.entries[unit['id']]['metadata']
        if unit['kind'] != 'pattern' or 'receiving_result' not in metadata:
            return None
        fit = {'when': metadata['applicability'], 'work_product': metadata['receiving_result']}
        onward = [r for r in metadata['relations'] if r['relation_type'] == 'continues_with']
        if len(onward) == 1:
            relation = onward[0]
            target = handle.units.get(relation['target'])
            if target and target['publication'] == unit['publication']:
                fit['continuation'] = {key: relation[key] for key in
                                       ('target', 'condition', 'result', 'reuse_or_stop')}
        return fit

    def _section_entry(self, section, text, unit, handle, snapshot, *, include_request=False):
        entry = {key: section[key] for key in ('id', 'key', 'title', 'level', 'parent_unit')} | {
            'citation': self._citation(unit, handle, snapshot, section=section['id'],
                                      span=source_range(text, section['start'], section['end']))}
        if include_request:
            entry['request'] = section_request(unit['publication'], section['id'], snapshot)
        return entry

    @staticmethod
    def _related_methods(unit, text, handle, snapshot, *, line_start=1, whole=False):
        rows = {}
        if whole:
            for relation in unit['relations']:
                target = handle.units.get(relation['target'])
                if relation['relation_type'] == 'continues_with' and target and target['kind'] in {'guide', 'pattern'}:
                    rows[target['id']] = {
                        'kind': 'continuation', 'label': target['title'],
                        **{k: relation[k] for k in ('condition', 'result', 'reuse_or_stop') if k in relation},
                        'request': section_request(target['publication'], target['id'], snapshot)}
        for number, label, destination in inline_source_links(text, line_start):
            linked = source_target(handle.entries[unit['id']]['path'], handle.source_units, destination)
            if linked is None:
                continue
            target, anchor = linked
            if target['id'] == unit['id'] or target['kind'] not in {'guide', 'pattern'}:
                continue
            if anchor and (anchor.split(':', 1)[0] != target['id'] or anchor not in handle.lookup.addresses):
                continue
            selected = anchor or target['id']
            rows.setdefault(selected, {
                'kind': 'source_link', 'label': label, 'source_line': number,
                'request': section_request(target['publication'], selected, snapshot)})
        return list(rows.values())

    @staticmethod
    def _fit_related_methods(data, routes, fits):
        # Pick the largest useful prefix without changing the text or cursor.
        low, high = 0, len(routes)
        while low < high:
            count = (low + high + 1) // 2
            data['related_methods'] = routes[:count]
            if fits():
                low = count
            else:
                high = count - 1
        if low:
            data['related_methods'] = routes[:low]
        else:
            data.pop('related_methods', None)

    def _attach_related_methods(self, tool, data, directory, handle, snapshot):
        if tool == 'read_materials':
            def fits():
                return len(response_json(material_response(snapshot, data)).encode('utf-8')) <= data['max_bytes']

            for item in data['items']:
                if item['status'] != 'ok' or not (read := item['data'])['complete']:
                    continue
                unit = handle.units[item['id']]
                try:
                    text = self._text(directory, unit) if read['offset'] else read['text']
                except AOMError:
                    # The canonical portion has already been verified. Routes
                    # derived from a separate read are optional.
                    continue
                self._fit_related_methods(read, self._related_methods(unit, text, handle, snapshot, whole=True), fits)
        elif tool in {'read_pattern', 'read_section'} and data['complete']:
            unit = handle.units[data['parent_unit']]
            text = data['text']
            if data['offset']:
                try:
                    text, _ = select_text(self._text(directory, unit), unit['id'], data['id'],
                                          data['citation'].get('through'))
                except AOMError:
                    return
            routes = self._related_methods(unit, text, handle, snapshot,
                                           line_start=data['source_range']['line_start'], whole=data['id'] == unit['id'])
            if routes:
                data['related_methods'] = routes
        elif tool == 'get_table_of_contents' and 'unit' in data:
            unit = handle.units[data['unit']['id']]
            try:
                text = self._text(directory, unit)
            except AOMError:
                return
            self._fit_related_methods(data, self._related_methods(unit, text, handle, snapshot, whole=True),
                                      lambda: self._response_bytes(tool, snapshot, data) <= MAX_BATCH_BYTES)

    def _routes(self, directory, guide, handle):
        text = self._text(directory, guide)
        if handle.manifest['content_identity']['index_rules_version'] != INDEX_RULES:
            return text, []
        return text, validate_routes(text, guide, handle.units, handle.unavailable)

    def _route_view(self, directory, handle, publication, selected, snapshot):
        guide = handle.units.get(selected.split(':', 1)[0])
        if guide is None or guide['publication'] != publication or guide['kind'] != 'guide':
            raise AOMError('not_found', 'Diagnostic guide not found in this publication.')
        text, routes = self._routes(directory, guide, handle)
        if not routes:
            raise AOMError('unavailable', 'This edition has no diagnostic route view for the selected guide. Read the available guide or use the material catalogue.')
        base = {'publication': publication, 'route_schema': ROUTE_SCHEMA,
                'source': source_locator(guide, snapshot, origin=self.public_origin)}
        if selected == guide['id']:
            return base | {'detail_level': 'compact',
                           'routes': [route_summary(route, publication, snapshot) for route in routes]}
        route = next((route for route in routes if route['id'] == selected), None)
        if route is None:
            raise AOMError('not_found', 'Diagnostic route not found.')
        methods = []
        for uid in route['method_refs']:
            target = handle.units.get(uid)
            if target is None:
                methods.append({'id': uid, 'availability': 'unavailable'})
                continue
            metadata = handle.entries[uid]['metadata']
            arguments = {'publication': publication, 'section': uid, 'expected_snapshot': snapshot}
            tool = 'read_section'
            methods.append({'id': uid, 'availability': 'available',
                            'intended_use': metadata['intended_use'],
                            'applicability': metadata['applicability'],
                            'read_request': {'tool': tool, 'arguments': arguments}})
        detail = {key: route[key] for key in ('id', 'title', *TEXT_FIELDS, 'method_refs')}
        detail.update(method_basis=methods,
                      citation=self._citation(guide, handle, snapshot, section=selected,
                          span=source_range(text, route['start'], route['end'])),
                      read_request={'tool': 'read_section', 'arguments': {
                          'publication': publication, 'section': selected, 'expected_snapshot': snapshot}},
                      example_request={'tool': 'read_section', 'arguments': {
                          'publication': publication, 'section': route['example_section'], 'expected_snapshot': snapshot}})
        return base | {'detail_level': 'full', 'route': detail}

    @staticmethod
    def _response_bytes(tool, snapshot, data):
        return len(json.dumps({'tool': tool, 'status': 'ok', 'snapshot': snapshot,
                               'data': data}, ensure_ascii=False).encode('utf-8'))

    def _batch_read(self, args, snapshot, directory, handle, position, *, wrap=None):
        # Resolve one immutable handle for the whole page. A continuation is a
        # new call and must still match the active snapshot and request binding.
        selected = {key: args[key] for key in ('publication', 'units')}
        selected.update(expected_snapshot=snapshot,
                        detail_level=args.get('detail_level', 'compact'),
                        max_bytes=args.get('max_bytes', BATCH_BYTES))
        budget = selected['max_bytes']
        index, offset = position
        if index >= len(selected['units']):
            _invalid('Invalid material continuation position.')
        if wrap is None:
            wrap = lambda data: material_response(snapshot, data)

        def page(items, following):
            next_request = None
            if following is not None:
                next_request = {'tool': 'read_materials', 'arguments': {
                    **selected, 'cursor': self._cursor('read_materials', selected, snapshot, following)}}
            return {'publication': selected['publication'], 'detail_level': selected['detail_level'],
                    'max_bytes': budget, 'items': items, 'complete': following is None,
                    'next_request': next_request}

        def fits(items, following):
            return len(response_json(wrap(page(items, following))).encode('utf-8')) <= budget

        items = []
        while index < len(selected['units']):
            uid = selected['units'][index]
            after = [index + 1, 0] if index + 1 < len(selected['units']) else None
            try:
                data = self._read_data('read_section', {
                    'publication': selected['publication'], 'section': uid,
                    'offset': offset, 'detail_level': selected['detail_level']},
                    snapshot, directory, handle)
                item = {'id': uid, 'status': 'ok', 'data': data}
            except AOMError as exc:
                item = {'id': uid, 'status': 'error',
                        'error': {'code': exc.code, 'message': exc.message}}
            if fits([*items, item], after):
                items.append(item)
                index, offset = index + 1, 0
                continue
            if items:
                return page(items, [index, offset])
            if item['status'] == 'ok':
                original = item['data']['text']

                def fragment(count):
                    end = offset + count
                    complete = end == data['total_characters']
                    return {'id': uid, 'status': 'ok', 'data': {
                        **data, 'text': original[:count], 'complete': complete,
                        'next_offset': None if complete else end}}

                # Bound the actual serialized UTF-8 response, including metadata,
                # escaping and its signed continuation. Never split a code point.
                low, high = 0, len(original)
                while low < high:
                    middle = (low + high + 1) // 2
                    following = after if middle == len(original) else [index, offset + middle]
                    if fits([fragment(middle)], following):
                        low = middle
                    else:
                        high = middle - 1
                if low:
                    return page([fragment(low)], after if low == len(original) else [index, offset + low])
                item = {'id': uid, 'status': 'error', 'error': {
                    'code': 'invalid_argument',
                    'message': 'Material metadata cannot fit this response budget. Use compact detail_level or a larger max_bytes; a single-material read is also available.'}}
            if not fits([item], after):
                _invalid('Response budget cannot hold the material request metadata. Use fewer IDs or a larger max_bytes.')
            items.append(item)
            index, offset = index + 1, 0
        return page(items, None)

    def _read_data(self, tool, args, snapshot, directory, handle):
        if tool == 'read_section' and args['publication'] not in handle.publications:
            raise AOMError('not_found', 'Publication not found.')
        selected = args.get('pattern_id', args.get('section'))
        uid = selected.split(':', 1)[0]
        unit = handle.units.get(uid)
        if unit is None:
            if uid in handle.unavailable:
                raise AOMError('unavailable', 'Unit is not available in this edition.')
            raise AOMError('not_found', 'Unit not found in this edition.')
        if tool == 'read_pattern' and unit['kind'] != 'pattern':
            kind = unit['kind']
            publication = unit['publication']
            read_args = {'publication': publication, 'section': uid, 'expected_snapshot': snapshot}
            for option in ('detail_level', 'offset', 'limit'):
                if option in args:
                    read_args[option] = args[option]
            raise AOMError(
                'invalid_argument',
                f'{uid} is a {kind} in {publication}. read_pattern accepts patterns only. '
                'Use the read_section call in error.next_request.',
                details={'reason': 'wrong_material_kind', 'expected_kind': 'pattern', 'actual_kind': kind},
                next_request={'tool': 'read_section', 'arguments': read_args})
        if tool == 'read_section' and unit['publication'] != args['publication']:
            raise AOMError('not_found', 'Unit not found in this publication.')
        compact = args.get('detail_level', 'compact') == 'compact'
        catalogue = None if compact else self._catalogue(directory, handle, snapshot)
        original = self._text(directory, unit)
        text, span = select_text(original, uid, selected, args.get('through'))
        offset = args.get("offset", 0)
        if offset > len(text):
            _invalid("Read offset exceeds the selected content length.")
        end = min(offset + args.get("limit", len(text)), len(text))
        metadata = handle.entries[uid]['metadata']
        result = {"id": selected, "kind": unit["kind"], "language": "en", "text": text[offset:end],
                "citation": self._citation(unit, handle, snapshot, section=selected,
                                           through=args.get('through'), span=span),
                "content_sha256": unit["text_sha256"],
                "offset": offset, "total_characters": len(text), "complete": end == len(text),
                "next_offset": None if end == len(text) else end,
                'parent_unit': uid, 'section': selected, 'selection_sha256': sha256_bytes(text.encode('utf-8')),
                'source_range': span, 'unit': self._summary_card(unit, handle) if compact else self._card(unit, handle, snapshot, catalogue),
                'reading_context': {
                    'full_unit': {'publication': unit['publication'], 'section': uid, 'expected_snapshot': snapshot},
                    'intended_use': metadata['intended_use'], 'applicability': metadata['applicability'],
                    'notice': 'A selected section is a reading view. Recover the full method and its relevant conditions before applying it.'}}
        if compact:
            result['metadata_request'] = {'tool': 'get_table_of_contents', 'arguments': {
                'publication': unit['publication'], 'unit': uid, 'expected_snapshot': snapshot}}
        return result

    def _dispatch(self, tool, args, snapshot, directory, handle, position):
        manifest, units, publications = handle.manifest, handle.units, handle.publications
        if tool == "get_corpus_status":
            identity = manifest["content_identity"]
            result = {"server_version": __version__, "built_at": manifest["built_at"],
                    "source_revisions": [{"source": r["id"], "revision": r["revision"],
                        "checked_at": manifest["built_at"], "freshness": "unknown"}
                        for r in identity.get("source_revisions", [])],
                    "completeness": {"available_units": len(units),
                                     "required_units": len(units) + len(identity.get("unavailable_entries", []))}}
            if args.get('include_guide'):
                selected = {'publication': 'AOM.Library', 'units': ['OM.G05'], 'expected_snapshot': snapshot,
                            'max_bytes': STARTUP_BATCH_BYTES}
                wrap = lambda data: {'tool': tool, 'status': 'ok', 'snapshot': snapshot,
                                     'data': {**result, 'startup': data}}
                result['startup'] = self._batch_read(selected, snapshot, directory, handle, [0, 0], wrap=wrap)
            return result
        if tool == "read_materials":
            return self._batch_read(args, snapshot, directory, handle, position)
        if tool in {'read_pattern', 'read_section'}:
            return self._read_data(tool, args, snapshot, directory, handle)
        if tool == "list_publications":
            return self._page(handle.ordered_publications, "publications", tool, args, snapshot, position)
        if tool == "get_table_of_contents" and args["publication"] not in publications:
            raise AOMError("not_found", "Publication not found.")
        if tool == "get_table_of_contents":
            publication = args['publication']
            if 'routes' in args:
                rows = []
                for selected in args['routes']:
                    try:
                        data = self._route_view(directory, handle, publication, selected, snapshot)
                        rows.append({'id': selected, 'status': 'ok', 'data': data})
                    except AOMError as exc:
                        rows.append({'id': selected, 'status': 'error',
                                     'error': {'code': exc.code, 'message': exc.message}})
                result = {'publication': publication, 'detail_level': 'full', 'routes': rows}
                if self._response_bytes(tool, snapshot, result) > MAX_BATCH_BYTES:
                    _invalid('Selected routes exceed the response bound. Request fewer routes.')
                return result
            if 'route' in args:
                return self._route_view(directory, handle, publication, args['route'], snapshot)
            if 'unit' in args:
                uid = args['unit']
                unit = units.get(uid)
                if unit is None:
                    code = 'unavailable' if uid in handle.unavailable else 'not_found'
                    raise AOMError(code, 'Unit is not available in this edition.')
                if unit['publication'] != publication:
                    raise AOMError('not_found', 'Unit not found in the publication.')
                text = self._text(directory, unit)
                catalogue = self._catalogue(directory, handle, snapshot)
                result = {'publication': publication, 'detail_level': 'full',
                        'unit': self._card(unit, handle, snapshot, catalogue),
                        'sections': [self._section_entry(section, text, unit, handle, snapshot, include_request=True)
                                     for section in parse_sections(text, uid)]}
                guide = units.get('OM.G04')
                if guide and guide['publication'] == publication:
                    _, routes = self._routes(directory, guide, handle)
                    related = [route_summary(route, publication, snapshot) for route in routes
                               if uid == guide['id'] or uid in route['method_refs']]
                    if related:
                        result['diagnostic_routes'] = related
                return result
            cards = [self._summary_card(unit, handle)
                     for unit in sorted(units.values(), key=lambda unit: unit['id']) if unit['publication'] == publication]
            topics, kinds = {}, {}
            for card in cards:
                kinds[card['kind']] = kinds.get(card['kind'], 0) + 1
                for topic in card['topics']:
                    topics[topic] = topics.get(topic, 0) + 1
            profiles = []
            if publication == 'AOM.Library':
                for route in question_routes():
                    topic = route.get('topic')
                    if not topic:
                        continue
                    topics.pop(topic, None)
                    uid = route['section'].split(':', 1)[0]
                    unit = units.get(uid)
                    if unit and unit['publication'] == publication:
                        profile = {'id': topic, 'title': unit['title'],
                                   'request': {'tool': 'read_section', 'arguments': {
                                       'publication': publication, 'section': uid, 'expected_snapshot': snapshot}}}
                        if uid == 'OM.G09':
                            decisions = None
                            if SOFTWARE_OVERVIEW in handle.lookup.addresses:
                                overview_text, _ = select_text(self._text(directory, unit), 'OM.G09', SOFTWARE_OVERVIEW)
                                decisions = software_decisions(overview_text, handle.entries, handle.lookup.addresses, snapshot)
                                profile['overview'] = {'tool': 'read_section', 'arguments': {
                                    'publication': publication, 'section': SOFTWARE_OVERVIEW,
                                    'detail_level': 'compact', 'expected_snapshot': snapshot}}
                            if subprofiles := software_subprofiles(units, snapshot, decisions=decisions):
                                profile['subprofiles'] = subprofiles
                        profiles.append(profile)
            result = {'publication': publication, 'detail_level': 'compact', 'sections': cards, 'profiles': profiles,
                      'facets': {'count_scope': 'publication',
                                 'topics': [{'value': value, 'count': count} for value, count in sorted(topics.items())],
                                 'kinds': [{'value': value, 'label': kind_label(value), 'count': count}
                                           for value, count in sorted(kinds.items())]}}
            guide = units.get('OM.G04')
            if publication == 'AOM.Library' and guide and guide['publication'] == publication:
                if entries := situation_entries(self._section_ids(directory, guide), snapshot):
                    result['situation_entries'] = entries
            if publication == 'AOM.Library':
                if scenarios := toc_scenario_entries(handle.units, handle.lookup.addresses, snapshot):
                    result['scenarios'] = scenarios
            catalogue = self._catalogue(directory, handle, snapshot)
            if catalogue:
                result['source_catalogue'] = catalogue['locator']
            return result
        if tool == "search":
            # Recheck the admitted edition. A cancelled request can still have a live worker.
            slots = self._pattern_slots if _situation_query(args, handle) else None
            if slots is not None and not slots.acquire(blocking=False):
                raise AOMError("unavailable", "Pattern search is busy. Retry later or look up an exact ID or title.")
            try:
                self._checked_index(directory, handle)
                catalogue = (self._catalogue(directory, handle, snapshot)
                             if args.get('detail_level', 'compact') == 'full' else None)
                return self._search(directory, units, args, snapshot, position, handle, catalogue)
            finally:
                if slots is not None:
                    slots.release()
        # All reading operations have returned above. Backlinks also accept a
        # declared unavailable target so readers can find its incoming links.
        uid = args["id"]
        unit = units.get(uid)
        if unit is None and uid not in handle.unavailable:
            raise AOMError("not_found", "Unit not found.")
        # Literal mentions exclude YAML metadata; authored relations have their
        # own kind and must not be duplicated solely by frontmatter targets.
        indexed_mentions = self._indexed_literal_mentions(directory, handle, uid)
        links = []
        mention = None if indexed_mentions is not None else re.compile(
            r"(?<![A-Za-z0-9._-])" + re.escape(uid) + r"(?![A-Za-z0-9._-])"
        )
        for source in sorted(units.values(), key=lambda u: u["id"]):
            links.extend(dict(link, citation=self._citation(source, handle, snapshot))
                         for link in source["relations"] if link["target"] == uid)
            if source["id"] == uid:
                continue
            if indexed_mentions is not None:
                excerpt = indexed_mentions.get(source["id"])
                if excerpt is not None:
                    links.append({"source": source["id"], "target": uid,
                                  "citation": self._citation(source, handle, snapshot),
                                  "kind": "literal_mention", "excerpt": excerpt})
            else:
                text = self._text(directory, source)
                found = mention.search(text, prose_start(text))
                if found:
                    links.append({"source": source["id"], "target": uid,
                                  "citation": self._citation(source, handle, snapshot),
                                  "kind": "literal_mention", "excerpt": text[max(0, found.start()-50):found.end()+80]})
        outgoing = [dict(link, citation=self._citation(unit, handle, snapshot)) for link in unit['relations']] if unit else []
        return {"id": uid, "links": links, 'outgoing': outgoing}

    def _indexed_literal_mentions(self, directory, handle, uid):
        """Read precomputed mentions when the verified index provides them; else fall back to canonical files."""
        try:
            self._checked_index(directory, handle)
        except AOMError:
            return None
        connection = sqlite3.connect((directory / "index.sqlite").as_uri() + "?mode=ro", uri=True)
        try:
            connection.execute("PRAGMA query_only=ON")
            rows = connection.execute(
                "SELECT source, excerpt FROM literal_mentions WHERE target = ?", (uid,)
            ).fetchall()
            return dict(rows)
        except sqlite3.OperationalError:
            return None
        finally:
            connection.close()

    def _search(self, directory, units, args, snapshot, position, handle, catalogue):
        query = args["query"]
        publication = args.get("publication")
        values = []
        # Canonical term order also avoids floating-point BM25 summation
        # differences when the same literal AND request is reordered.
        terms = sorted(search_terms(query))
        ranking_values = []
        lookup = handle.lookup
        exact = {} if query in units else lookup.matches(query.strip())
        exact_in_scope = [uid for uid in exact if publication is None or units[uid]["publication"] == publication]
        parent, sep, _ = query.strip().partition(':')
        addressed = sep and parent in units and SECTION_IDENTIFIER.fullmatch(query.strip())
        prefix = sorted(uid for uid in exact_in_scope
                        if ("kind" not in args or units[uid]["kind"] == args["kind"])
                        and ("topic" not in args or args["topic"] in units[uid]["topics"]))
        if addressed or (exact and not terms):
            # A complete section address never falls through to scattered word hits.
            select, ordering = "SELECT u.id FROM units AS u WHERE 0", ""
            match_mode = "exact"
        elif query in units:
            match_mode = "exact"
            if publication is None or units[query]["publication"] == publication:
                select = "SELECT u.id FROM units AS u WHERE u.id = ?"
                values.append(query)
                ordering = " ORDER BY u.id"
            else:
                select, ordering = "SELECT u.id FROM units AS u WHERE 0", ""
        else:
            if not terms:
                if position:
                    _invalid("Invalid continuation position.")
                return self._search_result(directory, handle, args, snapshot, [], None, 0,
                                           counts={"all": 0, "kind": 0, "topic": 0}, match_mode="strict_and")
            match_mode = "strict_and"
            # Never interpret request text as FTS operators, SQL or paths.
            expression = " AND ".join('"' + term.replace('"', '""') + '"' for term in terms)
            select = ("SELECT u.id FROM search_index JOIN units AS u ON u.id = search_index.id "
                      "WHERE search_index MATCH ?")
            values.append(expression)
            if publication is not None:
                select += " AND u.publication = ?"
                values.append(publication)
            if prefix:
                select += " AND u.id NOT IN (SELECT value FROM json_each(?))"
                values.append(json.dumps(prefix))
            # Keep matching/ranking in SQLite before paging. Distinct title
            # coverage remains strongest. A literal adjacent pair then favors
            # connected concepts over scattered mentions, with no kind or ID
            # preference. These extra MATCHes only rank the original AND set.
            # BM25 and ID retain relevance and deterministic tie-breaking.
            ranking = []
            phrase_query = search_phrase_query(terms)
            for expressions in (['title : "' + term + '"' for term in terms],
                                [phrase_query] if phrase_query else []):
                if expressions:
                    coverage = " + ".join(
                        "CASE WHEN search_index.rowid IN (SELECT rowid FROM search_index "
                        "WHERE search_index MATCH ?) THEN 1 ELSE 0 END" for _ in expressions)
                    ranking.append("(" + coverage + ") DESC")
                    ranking_values.extend(expressions)
            bibliographic = _is_bibliographic_query(query, terms)
            bib_order = [] if bibliographic else ["CASE WHEN u.id = 'OM.G08' THEN 1 ELSE 0 END ASC"]
            ordering = " ORDER BY " + ", ".join(
                [*bib_order, *ranking, "bm25(search_index, 0.0, 12.0, 1.0)", "u.id"])
        unfiltered, parameters = select, tuple(values)
        if "kind" in args:
            select += " AND u.kind = ?"
            values.append(args["kind"])
        if "topic" in args:
            select += " AND EXISTS (SELECT 1 FROM json_each(u.topics) WHERE value = ?)"
            values.append(args["topic"])
        limit = args.get("limit", 20)
        counts = None
        can_relax = (not addressed and query not in units and not prefix and bool(terms))
        q_terms = quorum_terms(terms) if can_relax else []
        min_hits = quorum_threshold(len(q_terms)) if q_terms else None

        def _quorum_query():
            or_expr = " OR ".join('"' + t.replace('"', '""') + '"' for t in q_terms)
            hit_exprs = ['"' + t.replace('"', '""') + '"' for t in q_terms]
            hit_sum = " + ".join(
                "CASE WHEN search_index.rowid IN (SELECT rowid FROM search_index "
                "WHERE search_index MATCH ?) THEN 1 ELSE 0 END" for _ in hit_exprs)
            title_exprs = ['title : "' + t.replace('"', '""') + '"' for t in q_terms]
            title_sum = " + ".join(
                "CASE WHEN search_index.rowid IN (SELECT rowid FROM search_index "
                "WHERE search_index MATCH ?) THEN 1 ELSE 0 END" for _ in title_exprs)
            q_unfiltered = (
                "SELECT u.id FROM search_index JOIN units AS u ON u.id = search_index.id "
                "WHERE search_index MATCH ? AND (" + hit_sum + ") >= ?"
            )
            q_params = [or_expr, *hit_exprs, min_hits]
            if publication is not None:
                q_unfiltered += " AND u.publication = ?"
                q_params.append(publication)
            q_select = q_unfiltered
            q_values = list(q_params)
            if "kind" in args:
                q_select += " AND u.kind = ?"
                q_values.append(args["kind"])
            if "topic" in args:
                q_select += " AND EXISTS (SELECT 1 FROM json_each(u.topics) WHERE value = ?)"
                q_values.append(args["topic"])
            q_bib_prefix = "" if _is_bibliographic_query(query, terms) else "CASE WHEN u.id = 'OM.G08' THEN 1 ELSE 0 END ASC, "
            q_ordering = (
                " ORDER BY " + q_bib_prefix + "(" + hit_sum + ") DESC, (" + title_sum + ") DESC, "
                "bm25(search_index, 0.0, 12.0, 1.0), u.id"
            )
            q_rank_vals = [*hit_exprs, *title_exprs]
            return q_unfiltered, tuple(q_params), q_select, q_values, q_ordering, q_rank_vals

        connection = sqlite3.connect((directory / "index.sqlite").as_uri() + "?mode=ro", uri=True)
        try:
            connection.execute("PRAGMA query_only=ON")
            # SQL may still scan/rank matching rows. Only at most limit + 1 IDs
            # cross into Python, and only this page's bodies become snippets.
            ids = prefix[position:position + limit + 1]
            ids.extend(row[0] for row in connection.execute(
                select + ordering + " LIMIT ? OFFSET ?",
                (*values, *ranking_values, limit + 1 - len(ids), max(0, position - len(prefix)))))
            total_matches = position + len(ids)
            if len(ids) > limit:
                total_matches = len(prefix) + connection.execute(
                    "SELECT count(*) FROM (" + select + ")", values).fetchone()[0]
            phase1_empty = (not ids) and (
                position == 0 or connection.execute("SELECT 1 FROM (" + select + ") LIMIT 1", values).fetchone() is None
            )
            phase1_only_bib = (
                (not phase1_empty)
                and can_relax
                and (not _is_bibliographic_query(query, terms))
                and connection.execute("SELECT 1 FROM (" + select + ") WHERE id != 'OM.G08' LIMIT 1", values).fetchone() is None
            )
            if (phase1_empty or phase1_only_bib) and min_hits is not None:
                # Phase 2: Stemmed Quorum BM25 when Phase 1 Strict AND found 0 substantive hits.
                q_unfiltered, q_params, q_select, q_values, q_ordering, q_rank_vals = _quorum_query()
                ids = [row[0] for row in connection.execute(
                    q_select + q_ordering + " LIMIT ? OFFSET ?",
                    (*q_values, *q_rank_vals, limit + 1, position))]
                total_matches = position + len(ids)
                if len(ids) > limit:
                    total_matches = connection.execute(
                        "SELECT count(*) FROM (" + q_select + ")", q_values).fetchone()[0]
                if total_matches > 0:
                    match_mode = "stemmed_quorum"
            elif prefix and total_matches == len(prefix):
                match_mode = "exact"
            if total_matches == 0 and ("kind" in args or "topic" in args):
                # Count possible exits without ranking or opening any extra material.
                # IN merges exact section parents and word hits without double counting.
                def _count_exits(base_sql, base_params):
                    candidates = base_sql + " UNION ALL SELECT value FROM json_each(?)"
                    all_c, kind_c, topic_c = connection.execute(
                        "SELECT count(*), count(CASE WHEN kind = ? THEN 1 END), "
                        "count(CASE WHEN EXISTS (SELECT 1 FROM json_each(topics) WHERE value = ?) THEN 1 END) "
                        "FROM units WHERE id IN (" + candidates + ")",
                        (args.get("kind"), args.get("topic"), *base_params, json.dumps(exact_in_scope))).fetchone()
                    return {"all": all_c, "kind": kind_c, "topic": topic_c}

                counts = _count_exits(unfiltered, parameters)
                if counts["all"] == 0 and min_hits is not None:
                    q_unfiltered, q_params, *_ = _quorum_query()
                    counts = _count_exits(q_unfiltered, q_params)
        finally:
            connection.close()
        if position and not ids:
            _invalid("Invalid continuation position.")
        results = []
        for uid in ids[:limit]:
            unit = units[uid]
            text = self._text(directory, unit)
            if uid in exact:
                first = exact[uid][0]
                snippet = make_snippet(text[first["heading_start"]:first["end"]], [])
            else:
                indexed = search_text(text, uid, handle.manifest['content_identity']['index_rules_version'],
                                      handle.entries[uid]['metadata'])
                snippet = make_snippet(indexed, [] if query in units else terms)
            result = {"id": uid, "kind": unit["kind"], "title": unit["title"],
                      "snippet": snippet, "citation": self._citation(unit, handle, snapshot),
                      'unit': (self._card(unit, handle, snapshot, catalogue)
                               if args.get('detail_level', 'compact') == 'full'
                               else self._summary_card(unit, handle))}
            fit = self._method_fit(unit, handle)
            if fit:
                result['method_fit'] = fit
            if uid in exact:
                matches = [self._section_entry(section, text, unit, handle, snapshot, include_request=True)
                           for section in exact[uid]]
                result["matching_section"] = matches[0]
                if len(matches) > 1:
                    result["other_matching_sections"] = matches[1:]
            elif section := matching_section(text, snippet, parse_sections(text, uid)):
                result['matching_section'] = self._section_entry(section, text, unit, handle, snapshot)
            results.append(result)
        cursor = self._cursor("search", args, snapshot, position + limit) if len(ids) > limit else None
        return self._search_result(directory, handle, args, snapshot, results, cursor, total_matches, counts,
                                   match_mode=match_mode)

    def _section_ids(self, directory, unit):
        return {row["id"] for row in parse_sections(self._text(directory, unit), unit["id"])}

    def _discovery_sections(self, directory, handle, *, publication=None):
        # Verify authored route availability in this admitted immutable edition.
        if publication is not None and publication != "AOM.Library":
            return set()
        sections = set()
        for uid, needs_sections in discovery_sources().items():
            unit = handle.units.get(uid)
            if unit and unit["publication"] == "AOM.Library":
                sections.add(uid)
                if needs_sections:
                    sections.update(self._section_ids(directory, unit))
        return sections

    def _search_result(self, directory, handle, args, snapshot, results, cursor, total_matches, counts=None, *,
                       match_mode="strict_and"):
        data = {"detail_level": args.get("detail_level", "compact"), "match_mode": match_mode,
                "results": results, "next_cursor": cursor, "total_matches": total_matches}
        query = args["query"]
        publication = args.get("publication")
        in_aom_library = (publication is None or publication == "AOM.Library") and "AOM.Library" in handle.publications
        known_item = bool(results) and (query in handle.units or query.strip() in handle.lookup.addresses or
                    query.strip().casefold() == results[0]["title"].casefold())
        exact_heading = bool(results) and "request" in results[0].get("matching_section", {})
        first_lookup = not (known_item or exact_heading or args.get("cursor"))
        # Compute bilingual situation suggestions first so matched suggestions can suppress default empty recovery.
        suggestions = None
        if first_lookup and in_aom_library and _situation_query(args, handle):
            suggestions = situation_suggestions(
                query, snapshot, handle.entries,
                index_path=directory / "index.sqlite",
                topic=args.get("topic"), kind=args.get("kind"),
            )
        situation_matched = bool(suggestions and suggestions["status"] in ("suggested", "clarify"))
        show_questions = first_lookup and work_question_match(query)
        show_directory = first_lookup and (not situation_matched) and (not results or "?" in query or len(query.split()) >= 4)
        has_entry_help = recovery_needed(query, empty=False)
        has_filter_retries = bool((not results) and ("kind" in args or "topic" in args) and counts is not None and counts["all"] > 0)
        needs_recovery = (not known_item) and (has_entry_help or has_filter_retries or ((not results) and (not situation_matched)))
        if show_questions or show_directory or needs_recovery or profile_route(args.get("topic")):
            sections = self._discovery_sections(directory, handle, publication=publication)
            if show_questions:
                cards = work_question_routes(query, sections, snapshot, units=handle.units,
                                            kind=args.get("kind"), topic=args.get("topic"))
                if cards:
                    data["question_routes"] = cards
            if first_lookup and not results and not situation_matched and (entries := situation_entries(sections, snapshot)):
                data["situation_entries"] = entries
            if show_directory and "question_routes" not in data:
                menu = browse_questions(sections, snapshot)
                if menu:
                    data["browse_questions"] = menu
            if needs_recovery:
                data["recovery"] = search_recovery(args, snapshot, empty=not results,
                                                   available_sections=sections, counts=counts)
            context = profile_filter_context(args, snapshot, available_sections=sections, counts=counts)
            if context:
                data["filter_context"] = context
        # Keep the literal result set and cursor completely independent.
        if suggestions and (suggestions["status"] != "no_match" or not results or show_directory):
            data["situation_suggestions"] = suggestions
        return data
