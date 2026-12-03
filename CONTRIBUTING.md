# Contributing

This library is maintained by Anna Lubenchenko. A useful contribution makes a method easier to apply, corrects an error you can show or improves the reading software.

## Prepare a change

Omit validation-status labels for materials and methods from everything a reader or an MCP client receives. This applies to claims that a method has been validated as well as notices that validation is partial, pending or absent. Before submitting a change, check the material itself, public metadata, catalogue entries, search snippets, website copy and MCP responses, including instructions supplied to assistants. Where a user needs to decide whether a method fits, describe its conditions of use and limits directly.

Describe the problem, the changed behavior or explanation, and how you checked it. For a corpus change, identify the affected unit, the conditions under which the rule applies, and its source or reasoning. Identify constructed examples. When reporting an application, describe the situation, what was done, what was observed and the evidence supporting the conclusion. Record the release status separately. Update the bibliography and source references when the change uses another work.

Include only material you have the right to contribute. Exclude confidential or identifiable client information, private messages, recordings, transcripts, source-book copies and other people's unpublished material. A real situation does not become a public example merely by removing its company name. If rights or confidentiality are uncertain, discuss the issue without attaching the restricted material.

For software changes, run the checks in [README.md](README.md) and explain any failing or unexecuted checks. Corpus edits must preserve IDs and machine contracts or update their dependants together. For a schema change, identify the behavior the check exercises.

## Extending Software Operations

Keep reusable operating methods in the shared library. Put software-specific conditions such as version, audience access or on-call cover in a software guide. Create a separate guide when it serves a distinct set of decisions, recipients and work products. Link to shared methods instead of copying their procedures.

Keep the G09 decision overview short. Each question is one Markdown list item with a relative link followed by the result the reader needs. Use the form `- [Question?](#OM.G09:buffers) Expected result.` For a shared method, link to its complete file. The site and MCP derive their choices from these lines in the selected edition. Check both channels, including an edition without one of the guides. Preserve existing IDs and links. Read the complete applicable method and recover any context that could change the decision.

## Terms for a contribution

Submit owned code, schemas and machine contracts under MIT, and owned corpus text, narrative examples and explanatory documentation under CC BY 4.0, following [LICENSING.md](LICENSING.md). Retain third-party attribution and supply the original license and exact source for any third-party material that the package must redistribute. The maintainer must be able to distinguish your contribution from that material.

When submitting a change for inclusion, add this statement to its description:

> I have the necessary rights to submit this contribution under the applicable MIT or CC BY 4.0 terms described in LICENSING.md. I have identified included third-party material, preserved its notices, and excluded confidential material.

This statement is a contribution attestation, not a copyright assignment. Filing an issue or suggesting an idea does not by itself transfer copyright. Material that cannot be offered under the applicable terms must be identified before inclusion.

## Report an issue or rights concern

For questions about a method or what happened when you used it, open the [contact page](https://operationsmanagement.tools/feedback). For a public report, use the [GitHub issue chooser](https://github.com/ansea09/ai-operations-manager/issues/new/choose). Your GitHub profile, report and replies will be visible to everyone. Use email for details you choose to share privately with the author. For a reproducible defect, include the package content ID, Python version, command and relevant error. Omit private inputs and secrets. For a rights concern, identify the file or unit, the source and the requested correction.

When publishing a fork, update the contact links in the three files under `.github/ISSUE_TEMPLATE/` to identify the operator who will handle its feedback.
