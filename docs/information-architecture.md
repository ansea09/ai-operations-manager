# Finding and connecting operations methods

Software Operations navigation · 3 December 2026

## Purpose and readers

The library helps a person or assistant move from an operating question to an applicable contribution: an explanation, a comparison, a qualified request, a next step or a work product that someone can use. A reader may know a method's name, recognize a recurring situation or only know the result that is missing. The information architecture supports these different starting points while retaining one canonical text for each material.

Operations managers use the subject overview and question routes to select a useful contribution. Readers checking a distinction can open the concept index and the supplying method. MCP clients can discover the same cards, topic values, section addresses and relations. Contributors maintain the authored texts and their explicit metadata; the builder derives the catalogue and search representation from those sources.

## Software decisions within one domain

The Software Operations link on the homepage and in the catalogue opens `/software-operations`. The MCP catalogue preserves the full G09 request and adds an optional `overview` request. A complete standalone read of that overview offers `data.decision_entries` during discovery. Each entry includes a question, the recipient’s result, the kind of material and a compact reading request at the same snapshot. The website uses the same entries. The older topic filter still selects G09 only. Full guides, their section addresses and shared methods keep their identities. The 0.10 and 0.11 reading rules below describe those historical editions.

The homepage card ends with a direct link to the complete Software Operations guide (G09) below the audience description. The Software Operations page and catalogue list two optional readings. [Project Organizations](../corpus/en/overview/software-project-organizations.md) covers a proposed or existing commitment. [Product Organizations](../corpus/en/overview/software-product-organizations.md) covers a product investment and the work of enabling product teams. An integration can call for both a customer delivery and a separate decision to invest for a segment. Ordinary software service questions can use G09 directly. In an MCP edition where a child guide is present, its catalogue entry under the software profile carries the full reading request pinned to that snapshot.

To check selection, give fresh clients the same proposed integration twice, varying only the department name. Their decisions should agree. Change only the evidence of an accepted delivery date and check that the agent protects the commitment and names the recipient of any change request. In a hybrid case also ask for the wider investment decision. For enablement, compare time to first draft with time until engineering can use the document and include the reviewer's workload.

## One publication, several ways to enter

`AOM.Library` remains the publication. Its 59 readable materials comprise 22 patterns, 13 causal models, 18 guides, four cases and two trade-off accounts. The [edition concordance](trials/second-prerelease-patterns.md) maps the 20 retained methods to their numbers in the review edition. Numbered release histories below use their own editions.

| Entry | Contribution |
| --- | --- |
| [OM.G06: Purpose and Architecture](../corpus/en/overview/operations-management-purpose-and-architecture.md) | Explains the work of the operations manager and how results, commitments, flow, resources, trade-offs and development fit together. |
| [OM.G04: Compose Patterns through Receiving Results](../corpus/en/overview/compose-patterns-through-receiving-results.md) | Connects a working question to conditional candidates, the result needed next and a sufficient stopping point. |
| [OM.G09: Software Operations](../corpus/en/overview/software-operations.md) | Offers a short decision overview and direct access to software sections after OM.G05. |
| [OM.G10: Manufacturing Operations](../corpus/en/overview/manufacturing-operations.md) | Connects a plant decision about release, buffers, shared capacity or a delivery promise to the method it needs. |
| [OM.G11: Marketplace Fulfillment and Pickup Networks](../corpus/en/overview/marketplace-fulfillment.md) | Follows the marketplace service promise across seller handover, fulfillment and distribution nodes, transport, pickup, customer collection and returns. |
| [OM.G12: Maintenance & Field Service Operations](../corpus/en/overview/maintenance-field-service-operations.md) | Connects the physical asset's required function to a feasible diagnosis, visit, intervention and verification of restoration. |
| [OM.G07: Operations Concepts and Distinctions](../corpus/en/concepts/operations-concepts-and-distinctions.md) | Locates definitions and distinctions whose interpretation can change an operating decision. |
| [OM.G08: Public Sources and Attribution](../corpus/bibliography.md) | Resolves source identifiers to their public bibliographic or attribution entries. |
| [OM.G05: Using AI Operations Manager](../corpus/en/overview/using-ai-operations-manager.md) | Explains usage scenarios, operating profiles, framing, method conditions and receiving results. |
| [OM.G17: MCP Retrieval, Recovery and FPF Reference](../corpus/en/overview/mcp-retrieval-and-fpf-reference.md) | Supplies detailed MCP startup, catalogue and section navigation, bounded batch reading, search recovery and FPF Tools routing. |

A topic is independent of a material's kind. The authored topic vocabulary is `work-requests`, `flow-capacity`, `commitments-forecasting`, `handoffs-acceptance`, `practice-capability`, `service-portfolio`, `library-use`, `software-operations`, `manufacturing-operations`, `marketplace-fulfillment` and `maintenance-field-service`. Each domain topic locates its guide. Follow its links to full methods across topics. A unit can contribute to several topics. The catalogue reports the values and counts available in the selected edition, so clients can discover filters without guessing them.

Question routes are conditional. An old task can be waiting in an accepted queue, lack an accepted recipient, have a changed commitment or have an unreliable record. Those situations require different contributions. A sufficient existing result can finish the inquiry. The route does not infer a diagnosis from a matching title or impose a universal sequence of patterns.

## Maintenance and field service entry

G12 serves decisions about maintaining or restoring the required function of a physical asset. The profile is reachable from server initialization, G05, the home page, the catalogue and search recovery. The `maintenance-field-service` topic locates this guide; it does not restrict applicable general methods to one industry. A profile-filtered search offers the pinned G12 reading and a repeat of the same query without that topic. A deployment of dispatch software remains a G09 decision, while the production quantity affected by equipment downtime may also require G10.

Authored entry phrases such as “field service”, “technician visit” and “preventive maintenance” offer optional short English searches. The original query and literal hits remain unchanged. The entry's boundary warns that a free technician, a completed visit or a closed work order does not establish restoration. Regression checks cover profile discovery and full reading, missing-profile behavior, conditional recovery, and retention of the software and production boundaries.

G12 v0.2.0 adds a restoration-flow route through P15 and P05, with M03 for shared downstream demand and M13 for reporting or incentive hypotheses. Its examples retain the distinction between an independently accepted component and a required system function, a repair estimate and a whole outage, future supply and an operation-ready kit, and a fast exchange and replenishment of the serviceable pool. Selected *Built to Fail* passages supply the source contribution recorded in G08. The same profile ID, topic and server entry remain usable.

## Marketplace fulfillment in 0.18.0

G11 serves operators of a logistics network. A reader deciding whether a pickup promise can be kept can trace the parcel beyond the warehouse to its receiving point. A reader serving a production line starts with G10. The retired `plant-warehouse-operations` catalogue filter points to manufacturing. Search preserves the submitted filter and offers the G10 guide and an explicit retry without the filter. The current catalogue lists four active profiles.

## Starting with a situation in 0.17.0

The two situation entries address what a reader knows on arrival. One begins with an observed episode. The other preserves a suggested change while checking the decision it would support. Both lead to the same canonical methods for grounding a request and preparing a next step. A mixed account can use both kinds of information. A direct lookup or an already sufficient agreement can proceed immediately.

The site offers the entries beside discovery and after a zero-hit search. The MCP catalogue and empty-search result supply equivalent, snapshot-pinned reading requests under `situation_entries` when the selected edition contains the sections. These publication-wide choices are independent of the query and active filters. Literal hit counts, working-question suggestions and direct material retrieval retain their separate meanings. The opening guide tells a URL-only assistant how to use the entries in conversation.

Readers who want to describe a problem before choosing a solution can also find the [framing question](../corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:frame-the-problem) in search and the working-question directory. It opens inside the observation entry. The first usable result is a problem statement the user can correct in their own words.

## Deciding whether an approval needs a reminder

The approval question in search has a direct link to the waiting decision before its method choices. MCP clients can follow the optional `data.question_routes[].decision_guide.request` at the returned snapshot. The short approval page also explains the three possible actions. Confirm responsibility if receipt is unclear, keep the agreement while its conditions hold and the next action is still ahead, or check whether a due action has already happened and follow up if it remains outstanding. P15 helps reconcile an unresolved handoff. P06 applies when the team also needs to explain a delay.

### Choosing a method in search

Each pattern hit in the current edition shows when to consider the method and what its recipient can do with the resulting work product. For example, P15 fits a handoff whose next responsible step cannot be established. Its handoff account tells the teams who has the next action for that version, or records what they still need to find out. They can stop once the handoff is accounted for and there is no gap in the work account. If the reconciliation uncovers consequential work missing from that account, P14 helps the planner account for it.

In compact and full MCP search results, `method_fit.when` carries the pattern's authored applicability and `method_fit.work_product` carries its authored `receiving_result`. Compare the conditions with the facts of the case, then open the method that supplies the needed result. The citation identifies the method and edition. A search match alone supplies no case evidence.

When a pattern has exactly one authored `continues_with` relation and the target is available in the same publication, `method_fit.continuation` supplies the target, condition, result passed on, and reuse or stopping rule. The site places that branch in an expandable detail below the work product. If the pattern offers several onward choices, open the method to compare all the relations. Guides, other material kinds and older patterns without an authored receiving result retain their ordinary search cards.

The choice of what to show draws on two FPF methods. E.11.PUR asks whether the candidate fits the decision and whether an existing result already suffices. OPS.17 asks what a team actually receives when it adopts a method under its local conditions. The applicability and handoff wording shown in search comes from the AOM pattern in the selected edition. [FPF E.11.PUR](https://fpf.tools/E.11.PUR) · [FPF OPS.17](https://fpf.tools/OPS.17)

## Problem descriptions and causal explanations in 0.23.0

A reader can enter G04 through an observed problem. The busy-team, urgent-work and repeat-contact questions each identify the receiving result, competing mechanisms, a distinguishing observation and a conditional next use. M02 explains readiness, variation and waiting. M06 explains displacement and the recovery of commitments. Repeat contact draws on M05, P02 and P16. Each explanation can serve more than one problem or profile. A known fact can settle a local decision while the cause of a recurring loss remains open.

The existing working-question contract delivers these cards on the website and through MCP. The dictionary matches combined clues in the reader’s wording. A matched card carries a pinned section and optional full reads. Readers can also browse the full directory of working questions. A literal hit count describes that search, and an offered route is a choice the reader can inspect. The compact material catalogue and the five detailed routes for related handoff and task questions retain their original purposes.

## Finding a method from a working question in 0.16.0

A manager can enter the library with an ID, a decision to make, or a saved citation. Exact identifiers and titles lead to materials in the selected edition. A short description of a decision can also surface an authored question with conditional methods and the product each method supplies. Read its distinguishing check before selecting the full method. The first routes cover delivery promises, unaccounted work, the purpose of a request and waiting for approval. The release vocabulary is version 1.3.0. The four cards can appear alongside literal matches or after a search with zero matches.

Readers who get no literal hits, enter a longer question without a recognized decision, or reach the execution limit can browse the same working questions explicitly. The directory uses the selected edition and is labeled as a manual choice across the publication. Retrieval evaluation counts a direct route and a manual choice separately.

The catalogue offers operating profiles as separate starting points. Subject and kind counts describe the publication. Search reports the number of literal matches after applying its query and filters. Existing requests carrying the software profile topic still receive an explanation and a repeat search that removes that filter.

An edition-pinned web citation whose snapshot is no longer active keeps its edition warning. Where the current public library permits discovery and reading, the reader offers an explicit link to the current material and preserves the selected section or range when available.

## Choosing a material by situation

On the first page of a free search, the website and MCP can offer up to three distinct materials across any admitted kind (`pattern`, `model`, `guide`, `case`, `tradeoff`). For example, a question about completed work omitted from a report can lead to OM.P14. If work was handed over and responsibility is unclear, OM.P15 may be appropriate. A request described only as stuck needs a question about acceptance and timing before either a delay or missing responsibility can be inferred.

In MCP, `data.situation_suggestions` is separate from `results`, `total_matches`, `next_cursor` and the existing navigation aids. Each candidate carries an explicit `kind`, `unit`, `title`, `when`, optional `work_product` and pinned `request` (`read_section`). Read its `status` as follows.

- `suggested` offers one to three ranked candidates. Check each candidate's `kind` and `when` against the case and open its pinned `request`.
- `clarify` supplies a curated `question` for a real diagnostic fork, with zero to three candidates. If the answer is already known, use it.
- `no_match` says that the wording and filters did not establish a candidate. A general directory entry is still available for manual exploration where supported.

Exact material IDs, titles, section references and continuation pages bypass the selector. Material-type (`kind`) and topic filters restrict eligible candidates. Literal hit counts and order are unchanged. A short literal search with matches may omit the block. The selector does not change the submitted query or imply a diagnosis.

The [situation vocabulary](../corpus/en/contracts/pattern-situations.json) contains English and Russian situation terms, curated rules and short prompts for all admitted units, pre-indexed into `index.sqlite` with `fit_sha256` verification against canonical metadata. Working questions, directory entries and literal hits are independent navigation aids. None of them by itself qualifies a material for this block. The language of the prompts follows the query. Every material title and application condition comes directly from the admitted English metadata, even for a Russian query.

The matcher returns ordered IDs and an optional clarification. The shared response code resolves IDs within the filtered edition and supplies their source text and pinned read requests. No model or external translation service runs during search. Before reusing a rule after a pattern changes, review its clues against the title, intended use, applicability and receiving result. The digest of those four fields binds the rule to the reviewed meaning. Tests cover every published pattern, ambiguous questions, exclusions and direct reads through both interfaces.

Multilingual semantic retrieval is a separate future change. It can use the same boundary between selecting IDs and resolving the source. A query in one language can lead to a source in another without creating translated copies of patterns or situation descriptions. Evaluate new matchers on fresh paraphrases and unrelated questions separately for each query language.

## Starting with a working question

The introduction page and the MCP startup guide offer the same three starting points in order. Readers can plan personal or team work, answer a question about work in progress, or prepare a case review. Each choice opens its section in OM.G05. An assistant can go straight to a task the user has already described.

An empty search can still surface a working question. When someone asks who takes over after work is sent, the receipt and the agreed review time determine the next action. The general handoff question opens that choice directly. A question explicitly about approval keeps its own entry and links to the same choice. On the website the literal result count and the suggested working question appear separately.

On `/connect`, **Try a working question** gives a newly connected reader a prompt about an open request and the average time for completed requests. **See the worked example** opens the case in the active edition when it is available.

## Canonical texts and derived views

Each source body is selected explicitly and bound to an immutable snapshot by its exact bytes and metadata. Compact cards use the admitted identity, `intended_use`, `applicability`, `topics` and counts of sources and authored relations. Detailed cards for a selected unit supply the source references, resolved citations and complete typed relations. They support discovery; full text supplies the method and its conditions. Search continues to use literal English AND matching and returns source excerpts rather than generated summaries. A matching-section locator is supplied only when the excerpt can be located in an explicitly addressed source section.

The source bibliography has one canonical body at `corpus/bibliography.md`. The selection admits that exact public path as OM.G08 and continues to bind it as a licensing/attribution asset. This exception does not admit arbitrary files outside `corpus/en`. The website and MCP expose the same bibliography; no second prose copy is maintained.

Source references with public URLs retain those destinations. A `source:ID` can be resolved to its explicit `OM.G08:ID` entry. A subset without the bibliography preserves the unresolved reference and its access limit. It does not substitute a different source or invent an entry.

## Addresses and reading boundaries

For earlier pattern numbers, resolve the citation in its original snapshot. The edition concordance identifies the corresponding current method. Authored anchors immediately before Markdown headings give important sections stable addresses of the form `OM.P02:section-name`. The address is written in the source; moving a section or changing its heading does not require renaming it. Contributors preserve existing anchors or provide a deliberate alias when an address still refers to the same contribution.

**Share current material** gives the reader a link such as `/unit/OM.C02`. It opens the case in the edition available for discovery when the recipient follows the link. A link with only the material ID follows that ID across discoverable publications, even if the material moves. Share links generated for materials outside `AOM.Library` include their publication ID. **Cite this edition** gives the reader a citation with the material title, ID, unit version, publication and a link pinned to the displayed snapshot. Both actions preserve the section or range being read. Public installations use their configured public origin for these links, including when accessed through a hostname alias.

After an edition change, an older citation opens the edition-change page. It can offer the archived source when available and permitted, or a separate link to the current material. A current link opens the current text directly. Known pinned materials can still be read and cited when the operator withdraws the edition from discovery.

`read_pattern` accepts pattern IDs. If a client supplies the ID of an available case such as `OM.C02` or a model such as `OM.M05`, the error names the material's kind and publication. Execute `error.next_request` by calling its `tool` (`read_section`) with its `arguments`. The call selects the same unit and snapshot and carries over any explicit offset, limit or detail level. This recovery also works for guides and tradeoffs. An unknown ID returns `not_found`. A declared but unavailable unit returns `unavailable`. If the edition has changed, `snapshot_mismatch` takes precedence.

`get_table_of_contents` without a unit returns compact catalogue cards and topic/kind facets (`detail_level: compact`). Each card retains its canonical `source_path`; its `relation_count` and `source_count` describe omitted records, not missing evidence. Supplying `unit` returns the full card and addressable sections of that material (`detail_level: full`). This avoids expanding all relationships and bibliography entries before a reader chooses a candidate. `read_section` accepts the full unit ID or a discovered section ID. Its optional `through` endpoint includes the ending section and its children and must belong to the same unit. A reversed or cross-unit range is rejected. A missing address is not silently redirected to a similarly named heading.

Selected text is an exact substring of the canonical body. The original `content_sha256` identifies the whole unit; `selection_sha256` identifies the selected text. The source range and citation identify its position. `offset` and `next_offset` count Unicode characters relative to the selected text. `source_range.start_character` and `source_range.end_character` locate that selection in the complete canonical unit, using zero-based, end-exclusive positions. A fragment response also identifies the full unit, intended use and applicability. These locators help recover necessary conditions; they do not establish that every fragment can be applied independently.

The website provides safe links to unit and section readings, the source catalogue and connected materials. Canonical Markdown is rendered as readable headings, tables, lists and links. An expandable View source panel retains its exact text, including source metadata; MCP full reads remain byte-for-byte canonical. Embedded HTML is escaped, images are inert text, and unsafe links are not executable. Only verified local unit/section destinations become snapshot-pinned routes. HTTP citations name the configured public origin and selected snapshot rather than trusting a forwarded hostname.

## Relations describe different contributions

The relation vocabulary distinguishes explanation, examples, boundaries, hypothesis checks, use of a model, required results, continuations and alternatives. Operational edges retain their condition, supplied result and reuse or stopping rule. `requires_result` points from the consuming method to the supplier. `continues_with` points toward a possible next receiving operation. Neither is an unconditional schedule.

Selected-unit cards, full-detail search results and full readings expose outgoing authored relations. Compact search cards report their count and provide a path to the selected material. Backlinks retain incoming authored relations separately from literal mentions and provide outgoing navigation as well. A literal occurrence of an ID is not evidence of a prerequisite. A group of catalogue entries is not a composed method merely because the entries share a topic.

## Compatibility and verification

The seven MCP operations and existing required arguments are retained. The default publication catalogue now omits detailed relations, source references and nested citations. Clients using those fields must request the selected `unit`; no new request argument is required. Compact card identity, purpose, applicability and topics remain available, as do source and relation counts. Single-material readings (`read_pattern` and `read_section`) default to compact metadata with a `metadata_request` while preserving canonical text; pass `detail_level: "full"` when expanded unit metadata is needed. Search defaults to compact cards and accepts an optional `publication` filter; clients that need the former detailed search shape pass `detail_level: "full"`. Every search response reports its detail level. Pagination binds the chosen level with the query, publication, filters and snapshot; restart a search when changing them. Old full-unit reads preserve their bytes, hashes and continuation semantics. The runtime continues to read archived snapshots; old sources without authored topics retain their recorded topic metadata, and material without explicit anchors remains readable as a whole. New source preparation uses authored topics rather than assigning every unit the same label.

The verification protects the following results:

- Every selected full body reads exactly, including after a snapshot switch and rollback.
- Topic filtering narrows the intended set before pagination; type and topic remain independent.
- Cards agree with admitted metadata, and section locators resolve to canonical text without losing their parent unit or edition.
- Section ranges preserve nested headings, Unicode, continuation boundaries and source hashes; malformed, missing, cross-unit and stale requests fail explicitly.
- Every local source identifier in the published selection resolves through the bibliography. Source URLs and authored relation conditions remain recoverable.
- Human navigation uses the same snapshot as MCP, escapes source text and does not convert external or malformed links into trusted local routes.
- Operating questions can enter through G04, follow a candidate to its full method and preserve the stated result, recipient and stop/reuse condition. A sufficient request or accepted queue must not be turned into a compulsory investigation.

Tests for the access arrangement inspect these contributions directly. They retain the original operating question and distinguish retrieval, reading, navigation and an applied conclusion. The release checks cover the complete selected corpus and the new navigation contracts. The observed results are recorded below.

## Search and recovery in 0.11.0

The release keeps the literal AND candidate rule and changes the order within the eligible set. Results rank first by the number of distinct query terms matched in the title, then by whether any pair of distinct query terms occurs adjacently in either order, then by BM25 and unit ID. The adjacency signal is a yes/no tie-breaker; it does not count phrases, require the submitted word order or add candidates. Compact and full search use the same order. These lexical signals do not establish semantic relevance or make the first result an applicable method. The reader still checks the full method's question and conditions.

Search execution accepts at most 512 Unicode characters and 32 raw word occurrences. The word counter uses sequences of Unicode alphanumeric characters, excludes underscores and counts repeated words before deduplication or SQLite tokenization. The separate intake ceiling is 4,096 characters. An otherwise valid, admitted request within that ceiling but over an execution limit returns `status: "error"`, `error.code: "invalid_argument"` and the actual top-level snapshot. `error.details` supplies the limits, received character and term counts, `reason: "query_limit_exceeded"` and `search_executed: false`. `error.recovery` retains the original query and active filters with `effective_query: null`, and offers explicit shorter queries or available question routes pinned to that snapshot. The server neither truncates the query nor runs a suggested request. Input above the intake ceiling receives the bounded generic validation error rather than an expanded recovery response.

A successful search using a domain profile topic includes `data.filter_context`, even when results are nonempty and no entry wording matches. The topic locates G09, G10 or G11. Each points to the applicable methods across operating topics. The context offers the available guide route and a `retry_without_profile_filter` request. That retry preserves the submitted query and kind, effective detail level and limit, and current snapshot; it drops the profile topic and cursor so the changed search starts at its first page. An execution-limit error can include `error.filter_context` and the available guide route, but it offers no repeat of the invalid query with the topic removed.

The entry vocabulary is version 1.2.0 with seven groups and routes to the available domain guides. The new `missing-task-description` and `completion-evidence` groups supply bounded wording choices beside matching empty or nonempty queries. An absent description does not establish unreadiness when an accepted specification supplies the needed context; completed child tasks do not establish acceptance of the parent result. The vocabulary retains those boundaries and source sections. Its version and digest identify the serving resource separately from a corpus snapshot. Neither vocabulary help nor profile context changes the original query automatically.

G05 now explains these search contracts. The release retains the seven tools, complete G05/G09 reading requirements, optional client skill, canonical method conditions, attribution, relations and snapshot/rollback semantics.

Acceptance for 0.11.0 is planned to check the following before a verification result is recorded:

- Literal eligibility remains unchanged while title coverage, pair adjacency, BM25 and ID determine the documented order; query-word reversal and compact/full pagination preserve the intended equivalence.
- Execution-limit boundaries cover Unicode characters, repeated terms and underscores; rejected queries execute no search and return valid, bounded recovery or the generic intake error as appropriate.
- Profile context appears on empty and nonempty filtered searches; its explicit retry preserves the other choices, drops the cursor and topic, and is absent for a rejected query.
- New vocabulary examples and their boundary cases preserve the original query, route only to available sections and offer help without selecting a method or making a diagnosis.
- The complete selected corpus still reads exactly after build, activation, rollback and reactivation; source, schema, contract and runtime checks cover the integrated release.

The acceptance criteria above apply to 0.11.0. Each verification record below identifies the release it covers.

## Reading and discovery in 0.10.0

The human reader opens formatted source prose by default. Unit and section readings keep a route back to the complete method, its source text, catalogue and selected snapshot. Contextual links display the contribution title with its ID; attribution links display the source title and keep its identifier available. The publication entry offers direct links to the existing operating-question section in G04 and method-choice section in G09. These routes use the canonical question tables rather than another authored copy.

Software Operations is labelled as a profile. Its locator continues to select G09; it does not assert that every applicable method has the `software-operations` topic. Readers follow the profile into methods across the existing operating topics.

Search returns compact cards by default and detailed cards on explicit request. A successful empty search retains the original query and active filters and offers bounded, explicit recovery requests. Known entry wording can also provide help beside nonempty results. No suggestion is silently executed, no synonym is added to the actual AND query, and an empty result is not evidence that an operating cause or method is absent.

The five-entry English vocabulary lives in `corpus/en/contracts/search-entry-terms.json`. Each entry records its definition, candidate query wording, boundary, source sections and examples. Changes require checking the examples and the source routes. Its version and SHA-256 identify a serving-release resource, distinct from the immutable corpus snapshot. Suggested question routes are checked against the actual selected snapshot before they are returned. A snapshot lacking those guides receives no fabricated addresses.

The nearest increment preserves the seven tools, required full G05/G09 reading, canonical method conditions, source attribution, explicit relation direction and snapshot/rollback semantics. It adds no model runtime or semantic retrieval. Its acceptance checks cover the exact full corpus, rendered navigation, active-content rejection, compact/full equivalence, optional recovery and a URL-only applied trial. The release evidence records which checks ran and their limits.

## Technical acceptance of 0.10.0

The integrated release preserves the full Software Operations profile from 0.9.3. All 277 local tests pass, including HTTP/stdio operation without a skills directory, safe rendered reading, optional recovery schema and actual search from a restored release archive. The contract checks retain seven operations and 29 historical exchanges; relation checks cover 38 units, 121 edges and eight kinds.

All 38 complete bodies matched the canonical bytes on the 0.9.3 snapshot, the new snapshot, rollback and reactivation. Stale pinned requests were rejected after each switch. The candidate snapshot is `2bb15b03d6f9304c228ead4cfeb6ab5dacfff8a4fb388176db2f74adcec57bb6`.

On that same snapshot, `work request` with a limit of three returns the same IDs and excerpts in compact and full modes. The complete structured compact response is 7,009 UTF-8 bytes versus 24,673 bytes in full mode, a 71.59% reduction. This is one serialized response comparison, not a token measurement or a population estimate of retrieval quality. Selected regression probes also verify an unchanged empty literal query, explicit removal of a restrictive profile/type filter, and optional help beside nonempty wording matches.

Review corrected an unknown-fragment fallback that could open a different passage. Integration testing also caught repeated wording in the usage guide that displaced the specialized question guide; revising that wording restored the established retrieval check without changing ranking rules. Hosted acceptance and the observed application of methods are recorded separately from these local delivery checks.

## Verification of the compact 0.8.0 catalogue

On the same 0.7.0 snapshot and public origin, the complete structured catalogue decreased from 290,820 to 26,269 bytes in compact UTF-8 JSON, a 90.97% reduction. All 37 card identities, purposes, applicability statements, topics and facet counts matched. Requesting each selected unit returned the exact former detailed card, including authored relation conditions and resolved sources. These are serialized bytes, not model tokens or a claim about model costs.

The full local suite passed 253 tests. An additional assertion checks that a search result retains the same detailed card as a selected-unit request; all 11 navigation tests passed after that assertion. The source check still resolves all source identifiers, and hosting tests preserve authored relative links, sections and attribution. No dependency was added.

The new runtime read all 37 bodies exactly on the previous edition, the new edition, rollback and reactivation. Requests pinned to the preceding snapshot were rejected after promotion. The new content snapshot is `09942bd5c7f71f8ce202f9e6e8038fa318b0f88b3b7ce18d4c6c62293c7312ff`; G05 now explains compact discovery and selected-unit detail. This verifies the changed delivery contract; deployment and an observed client application are separate checks.

## Verification of the preceding 0.7.0 release

The full local suite passed 253 tests. The relation check covered 37 units, 116 authored edges and eight relation kinds; the contract examples covered seven operations and 29 exchanges. The public package contains 124 explicitly selected, hashed and licensed files. No dependency was added.

Additional corpus checks read all 37 bodies byte for byte, resolved all 365 authored section addresses to their canonical character positions and verified all 34 authored source identifiers against OM.G08. Sixteen admitted references use `source:ID` locators; the remaining source references retain public URLs. Public-origin catalogue, section catalogue, ranged read, search and backlinks responses pass the application schema. Topic filtering was checked before pagination and independently of material kind.

A migration rehearsal used the preceding public corpus and the new corpus: 34 old bodies → 37 new bodies → rollback to 34 old bodies → 37 new bodies again. Every complete body matched its source at each step; a request for the previous snapshot was rejected after each switch. The snapshots were `0287b5fe12af907873be1c44931589cdbc10c063e68e0b77c6700f11ba18037b` and `8f23a0dc4b6602069b644db9d6e4ee703a2f7cce484dc6f7e78665da3dd50f61`.

Integration testing found and corrected three classes of defect: incomplete response-schema extensions, missing runtime modules in recovery archives, and a new catalogue dependency that prevented an otherwise permitted direct read. The resulting regressions check full source recovery, archive module closure, discovery withdrawal and complete withdrawal separately.

An editorial review followed six constructed questions from G04 to their complete supplying methods. It checked the following receiving results and boundaries:

| Question | Main contribution | Product and stopping condition |
| --- | --- | --- |
| The request already specifies an adequate next action | P13; P14 only if method choice remains open | Reuse the sufficient request and known procedure; no compulsory new business case or investigation. |
| No personal acknowledgement, but an established service queue owns the continuation | P12 | Reconciled responsibility under the actual queue rule; no unsupported lost-work claim. |
| Two checks need four exclusive hours within three available hours | M03 and P05 | A demonstrated infeasibility under the stated windows; P06 only for a resulting promise decision. |
| The forecast moved while the accepted date did not | P06 | The forecast, retained commitment, feasible alternatives and the decision belonging to the actual authority. |
| A developer-tool repair is invisible but already included in the feature estimate | P11 | A visible contribution linked to the existing load account, without adding the same hours twice. |
| One adverse observation does not distinguish a causal explanation | P18, with G03/P02 where measurement is unresolved | A bounded interpretation and justified response or continued observation; independently warranted protective action remains available. |

This was an editorial route review. It verifies that the navigation preserves the methods' supplied conditions and useful stopping points. Retrieval and exact reading are checked separately by the executable tests.

## Design grounds

This design follows the distinction between publication assembly and semantic relationships in [FPF Library Reference:6](https://fpf.tools/Library.Reference:6), the connection between publications and whole-language explanations in [Reference:11](https://fpf.tools/Library.Reference:11), complementary discovery in [KCAE.INDEX](https://fpf.tools/KCAE.INDEX), sufficient source delivery in [KCAE.DELIVER](https://fpf.tools/KCAE.DELIVER) and useful-result evaluation in [KCAE.EVAL](https://fpf.tools/KCAE.EVAL). The compared FPF edition is source commit `9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf`, served as snapshot `20261126T210836Z-2911a9cddef818df`.

These grounds do not require another Suite, embeddings or duplicate publications. The implementation uses the distinctions needed by this operations library while retaining its own model, pattern, guide, case and trade-off forms.

© 2026 Anna Lubenchenko. [CC BY 4.0](../LICENSES/CC-BY-4.0.txt).

## Scheduled and walk-in service profile

G15 adds the `scheduled-walk-in-service` profile topic for decisions requiring customer and provider participation in a usable time window. It distinguishes the service case, booking, arrival, readiness, operation and promised result. Its entry routes lead to P07/P08/P09/P10/P15/P04 and the shared-capacity account, preserving existing method IDs and the other profiles. G04, G05, the reader, bootstrap guidance and search recovery point to the same canonical guide.

This topic locates G15; it does not claim that every applicable method has that tag. Profile-filter context offers the complete guide and an explicit query retry without the topic. The entry dictionary adds bounded English and Russian appointment/walk-in wording; suggestions never rewrite or execute the query. Generic service wording and asset-restoration questions retain their other routes.

Acceptance checks cover inclusion in the explicit selection, full exact reading, source and relation resolution, direct and recovered discovery, profile-filter recovery with preserved query parameters, missing-profile behavior and rendered guide links. Source review and constructed decision pairs separately check feasible and conflicting walk-ins, joint calendars, released versus merely unattended bookings, diagnostic readiness, downstream delivery and preservation of customer waiting. These checks establish the stated candidate behavior; they are not a report of a production deployment or field outcomes.

## Case and transaction profile

G16 adds the `case-transaction` locator for administrative requests, access, expense claims, claim dispositions and account corrections. Its receiving result connects sufficient evidence, an authorized decision, executed effects and a usable outcome. It does not select every work item called a case or every technical database transaction. A case-review conversation remains a general usage scenario.

G04, G05, startup instructions, the catalogue, profile reader and connection page lead to the same canonical guide. Bounded English and Russian entry phrases can offer G16 beside literal search results or after an empty result; they do not change the query or decide the method. The profile filter offers a pinned complete guide and a retry without that filter so shared methods remain reachable. An unavailable G16 produces no fabricated reading address. Source attribution and detailed relations remain available on demand.

## Handbook onboarding, 35 scenarios, and 10 AI clients in 0.33.0

The public reader presents the **Applied Operations Management Handbook (AOM)** with the canonical publication identifier `AOM.Library`. MCP reports `AOM Handbook` as both the server name and title. Its 57 published materials are organized for human readers into 53 practitioner chapters and 4 internal AI routing specifications (`OM.G04`, `OM.G05`, `OM.G08`, `OM.G17`).

Onboarding exposes **35 zero-text scenarios** with triple parity across the website, MCP `prompts/list`, and `get_table_of_contents` (`data.scenarios`):
- `5` core tasks (`kind: "core"`),
- `15` software and IT role scenarios (`kind: "role"`), also isolated on `/software-operations`, and
- `15` non-IT industry scenarios (`kind: "industry"`) across Manufacturing (`OM.G10`), Marketplace Fulfillment & Pickup (`OM.G11`), Maintenance & Field Service (`OM.G12`), Scheduled & Walk-in Service (`OM.G15`), and Case & Transaction Operations (`OM.G16`).

`/connect` provides native remote HTTP MCP setup tabs (no sign-in, no local npm bridge, server key `aom-handbook` in new examples) for **10 AI clients**: `claude.ai`, `Claude Desktop`, `ChatGPT`, `Antigravity`, `Cursor`, `Gemini CLI`, `Claude Code CLI`, `Codex CLI`, `DeepSeek Harness`, and `DeepSeek`.

## English-only web surface, SEO, and print clarity in 0.33.1

The public web surface (`HTML`, `CSS`, `/search`, and the `35` visible web prompt templates) is strictly English-only (`0` Cyrillic UI strings or `lang="ru"` branches) while the MCP `search` tool retains its bilingual English/Russian situation dictionary for local AI chats. Pages expose canonical URLs, `OpenGraph` / `Twitter` metadata with `/assets/og-card.png`, `JSON-LD` (`WebSite` and `TechArticle`), `/robots.txt` (`Disallow: /search`), and `/sitemap.xml` (indexing the 53 practitioner chapters, 35 scenarios, and public service routes while omitting the 4 internal `agent_spec` units). Reading views strip duplicate inner `<h1>` headings, preserve section anchor IDs (`h2–h6`), and include `@media print` and mobile-bounded TOC styles.

## Web design in 0.33.3 and discovery in 0.33.2

Web presentation enforces a closed single-tier `:root` design-token contract (`AGENTS.md` and `tests/test_web_onboarding.py`) covering a seven-step type scale, strict three-font roles (`Source Serif 4`, `Atkinson Hyperlegible Next`, `IBM Plex Mono`), 45 visual tokens with matching names in the light and dark palettes, `WCAG AAA >= 7.0:1` text contrast across `--paper`, `--sheet`, and `--wash`, `>= 44px` (`2.75rem`) interactive targets, and unified `--space-section` vertical rhythm across `/`, `/catalogue`, `/software-operations`, `/search`, and `/privacy`. Bare `GET /catalogue` serves `200 OK` directly without a `303` redirect loop, internal `agent_spec` pages (`OM.G04`, `OM.G05`, `OM.G08`, `OM.G17`) emit `noindex, follow` without `canonical` or `TechArticle` JSON-LD, and scenario `plan-sprint` includes `OM.P07` (`81920` B budget).

At 375 CSS px the hero, H1, H2, card heading, body, interface text and genre badge measure 44, 38, 30, 24, 19, 16.56 and 14.5 px. From 1280 px they measure 86.4, 68, 40, 27, 21, 18 and 15.5 px at the default 16px root. The smallest adjacent step is 13.61% at 480 px. Card descriptions share the body size. Section spacing grows from 48 to 76 px across the supported widths.

The desktop header keeps the wordmark, complete search placeholder and navigation in one row above `78rem`. At or below that threshold navigation has its own row. At `48rem` search moves into a disclosure. At `30rem` the header uses the short book name and the links use two columns, with the second column reserving space for the Connect your AI button. Interactive links use underline or background changes for hover and an outline for keyboard focus. System colors and print use dedicated media rules in `aom/assets/library.css`.

For AI-agent indexing and directory discovery, all 8 MCP tools expose human-readable `title` fields alongside read-only `ToolAnnotations`, the repository ships validated `server.json` (Official MCP Registry `2025-12-11` schema) and `glama.json` manifests, and HTTP discovery serves CORS- and `ETag`-enabled SEP-2127 Server Cards at `/mcp/server-card` and `/.well-known/mcp/server-card.json` alongside AI Catalog v1.0 (`/.well-known/ai-catalog.json`), `/llms.txt`, and the full catalog index `/llms-full.txt`.
