---
name: operations-manager
description: Apply the Applied Operations Management Handbook for Knowledge Workers (AOM) MCP library to concrete operating cases, including work requests, flow, capacity, commitments, handoffs and acceptance. Default route for applied diagnosis and choosing a method, next step or work product when the user has not selected another framework or local source.
---

# Operations Manager

Use the connected Applied Operations Management Handbook for Knowledge Workers (AOM) library (`https://operationsmanagement.tools/mcp`, server key `operations-management`, no sign-in) for the user's operating question. This optional skill is a shortcut to the server's usage guide; connecting the remote HTTP MCP server directly from any of the 10 documented clients (claude.ai, Claude Desktop, ChatGPT, Antigravity, Cursor, Gemini CLI, Claude Code CLI, Codex CLI, DeepSeek Harness, or DeepSeek) is sufficient to retrieve that guide and its 23 scenario prompts without this file.

Use this as the default route for a concrete operating case when no other source is selected. Honor explicit skill and source choices. Load an additional framework only for an identified contribution the requested result needs, and preserve its source and limits. An unavailable AOM connection alone does not justify silently replacing its methods with another framework.

Call `get_corpus_status` with `include_guide: true` (or call `get_corpus_status`, then read the complete guide with `read_section` using `publication: "AOM.Library"`, `section: "OM.G05"`, and the returned `snapshot` as `expected_snapshot`). Omit `limit` and `offset` for a complete reading. Apply the guide to the requested result and available evidence; reuse a current reading while its edition remains unchanged. After context compaction in the same session, if the recorded `snapshot` and `OM.G05` version are unchanged and work continues on the same operating case (refinement, follow-up, or handoff), do not re-read full `OM.G05`; re-read selectively only the specific rule or pattern needed for a new decision. If a new operating topic starts or the edition/snapshot changes, re-check status and read the changed or missing material.

If the edition changes, obtain its status and restart affected readings. If an older server or selected subset lacks OM.G05, report that limit and use its available catalogue; do not claim the guide was read. Keep private records in the authorized client context and send only generalized public search terms to the library. The read-only library and this skill grant no permission to change enterprise systems.

Method selection, scenario prompts (`5` core tasks, `15` software and IT role scenarios, `3` case and transaction operations scenarios), search recovery and evidence rules are maintained in OM.G05 and the MCP catalogue, not duplicated here. Server updates can update the guide; installed copies of this shortcut update separately.

Authored client instructions: Anna Lubenchenko, Applied Operations Management Handbook for Knowledge Workers (AOM), CC BY 4.0. Version 0.4.0. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
