<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Request privacy

AI Operations Manager supplies public operations-method texts to browsers and MCP clients. The application has no user accounts, analytics integration or model API requirement. A search sends its text to the service; MCP calls send their arguments, such as a query, publication ID or unit ID. Use general terms and constructed examples. Keep client records, personal information, credentials and incident exports in your own environment.

## What the application keeps

The application does not persist search text, request bodies or client IP addresses. Access logging is disabled and request diagnostics use bounded generic messages. Rate and concurrency limits use aggregate process memory; they do not create per-IP identities or visitor histories. Requests still pass through process memory while being handled.

The persistent store contains published corpus snapshots, indexes, active-edition state, operator dispositions and the signing key for pagination cursors. It is operational state, not a query-history database. The application does not train a model or send requests to a model provider. An MCP client or its model provider has its own data handling, independent of this service.

## Hosting and proxy records

These application properties do not establish that a deployed host retains no data. A hosting provider, TLS endpoint, reverse proxy, network service or operating system can process connection metadata under its own configuration and policies. The prepared Caddy template enables no access log and discards runtime log output; this reduces diagnostics and does not change the VPS provider's practices. Render's platform logging and retention have not been configured or verified by preparing its Blueprint.

Render is the selected provider for the planned managed deployment. The actual service hostname, region, provider retention settings and public operator contact have not yet been accepted or verified. Before opening an instance to users, its operator must publish those actual details at the instance's privacy location and verify that its logging settings match the notice. Do not interpret this source document as a provider-specific zero-retention promise.

For a source-code privacy issue, contact the project maintainers through the [public repository](https://github.com/ansea09/ai-operations-manager). Do not place private request contents in a public issue. Questions about an operated instance belong with its published operator contact; that contact must be established before launch.

© 2026 Anna Lubenchenko. [CC BY 4.0](../LICENSES/CC-BY-4.0.txt).
