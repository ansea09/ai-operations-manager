<!-- SPDX-License-Identifier: CC-BY-4.0 -->
<h1>Request privacy</h1>

<p>This notice covers AI Operations Manager at <a href="https://operationsmanagement.tools">operationsmanagement.tools</a> and <a href="https://ai-operations-manager-e6nn.onrender.com">ai-operations-manager-e6nn.onrender.com</a>. Both addresses reach the same service.</p>

<h2>No personal data processing</h2>

<p>AI Operations Manager at <strong>operationsmanagement.tools</strong> and its author do not request, collect, store, or process personal data when you read this website or connect through <code>/mcp</code>. The service has no user accounts, cookies, analytics trackers, server-side data-collection forms, or HTTP/MCP request access logs (<code>access_log=False</code>). Website search terms in URLs and read-only MCP tool arguments are matched in memory only against the public methods index without application logging or persistence, and the service makes no model calls.</p>

<p><strong>Zero-Text MCP Prompts:</strong> MCP prompt endpoints (<code>prompts/list</code> and <code>prompts/get</code>) do not request or accept user situation text. Calling <code>prompts/get</code> accepts only the closed mode selector (<code>mode = "my_case" | "demo"</code>) and immediately rejects any other argument keys or values without logging, storing, or echoing them. You add your case details locally inside your own chat.</p>

<p>Use general terms only in website URLs and MCP tool calls. Keep personal data, employee or customer names, company identifiers, incident details, credentials, and confidential records in your own environment and local chat.</p>

<h2>What you send</h2>

<p>A website search puts the words you enter in the URL. That URL may remain in your browser history or in a link you share. An MCP client sends tool arguments, such as search terms, unit IDs and pagination cursors, in a request body. Use general terms only. Keep personal information, client records, incident details and credentials in your own environment.</p>

<h2>What the application keeps</h2>

<p>The methods library handles reading and search requests in memory. It disables HTTP access logging, uses generic request diagnostics and counts traffic across the process to limit load. It does not persist search text, request bodies or visitor IP addresses. The service has no user accounts, cookies, or analytics integration. It makes no model calls. Your chosen MCP client and its LLM provider handle your conversation under their own settings and policies.</p>

<h2>Hosting and logs</h2>

<p>Render hosts the public library in the United States. Its network and TLS infrastructure handles connections to both addresses and can process connection metadata, including client IP addresses, outside the AOM application. Published material and indexes are loaded from a release bundle. The library keeps no feedback conversations. Render describes its own processing in its <a href="https://render.com/privacy">privacy policy</a> and its <a href="https://render.com/docs/logging">logging documentation</a>. Other installations have their own operators and hosting arrangements.</p>

<p>When you open website HTML pages in a browser, the stylesheet loads the web fonts <em>Source Serif 4</em>, <em>Atkinson Hyperlegible Next</em>, and <em>IBM Plex Mono</em> from Google Fonts (<code>fonts.googleapis.com</code> and <code>fonts.gstatic.com</code>) without cookies from AOM; your browser’s font requests are subject to Google’s own network handling. MCP client requests to <code>/mcp</code> do not load web fonts or contact Google Fonts.</p>

<h2>Contact the operator</h2>

<p>Anna Lubenchenko maintains this instance. <a href="/feedback">Choose how to contact the author</a> before entering your question. The contact page has no server-side web forms; it shows which external channels are available and how to read a reply. You can use <a href="https://github.com/ansea09/ai-operations-manager/issues">public GitHub issues</a> for information that everyone may read. Your GitHub profile, the subject, the discussion and replies are public on GitHub.</p>

<p>When email contact is available, opening the <code>mailto:</code> link starts a blank draft in your own local mail app. If you send it, the recipient sees your sending address and message. Your email and the recipient’s mailbox have their own providers and retention settings. Read the reply in your own inbox. Do not send personal data, names, company identifiers, or confidential records through GitHub Issues or email.</p>

<p>Writing a question with an assistant keeps the wording in that chat under its provider’s settings. The library provides a contact link and does not receive your email or a copy of the chat. Giving the author permission to respond does not grant permission to reuse a private observation to improve the library or to publish a case. The author asks separately for those uses, including approval of the final text and publication channel.</p>

<p>© 2026 Anna Lubenchenko. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p>
