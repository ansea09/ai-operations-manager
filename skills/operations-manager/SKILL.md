---
name: operations-manager
description: Use the AI Operations Manager MCP library to investigate operating flow, capacity, commitments, work requests, handoffs, acceptance and practice changes. Select and apply the relevant full methods to the user's supplied evidence.
---

# Operations Manager

Use the connected AI Operations Manager library for the user's operating question. This optional skill is a shortcut to the server's usage guide; connecting the MCP server by URL is sufficient to retrieve that guide without this file.

Call `get_corpus_status`, then read the complete guide with `read_section` using `publication: "AOM.Library"`, `section: "OM.G05"` and the returned `snapshot` as `expected_snapshot`. Omit `limit` and `offset` for a complete reading. Apply the guide to the requested result and available evidence; reuse a current reading while its edition and context remain available.

If the edition changes, obtain its status and restart affected readings. If an older server or selected subset lacks OM.G05, report that limit and use its available catalogue; do not claim the guide was read. Keep private records in the authorized client context and send only generalized public search terms to the library. The read-only library and this skill grant no permission to change enterprise systems.

Method selection, search recovery and evidence rules are maintained in OM.G05, not duplicated here. Server updates can update the guide; installed copies of this shortcut update separately.

Authored client instructions: Anna Lubenchenko, AI Operations Manager, CC BY 4.0. Version 0.2.0. Source: https://github.com/ansea09/ai-operations-manager. License: https://creativecommons.org/licenses/by/4.0/.
