# Applied Operations Management Handbook (AOM)

**Server and library edition 0.34.0 · Second technical prerelease of the pattern corpus.** An open, zero-data handbook of 55 practical operations methods, calculation models, and worked cases (plus 4 AI routing specifications; 59 materials total), with an English corpus, a small HTML reader, and Model Context Protocol (MCP) access. Connect it to Claude, ChatGPT, Antigravity, Cursor, Gemini CLI, Codex CLI, or DeepSeek in 60 seconds so your AI catches unaccepted handoffs, gamed KPIs, and scope traps—or read directly in your browser. Normal library operations use no LLM, model API key, or enterprise connector.

Have a question about a decision or how to apply a method? [Ask the author](https://operationsmanagement.tools/feedback) for a free reply by email within 14 calendar days of receipt. You can ask your AI assistant to help write the question in your language, edit it and send it yourself. Use the [GitHub issue chooser](https://github.com/ansea09/ai-operations-manager/issues/new/choose) if you want a public discussion.

This source edition contains **59 complete materials**. The [pattern concordance](docs/trials/second-prerelease-patterns.md) links the 22 methods in this candidate to the previously published edition and includes the comparison texts. From an observation you can open working questions about late orders despite busy teams, urgent work displacing promised jobs, repeat contact after closure, persistent backlogs, AI local speedups that do not shorten lead time, and borrowed metric gains. Each connects possible causes to evidence and a next decision. The authored methods explain how to investigate operating situations, assess evidence and prepare the next useful result. Constructed examples illustrate their application. Read it at [the public library](https://operationsmanagement.tools/) or use [the MCP connection instructions](https://operationsmanagement.tools/connect). The source and deployment configurations are available in [the public repository](https://github.com/ansea09/ai-operations-manager).

When an operating question needs a work product, the server guide asks the assistant to return a first version with the available case facts, what remains open and how to find out. See [Return the receiving result](corpus/en/overview/using-ai-operations-manager.md#OM.G05:return-the-receiving-result).

## Find the contribution your work needs

The handbook offers **35 ready-to-use scenarios** across three contours—published identically on the website, in MCP `prompts/list`, and in the catalogue (`data.scenarios`):

- **5 Core Tasks (`core`):** general entry points for planning work (`plan-work`), answering about work in progress (`answer-in-progress`), preparing a case review (`prepare-case-review`), diagnosing a recurring operating problem (`diagnose-case`), and checking a proposed change (`check-change`).
- **15 Software & IT Role scenarios (`role`):** 5 IT roles (3 scenarios each), also focused on `/software-operations` alongside [OM.G09](corpus/en/overview/software-operations.md), [OM.G13](corpus/en/overview/software-project-organizations.md), and [OM.G14](corpus/en/overview/software-product-organizations.md).
- **15 Non-IT Industry scenarios (`industry`):** 5 operational domains (3 scenarios each) covering Manufacturing ([OM.G10](corpus/en/overview/manufacturing-operations.md), `/aom-mfg-1..3`), Marketplace Fulfillment & Pickup ([OM.G11](corpus/en/overview/marketplace-fulfillment.md), `/aom-ful-1..3`), Maintenance & Field Service ([OM.G12](corpus/en/overview/maintenance-field-service-operations.md), `/aom-mro-1..3`), Scheduled & Walk-in Service ([OM.G15](corpus/en/overview/scheduled-walk-in-service-operations.md), `/aom-svc-1..3`), and Case & Transaction Operations ([OM.G16](corpus/en/overview/case-transaction-operations.md), `/aom-adm-1..3`).

An assistant connected to AOM can also start directly from its [usage guide](corpus/en/overview/using-ai-operations-manager.md#OM.G05:choose-a-scenario):

1. [Plan your own or your team’s work](corpus/en/overview/using-ai-operations-manager.md#OM.G05:plan-work). Plan a personal day or week, or a team week, two-week period or sprint. Calendars and task trackers can supply context through the assistant. A list or export also works.
2. [Answer someone about work in progress](corpus/en/overview/using-ai-operations-manager.md#OM.G05:answer-in-progress). Prepare a message the recipient can use now and identify the evidence needed for a more precise answer.
3. [Prepare a case review with colleagues or a client](corpus/en/overview/using-ai-operations-manager.md#OM.G05:prepare-case-review). Bring the decision, competing accounts and the evidence that could settle the next step.

On the website, open a scenario from `/` or `/introduction` (or IT role scenarios from `/software-operations`). Its action and the **Connect MCP** link open `/connect` at the prompt for that scenario. If your assistant is already connected, choose **Copy prompt**, paste it into the chat and add your details there. Otherwise, use the client tab on `/connect` to connect first. The server address ends in `/mcp` for all 35 scenarios.

The task link carries only a public scenario slug, such as `/connect?scenario=plan-work#first-question`. Copying a prompt does not send it to an assistant. Every prompt asks the assistant to keep case details out of public library calls (`prompts/get` accepts only the closed `mode = "my_case" | "demo"` selector). Check what your client shares before giving it sensitive information.

**Unsure where to start?** Choose [Describe what is happening](corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:start-observation) and describe one episode in your own words. What changed for the people involved? If it happens again, what could follow? A connected assistant can help you reframe the problem, estimate how much improvement is possible and suggest a next step. If someone has already requested a tool, report or procedure, use [Check a proposed change](corpus/en/overview/compose-patterns-through-receiving-results.md#OM.G04:start-proposed-change).

**For Project, Delivery and Operations Managers in IT**, start with the [Software Operations profile (G09)](corpus/en/overview/software-operations.md). Use it when deciding what software work can start, how to group or split work items for a decision, which unit to count, whether a release reached its intended users, or how an incident changes a delivery commitment. On the homepage, select the Software Operations heading to explore the profile and its two subprofiles. Select *Read the complete Software Operations guide* to open G09 directly. The MCP catalogue also lists both subprofiles under Software Operations. Use [Project Organizations](corpus/en/overview/software-project-organizations.md) to prepare or meet a commitment and [Product Organizations](corpus/en/overview/software-product-organizations.md) to choose a product investment or change how product teams work. A customer-specific delivery alongside a decision to offer the capability more widely can use both. A service incident can stay in G09.

When conditions change, use the [delivery review](corpus/en/overview/software-project-organizations.md#OM.G13:replan-delivery). The [architect's transition comparison](corpus/en/overview/software-operations.md#OM.G09:architecture-transition) informs the release owner and the CTO. For a proposed practice, [trace the receiving team's decision](corpus/en/overview/software-product-organizations.md#OM.G14:product-operations). A small set of English and Russian questions opens these English sections through optional search suggestions. Literal search keeps the original query. Keep private examples in the authorised client workspace.

Four worked examples show how to [trace a changed requirement into a task](corpus/en/overview/software-project-organizations.md#OM.G13:requirement-change), [report sprint results after a scope change](corpus/en/overview/software-operations.md#OM.G09:sprint-scope), [compare defects across releases](corpus/en/overview/software-operations.md#OM.G09:release-quality) and [decide whether an assistant may send a customer update](corpus/en/overview/software-product-organizations.md#OM.G14:assistant-action).

**For physical production**, use [Manufacturing Operations (G10)](corpus/en/overview/manufacturing-operations.md) to decide what can start, whether a kit can reach a production line and what quantity can reach the receiver by the due date.

**For marketplaces and logistics providers operating fulfillment networks**, start with [Marketplace Fulfillment and Pickup Networks (G11)](corpus/en/overview/marketplace-fulfillment.md). Follow an order from the seller through warehouses, distribution and sortation centers, transport and the pickup point. Use the profile to decide what the network can promise, who still owes each result, where the next parcel can go and how to recover collection or a return. It connects customer participation, effective service changes, complete-order readiness, replenishment, qualified capacity, unknown operation outcomes and the money available for a feasible continuation.

**For physical-asset maintenance and service visits**, use [Maintenance & Field Service Operations (G12)](corpus/en/overview/maintenance-field-service-operations.md). Separate a diagnostic visit from a restoration promise, check the qualified people, compatible parts, access and travel windows together, and establish whether the required function has been restored. A closed work order alone does not establish that result. Follow connected repairs through downstream qualification, compare the complete outage and supply arrangement, and check whether module exchanges can be sustained by the serviceable pool. Reconcile effective service terms and remaining duties, compare customer participation and dated funding, and distinguish kit readiness from replenishment or future qualified capacity. When a recurring operating rule misses its result, check its execution, changed conditions and model before choosing a correction. Choose the profile by the decision: software delivery at a service company still uses G09, and a production promise affected by downtime may also need G10.

**For appointments and services with walk-in customers**, use [Scheduled & Walk-in Service Operations (G15)](corpus/en/overview/scheduled-walk-in-service-operations.md). Check joint readiness of the customer, qualified staff and other resources; fit the service and turnover before existing commitments; handle cancellations and offered places under their actual terms; and keep the wait until the promised result visible.

**For administrative requests and transactions**, use [Case & Transaction Operations (G16)](corpus/en/overview/case-transaction-operations.md). Follow evidence, the decision under current authority, execution and the recipient’s usable result; keep return rounds, communication work, waiting and remaining duties visible.

Start with [Operations Management — Purpose and Architecture (G06)](corpus/en/overview/operations-management-purpose-and-architecture.md) to understand how operating results, commitments, flow, shared resources and development fit together. For a concrete question, use [the conditional entry routes in G04](corpus/en/overview/compose-patterns-through-receiving-results.md). [G07](corpus/en/concepts/operations-concepts-and-distinctions.md) locates the distinctions behind terms such as capacity, work in progress, forecast, commitment, handoff and acceptance. [G08](corpus/bibliography.md) identifies the sources. [G05](corpus/en/overview/using-ai-operations-manager.md) explains retrieval and application through MCP.

The website displays readable Markdown with an expandable exact-source view. Direct question routes open the general guide or an applicable domain guide. Software, manufacturing, marketplace fulfillment, maintenance and field service, scheduled and walk-in service, and case and transaction profiles have separate catalogue entries. Search filters cover subject topics and material types. The former plant warehouse topic points readers with a production question to the manufacturing guide.

These are different entrances to the same canonical texts. A compact catalogue card states a material's intended use, applicability, topics and counts of sources and authored relations. The selected material's full card supplies the source references and complete relation records. Topic filters concern the operating question; the separate kind filter distinguishes a model, pattern, guide, trade-off or case. A relation retains its condition, supplied result and reuse or stopping boundary. Catalogue order does not prescribe an execution sequence.

After obtaining the current snapshot, call `get_table_of_contents` with `publication: "AOM.Library"` and `expected_snapshot` to discover cards and available topic/kind values. Add `unit: "OM.P02"` to obtain that unit's full relations, sources and explicit section addresses. The default catalogue omits nested citations and detailed arrays; clients that previously read those fields from the publication catalogue must request the selected unit. The `source_path` on a compact card preserves its canonical file address. For ordinary full-text readings, choose `detail_level: "compact"` to keep canonical text with compact metadata and a `metadata_request` for detailed relations and sources. `read_pattern` and `read_section` retain `full` as their default for compatibility. Search also defaults to compact cards; pass `detail_level: "full"` for the previous detailed shape. Keep that level unchanged during pagination. Successful empty searches offer explicit, snapshot-pinned recovery requests while retaining the original query and filters. English entry terms are optional suggestions, never automatic query rewrites. Copy a returned section ID into `read_section.section`. An optional `through` selects an inclusive range within that unit. Pagination offsets remain relative to the selected text; `source_range` character positions refer to the complete canonical unit, and complete unit reads remain the default when the section is a unit ID. The response identifies the full unit and its application conditions alongside a selected passage.

To open a particular passage, search for its full section ID (for example, `OM.G09:portfolio-dependencies`) or its complete heading. IDs are case-sensitive. Heading comparison ignores letter case and repeated spaces. Exact sections come first, with a link to each passage and a separate link to the complete material. In MCP, follow `results[i].matching_section.request` for a snapshot-pinned read. For a repeated heading, compare parent titles across results and pages. Distinct passages with the same heading in one material appear in `other_matching_sections`. An alias opens the same passage under its own ID. The search count is per material, after filters. Repeated headings do not imply a preferred method. The lookup is built in memory when each snapshot is opened. Older editions keep their stored indexes and citations. Restart search pagination if the edition or search ordering changes.

For a work decision, try a short question in your own words. Can development begin before a partner service goes live? Can another project start when the same reviewers are already booked? How much time should the team set aside for incidents? On the first page, `question_routes` can offer a section to read, facts to check, and conditional methods with the product a recipient needs. These suggestions are separate from the count, even when it is zero. Read the selected section, fill in the facts you have and identify what could change the decision. Read a complete method if the decision still needs it.

Try these questions in website search or in the MCP `search` tool.

| Question | Where to look and what to prepare |
| --- | --- |
| Did the release reach the users? | G09 helps you tell the delivery lead which users had access, what was accepted and what still needs checking. |
| Should we delay a feature because of recurring complaints? | G14 compares the options for the product owner. G04 helps support establish which needs remain unresolved. |
| Do we still need this project report? | P18 traces the report to a decision or required use before you recommend keeping, simplifying or retiring it. |
| Can we simplify a recurring report? | P18 helps you check which details recipients rely on, which obligations still apply and who can approve a change. |
| Should we interrupt planned work for an incident? | G09 starts with the response you owe now. If a staffing choice remains, compare a safe workaround with diverting someone from a commitment. |

For ordinary queries and the remaining results after exact heading matches, search keeps literal AND matching over its indexed text. Index v2 excludes reserved diagnostic route and contrastive-example sections from method-search ranking; exact full readings and route access retain them. Historical v1 snapshots keep their original full-body index. Within that candidate set, it ranks by distinct query terms in the title, then the presence of an adjacent pair of query terms in either order, then BM25 and the unit ID. This helps connected wording surface without inferring synonyms or guaranteeing that the first result fits the decision. Executed queries are limited to 512 Unicode characters and 32 raw alphanumeric word occurrences; repeated words count and underscores separate words. A query accepted for intake up to 4,096 characters but exceeding either execution limit receives a structured `invalid_argument` error with counts and optional recovery requests. Search has not run, and the query is never silently shortened. Longer input receives a bounded validation error.

Under Software Operations, each available project or product subprofile shows its decision question first. In MCP, `question` names the decision, `label` retains the guide title and `request` opens the complete guide. The material type **Worked examples** still uses `kind=case`. Search for `case review` to prepare a discussion of your own situation in G05. Case and Transaction Operations (G16) covers administrative work such as processing an application or a claim.

Catalogue filter counts cover the whole publication. If a type and topic have no material in common, choose which one to keep. After an empty filtered search, counts on retry options refer to the same words in the current snapshot. Inspect `data.recovery.suggestions` and any `data.filter_context.suggestions`. A counted option has a positive `total_matches` and a pinned `request` to drop the type, topic or both. If none can help, shorten the question or follow a relevant working question. The server counts candidates without opening their texts or automatically changing your selection.

For searches with a profile topic, `data.filter_context` explains that the topic locates its guide, including when results are nonempty. This applies to `software-operations` (G09), `manufacturing-operations` (G10), `marketplace-fulfillment` (G11) `maintenance-field-service` (G12) `scheduled-walk-in-service` (G15) and `case-transaction` (G16). When offered, the explicit `retry_without_profile_filter` request retains the query, kind, detail level, limit and snapshot, while removing the topic and old cursor. Choose that request when looking for methods across operating topics. Optional entry wording covers missing task descriptions, completion evidence, marketplace fulfillment, physical-asset service work, appointments and walk-ins as well as the earlier entry groups; it can help beside nonempty results. The server never executes a suggested request automatically.

For an unresolved choice between grounding, next-step preparation, handoff, completion and waiting, `get_table_of_contents` with `route: "OM.G04"` returns a compact question directory. A returned route ID selects its conditions, discriminating branches and explicit requests for full methods and a separate example. To compare live alternatives, `routes` accepts 1–8 unique anchored route IDs with individual outcomes and a 128 KiB application-response ceiling; split an oversized selection. `route`, `routes` and `unit` are mutually exclusive; the default material catalogue is unchanged. See [diagnostic selection and checks](docs/diagnostic-support.md).

The [information architecture and checks](docs/information-architecture.md) describe the maintained views, compatibility rules, prior verification evidence and the planned checks for this release.

## Install and run locally

Clone this repository or extract a reviewed source package, then use that directory as your working directory. Create the virtual environment and store in sibling directories, as shown below, so generated files remain outside the source package. The build requires the store and source directories not to overlap. The recorded environment is Python 3.14.10 on macOS arm64 with SQLite FTS5 and JSON1. HTTP and stdio use MCP Python SDK 2.3.0 and the exact serving pins; compatibility with every Python version or platform has not been established.

```bash
python3.14 -m venv ../aom-venv
source ../aom-venv/bin/activate
python -m pip install -r requirements-serving.lock
python -B -m aom build --source-root . --selection selections/public.json --store ../aom-store
```

The build checks the selected inputs and creates a content-addressed snapshot. Copy its reported snapshot hash into the activation command:

```bash
python -B -m aom activate --store ../aom-store --snapshot SNAPSHOT_FROM_BUILD --expected-current none
python -B -m aom status --store ../aom-store
python -B -m aom serve --store ../aom-store --port 8080
```

Replace `SNAPSHOT_FROM_BUILD` with the actual value; the placeholder is not a valid hash. `none` applies only to the first activation. For a later change, supply the current hash reported by `status`. Building a snapshot never activates it automatically.

Open [the local reader](http://127.0.0.1:8080/). The MCP HTTP endpoint is [http://127.0.0.1:8080/mcp](http://127.0.0.1:8080/mcp), and [http://127.0.0.1:8080/status](http://127.0.0.1:8080/status) reports the application state. This command binds only to `127.0.0.1` and uses the local profile. Public hosting requires the separate, explicit configuration below. Stop the foreground process with Ctrl-C.

For an MCP client that launches a stdio process, use the package directory as the working directory and the virtual environment's Python executable:

```bash
../aom-venv/bin/python -B -m aom stdio --store ../aom-store
```

Configure the same command and arguments in your client with the package root as its working directory. If the client cannot set that directory, use a launcher script that changes into the extracted package root before executing the command. The source package is imported from that directory, so absolute interpreter and store paths alone do not replace the working-directory requirement. The library exposes read-only discovery, contents, search, full-text and backlink operations. Administration remains a local CLI action. The HTML reader displays escaped canonical Markdown; it does not execute embedded HTML.

## Connect and use the server

Open `https://operationsmanagement.tools/` to read the library, or connect a remote HTTP MCP client to `https://operationsmanagement.tools/mcp`. Choose **No sign-in** if the client asks (no account, API key, or local npm bridge is required). Use the server key `aom-handbook` in new configuration files. Existing connections using `operations-management` keep the same MCP URL. An agent starting from the homepage can follow the `ai-catalog` link to the Server Card and use the URL in `remotes`. For first use, call `get_corpus_status` with `include_guide: true` to obtain status and a bounded reading of [Using AI Operations Manager (OM.G05)](corpus/en/overview/using-ai-operations-manager.md).

The service is also available at its [Render MCP address](https://ai-operations-manager-e6nn.onrender.com/mcp). Both public addresses serve the same library.

### Supported AI clients (`10` ready setups on `/connect`)

| Client | Native remote HTTP setup (`No sign-in`, server key `aom-handbook`) |
| --- | --- |
| **claude.ai** | Open `Plugins -> Add -> Add custom connector`, name it `AOM Handbook`, paste `https://operationsmanagement.tools/mcp`, choose `No sign-in`, and select `Add`. |
| **Claude Desktop** | Open `Settings -> Connectors -> Add custom connector`, paste `https://operationsmanagement.tools/mcp`, choose `No sign-in`, and select `Add`. |
| **ChatGPT** | Enable Developer Mode in `Settings -> Apps & Connectors`, add a new MCP server with no authentication, and paste `https://operationsmanagement.tools/mcp`. |
| **Antigravity** | Add `{"mcpServers": {"aom-handbook": {"url": "https://operationsmanagement.tools/mcp"}}}` to `~/.gemini/config/mcp_config.json` (then check **MCP Servers** in Antigravity). |
| **Cursor** | Add `{"mcpServers": {"aom-handbook": {"url": "https://operationsmanagement.tools/mcp"}}}` to `.cursor/mcp.json`. |
| **Gemini CLI** | Run `gemini mcp add --transport http aom-handbook https://operationsmanagement.tools/mcp` (or set `"httpUrl"` in `~/.gemini/settings.json`). |
| **Claude Code CLI** | Run `claude mcp add --transport http aom-handbook https://operationsmanagement.tools/mcp`. |
| **Codex CLI** | Run `codex mcp add aom-handbook --url https://operationsmanagement.tools/mcp`. |
| **DeepSeek Harness** | Add the `@deepseek-ai/dsh-mcp-client` plugin block to `cordis.yml` or `cordis.patch.yml` with `serverName: aom-handbook`, `transport: streamable-http`, and `url: https://operationsmanagement.tools/mcp` (no auth headers needed). |
| **DeepSeek** | Use DeepSeek via DeepSeek Harness, any MCP desktop/IDE client configured with your DeepSeek API key and the remote connection URL `https://operationsmanagement.tools/mcp`, or paste a scenario prompt directly into `chat.deepseek.com`. |

### AI agent discovery, registries, and LLM indexes

To make the server discoverable by MCP clients, registries, domain scanners, and LLM crawlers before and after connection, AOM exposes standardized machine metadata alongside its web reader:

- **Titled, read-only MCP tools (`tools/list`):** All eight MCP tools declare concise human-readable `title` fields alongside `ToolAnnotations` (`readOnlyHint=true`, `destructiveHint=false`, `idempotentHint=true`, `openWorldHint=false`).
- **Registry manifests:** [server.json](server.json) conforms to the Official MCP Registry `2025-12-11` schema (`tools.operationsmanagement/aom-handbook`, `streamable-http` remote), and [glama.json](glama.json) records repository maintainer ownership for Glama directory indexing.
- **SEP-2127 Server Cards & AI Catalog v1.0:** Pre-connection Server Cards (`application/mcp-server-card+json`) are served at `/mcp/server-card` and `/.well-known/mcp/server-card.json`, and advertised inline in `/.well-known/ai-catalog.json` (`application/ai-catalog+json`, `specVersion: "1.0"`, `urn:air:<hostname>:mcp:aom-handbook`) with `Cache-Control: public, max-age=3600`, `ETag`, and `304 Not Modified` revalidation. Self-hosted instances emit their own configured `origin` without referencing official hosting URLs.
- **LLM & agent Markdown indexes:** `/llms.txt` provides a concise overview of connection endpoints, all eight MCP tools, and the six operating profiles; `/llms-full.txt` provides the complete English index of all 8 tools, 35 guided scenario prompts, and 55 practitioner chapters.
- **Web reader & design-system contract:** Bare `GET /catalogue` serves `200 OK` directly at its canonical URL, internal routing specifications (`OM.G04`, `OM.G05`, `OM.G08`, `OM.G17`) emit `noindex, follow` without `TechArticle` JSON-LD, scenario `plan-sprint` includes `OM.P10`, and [AGENTS.md](AGENTS.md) plus `tests/test_web_onboarding.py` enforce a closed `:root` token, light/dark parity, `WCAG AAA >= 7.0:1` contrast, and `>= 44px` interactive-target contract.

The startup guide in `data.startup` uses the same top-level `snapshot` as status. Inspect its item status and follow any exact `next_request` until all guide portions have been assembled and read. The combined application JSON is bounded to 32,768 bytes. A missing guide does not make status fail; report the startup item error. For a software delivery or IT operations decision, open the known section directly, or follow the software profile’s `overview` request for `OM.G09:software-subprofiles`. Its `data.decision_entries` provide the same questions and expected results as the website’s `/software-operations` page. Follow the relevant pinned request, recover context that could change the answer and read any method you apply in full. Startup does not load G09 or the whole library automatically. For a general operating question, follow G05 to the relevant methods.

Reuse a complete guide reading while its edition and working context remain available. When only status is needed, `get_corpus_status` with no arguments reports the server version, source revisions and available/required unit counts. The earlier status-then-`read_section` sequence remains supported. Concise initialization instructions and short reminders on all eight tools point to G05, including for clients that ignore initialization. Status, search recovery and errors can include a separate navigation hint alongside the unchanged JSON-text and structured-content representations.

Once the necessary units are known, `read_materials` retrieves 1–16 unique full unit IDs at one snapshot. It defaults to compact metadata and a 32,768-byte application JSON budget, configurable from 4,096 to 131,072 bytes. Inspect individual item results, follow each exact continuation and verify assembled full text before applying a method. Grouped reads do not select methods or justify reading every available unit. [Efficient reading](docs/efficient-reading.md) explains all five changes: selected material bundles, compact full-text metadata, route comparison, status with G05, and shorter tool instructions. It documents limits, compatibility and what must be measured before claiming savings.

The MCP adapter also delivers separate [editorial guidance](docs/editorial-guidance.md) in initialization and successful status responses. These limited, non-confidential recommendations help assistants explain conditions and next actions in the user's language. They are outside the canonical corpus, search and website pages. Client delivery does not guarantee application; the linked contract describes the access boundary and checks.

For a first conversation, use this connection check:

> Use AI Operations Manager. Read its usage guide, then help assess the following request: [your request]. Explain what the available facts support, a suitable method, and the next useful work product.

This prompt is a fallback when a client does not follow the server's startup guidance. Check the client’s tool trace for a complete guide and method read, then check how the answer uses the method. Use only generalized public terms in library calls and keep enterprise evidence in the authorized client context.

The optional English [Operations Manager skill](skills/operations-manager/SKILL.md) is a short entry point to the same server guide. Install it only if your client supports skills and you want that invocation shortcut. It does not connect a server, grant enterprise access or carry a second copy of the method-use instructions. An existing installation of skill 0.1.0 still contains the older local instructions: replace it with the reviewed current skill to use the bootstrap-only form. Server deployment does not rewrite installed files.

For an operating situation, the [entry guide in G04](corpus/en/overview/compose-patterns-through-receiving-results.md) offers conditional search routes, including software work. Use a short general query; after a successful empty response, preserve the question, shorten the query and check filters. For an execution-limit error, inspect `error.details` and choose a suitable request in `error.recovery` or formulate a shorter query explicitly. An unrelated nonempty result also needs an applicability check. OM.G05 explains when to recover, use another source or stop; these routes do not diagnose a technical failure by themselves.

For intermittent network failures, see [MCP client resilience](docs/client-resilience.md): connection limits, a bounded read-only retry, separate observation points and an explicit local reserve.

## Prepare an internet service

Follow the [deployment guide](docs/deployment.md) for the selected managed Render service; a Linux VPS is documented as a portability fallback. Both use one English library: a website for people, `/connect` for connection information, `/mcp` for remote HTTP MCP clients, `/status` for the source edition and `/healthz` for readiness. This arrangement takes the public reading model of [fpf.tools](https://fpf.tools/connect) as a reference; AI Operations Manager is an independent project.

The explicit public profile admits only licensed public-library snapshots on every reading request. It checks the configured HTTPS authority and browser Origin, limits request size, slow body receipt, concurrent work and aggregate request rate, and exposes no administrative HTTP commands. It does not require OAuth or an API key because all served material is public. Infrastructure administration still requires the operator's normal credentials.

**Security note — Cross-origin CORS isolation for discovery endpoints:** `PublicBoundary` (`aom/hosting.py`) and `LocalBoundary` (`aom/server.py`) permit cross-origin browser requests carrying an `Origin` header (`Access-Control-Allow-Origin: *`) **strictly** for read-only `GET`, `HEAD`, and `OPTIONS` requests on the three public discovery metadata paths (`/.well-known/ai-catalog.json`, `/mcp/server-card`, and `/.well-known/mcp/server-card.json`), as required by SEP-2127 for browser-based pre-connection discovery. The `/mcp` JSON-RPC/SSE transport endpoint and all other routes emit no CORS headers and continue to reject untrusted cross-origin `Origin` headers with `403 Origin is not allowed.`.

For a Render installation, choose the region, capacity and domains for that installation. Configure the public origin and any additional hostnames before starting the service.

For a manually managed persistent store, follow the [deployment guide](docs/deployment.md). This mode uses an absolute `AOM_STORE` outside the checkout and requires `AOM_EXPECTED_CURRENT` to replace an active edition.

Read the [privacy notice](docs/privacy.md) before sending a query. Use public or generalized search terms. Hosting, bandwidth and the client’s model are separate costs.

## Inspect the edition and its sources

[package-manifest.json](package-manifest.json) records the files, SHA-256 digests, licenses and `content_id` of the source package. A built snapshot has its own identity, which accompanies library responses. These identities serve different purposes: the package identifies the delivered sources, while the snapshot identifies the selected reading edition.

When a saved reading link names an older edition, the reader offers **Open the cited edition** if the source file remains available for citation and its current publication decision permits the exact read. The link identifies a Git commit and, for a section or range, its original lines. The displayed SHA-256 covers the complete source file. An MCP client receives the same link in the guidance for an exact `read_section` or `read_pattern` request that returns `snapshot_mismatch`. The active edition remains available through its own reading link when the material is still listed.

Read the [bibliography](corpus/bibliography.md) alongside each unit’s source references. It identifies the source works and explains their contributions to the methods and teaching examples.

Keep the exact source archive and manifest when you need to reproduce this edition. Rebuild and activate from those sources using the commands above. The local `rollback` command can reactivate a previously activated snapshot when you supply the current hash as `--expected-current` and the earlier hash as `--snapshot`. It checks the target and its current operating disposition.

The older `pack-release`, `verify-release` and `restore-release` commands concern internal recovery bundles. `pack-release` rejects public-library snapshots because that bundle format does not carry the public package's licensing and attribution material. Use the source archive and checked-in selection to rebuild this library edition.

## Check a change

The optional authoring parser is needed by source checks, not by normal serving:

```bash
python -m pip install -r requirements-authoring.txt
python -B scripts/check_public_package.py
python -B scripts/check_relations.py
python -B scripts/check_engineering_contracts.py
python -B -m unittest discover -s tests
```

Run checks from the package root. GitHub Actions repeats the source, contract and runtime checks on Linux. The manifest is an explicit selection: after a reviewed change, update only the intended records and use `python -B scripts/check_public_package.py --refresh`; then verify without `--refresh`. It does not automatically add unselected files. A successful run verifies the selected package files, corpus contracts and tested server behavior. See [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

In a Git checkout with the published history, run `python -B scripts/citation_archive.py --previous <base-commit>` to verify historical citations and the outgoing edition. When replacing an edition, first record it with `python -B scripts/citation_archive.py --add <outgoing-snapshot> <published-commit>` using full hashes. The command checks the selected source bytes against that edition and records their Git paths and section lines in [the citation archive](selections/citation-archive.json). Existing citation targets stay pinned. The public server reads this file from the release and consults the publication decision when returning a historical link.

## Reuse and dependencies

Owned code, schemas and machine contracts are MIT. Owned corpus texts, narrative examples and public explanatory documentation are CC BY 4.0. Read [LICENSING.md](LICENSING.md) for the exact scope and attribution instructions, and retain [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The full license texts are in `LICENSES/`.

[DEPENDENCIES.json](DEPENDENCIES.json) describes the pinned Python dependencies and their upstream licenses. Recipients install them through pip; this source package contains no wheels, virtual environment, Python interpreter or bundled native libraries. The pins identify versions and are not an artifact-hash installation lock.
