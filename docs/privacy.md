<!-- SPDX-License-Identifier: CC-BY-4.0 -->
<h1>Request privacy</h1>

<p>This notice covers AI Operations Manager at <a href="https://operationsmanagement.tools">operationsmanagement.tools</a> and <a href="https://ai-operations-manager-e6nn.onrender.com">ai-operations-manager-e6nn.onrender.com</a>. Both addresses reach the same service. The configuration was checked on 29 November 2026.</p>

<h2>What you send</h2>

<p>The reading interface uses Spectral and Inter. When a font is needed, your browser can request it from Google Fonts at <code>fonts.gstatic.com</code>. Google receives the connection information needed to deliver the file. The site omits the referring page address, including search terms, from that request.</p>

<p>A website search puts the words you enter in the URL. That URL may remain in your browser history or in a link you share. An MCP client sends tool arguments, such as search terms, unit IDs and pagination cursors, in a request body. Use general terms. Keep personal information, client records, incident details and credentials in your own environment.</p>

<h2>What the application keeps</h2>

<p>The application handles requests in memory. It disables HTTP access logging, uses generic request diagnostics and counts traffic across the process to limit load. It does not persist search text, request bodies or visitor IP addresses. The service has no user accounts or analytics integration. It makes no model calls. Your MCP client and its model provider handle data under their own settings and policies.</p>

<p>The persistent disk holds published editions and indexes, the active edition and its history, operator decisions and a key used to sign pagination cursors. Render's encrypted daily snapshots cover this disk. Render keeps those snapshots in the same region for seven days. <a href="https://render.com/docs/disks#disk-snapshots">Render disk snapshots</a>.</p>

<h2>Hosting and logs</h2>

<p>Render hosts one Starter web-service instance with a 1 GB disk in Oregon, United States. Its network and TLS infrastructure handles connections to both addresses and can process connection metadata, including client IP addresses. The workspace uses the Hobby plan. Render documents seven days of retention for service logs in the service's region. The individual HTTP request log view in the Render dashboard requires a Pro workspace or higher. No external log stream was found in the workspace or service settings inspected on the date above. <a href="https://render.com/docs/logging">Render logging and retention</a>.</p>

<p>The seven-day period describes the operator's Render service logs. Render's own security, network and account processing follows its <a href="https://render.com/privacy">privacy policy</a>. Other installations of this software have their own operators and hosting arrangements.</p>

<h2>Contact the operator</h2>

<p>Anna Lubenchenko maintains this instance. For a general privacy question or to request a confidential follow-up, open a <a href="https://github.com/ansea09/ai-operations-manager/issues">project issue</a> with a general subject only. Issues are public. Keep request contents, identifying details and secrets out of the issue.</p>

<p>© 2026 Anna Lubenchenko. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>.</p>
