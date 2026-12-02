# Licensing and attribution

This document explains how to reuse the AI Operations Manager source package. Anna Lubenchenko licenses her selected software under MIT and her selected corpus texts and explanatory documentation under CC BY 4.0. A recipient may use and modify those materials, including commercially, subject to the applicable license. The full terms, rather than the summaries below, govern each grant.

Copyright (c) 2026 Anna Lubenchenko, except identified third-party material and other credited contributions.

## Find the terms for a file

In an exported source package, [package-manifest.json](package-manifest.json) lists each included file, its SHA-256 digest and its license classification. Its `content_id` identifies the selected file set. The map below explains the classifications; an item-specific third-party notice remains applicable wherever the item occurs.

| Included material | License |
| --- | --- |
| Owned Python code in `aom/`, `scripts/` and `tests/`; owned JSON schemas in `schemas/`; deployment configurations, GitHub issue templates and workflow YAML | [MIT](LICENSES/MIT.txt) |
| Owned machine contracts and synthetic machine fixtures in `contracts/` and `corpus/contracts/`; selection JSON, dependency inventory, package manifest and requirements files | [MIT](LICENSES/MIT.txt) |
| Owned Markdown corpus bodies in `corpus/en/`, including constructed narrative cases | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Owned client skill instructions in `skills/` | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Owned narrative Markdown fixtures, wherever selected | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Public README, contribution guide, bibliography, this licensing explanation and project-authored explanatory notices | [CC BY 4.0](LICENSES/CC-BY-4.0.txt) |
| Third-party expression, including any retained SDK example code or identified FPF adaptations | The original terms and attribution in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and the affected item |
| Full license texts and reproduced notices in `LICENSES/` | Preserved governing texts; the project's content grant does not replace their terms |

These licenses apply to different materials. They do not allow a recipient to choose MIT for a corpus chapter or CC BY for application code. Narrative text does not become MIT merely because a test reads it; machine-oriented JSON contracts and selection metadata are MIT as identified above.

If you are reading a larger authoring checkout, this grant covers only owned files explicitly selected as sources in `public-package/export-plan.json`, under the corresponding destination rules above, plus this `LICENSE`, `LICENSING.md`, the project-authored parts of `THIRD_PARTY_NOTICES.md` and the preserved license files. The public README and contribution guide are stored under `public-package/` there and copied to the package root. No grant is made for unselected files. In particular, `research/`, `evaluations/`, internal engineering reports and audits, private source books, recordings, transcripts, client information and Git history are excluded. A reference to an excluded work does not include or license it.

## Reuse software

For MIT material, retain the copyright and permission notice with copies or substantial portions. Keep the full [MIT text](LICENSES/MIT.txt), including its warranty disclaimer. Retain applicable third-party notices as well. The MCP SDK notice is included separately so that any adapted SDK example expression keeps its original attribution.

## Reuse text

For CC BY 4.0 material, give appropriate credit, retain supplied copyright and license notices, link to the material where reasonably practicable, and indicate whether you changed it. Retain existing change notices and applicable third-party credits. The [full legal code](LICENSES/CC-BY-4.0.txt) defines how these conditions apply; the official license is [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/).

A practical attribution for a copied or adapted unit is:

> Anna Lubenchenko, *AI Operations Manager*, [unit ID and title], source-package content ID [value from package-manifest.json], CC BY 4.0. Source: [the actual source location, when available]. Changes: [describe your changes, or state that the text is unchanged]. Retain the unit's additional source credits.

Replace the bracketed fields with the actual values. A package content ID identifies an edition; it is not itself a downloadable public location. This package does not promise a hosted archive. Keeping the source package with the attribution makes its exact edition recoverable locally.

CC BY 4.0 does not require a derivative to use the same license, but it does require compliance with the original attribution conditions and prohibits adding restrictions that prevent recipients from exercising the licensed rights. Neither project attribution nor a source citation implies endorsement. Patent, trademark, privacy and personality rights are outside the CC grant as specified in the legal code.

## Sources, corrections and withdrawal

The [bibliography](corpus/bibliography.md) identifies sources used in the authored methods. Books, framework texts, course materials and other cited works retain their own rights. Citation, access to a source and a license to redistribute its expression are separate matters. The package distributes the selected AOM work and its notices; it does not distribute source-book scans, course recordings or private evidence.

A maintainer may correct a unit or stop distributing an edition. This does not revoke a compliant recipient's existing open license. Local availability and operating dispositions control what an instance serves; they do not amend MIT or CC BY 4.0.

For a rights question, contact the maintainer, Anna Lubenchenko, through the channel from which you obtained the package. Identify the package content ID, file or unit, relevant source and requested correction. No dedicated public reporting endpoint is advertised by this document.
