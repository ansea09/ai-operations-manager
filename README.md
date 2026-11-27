# AI Operations Manager

**Version 0.3.0 — source preview.** A local, read-only library of operations management methods, with an English corpus, a small HTML reader and Model Context Protocol (MCP) access. It helps a person or an MCP client inspect explanations, assumptions, examples and source references. Normal library operations use no LLM, model API key or enterprise connector.

The selected corpus contains **33 draft units and 8 planned units**. Planned units are explicitly unavailable; the software does not invent their missing bodies. The authored methods and constructed examples are material for inspection and development. This preview makes no claim of v1 acceptance, successful LLM evaluation or validated management outcomes, and it does not provide a hosted service.

## Install and run locally

Use the extracted source-package directory as your working directory. Create the virtual environment and store in sibling directories, as shown below, so generated files remain outside the source package. The build requires the store and source directories not to overlap. The recorded environment is Python 3.13.5 on macOS arm64 with SQLite FTS5 and JSON1. HTTP and stdio use MCP Python SDK 1.26.0 and the exact serving pins; compatibility with every Python version or platform has not been established.

```bash
python3 -m venv ../aom-preview-venv
source ../aom-preview-venv/bin/activate
python -m pip install -r requirements-serving.lock
python -B -m aom build --source-root . --selection selections/public.json --store ../aom-preview-store
```

The build checks the selected inputs and creates a content-addressed snapshot. Copy its reported snapshot hash into the activation command:

```bash
python -B -m aom activate --store ../aom-preview-store --snapshot SNAPSHOT_FROM_BUILD --expected-current none
python -B -m aom status --store ../aom-preview-store
python -B -m aom serve --store ../aom-preview-store --port 8080
```

Replace `SNAPSHOT_FROM_BUILD` with the actual value; the placeholder is not a valid hash. `none` applies only to the first activation. For a later change, supply the current hash reported by `status`. Building a snapshot never activates it automatically.

Open [the local reader](http://127.0.0.1:8080/). The MCP HTTP endpoint is [http://127.0.0.1:8080/mcp](http://127.0.0.1:8080/mcp), and [http://127.0.0.1:8080/status](http://127.0.0.1:8080/status) reports the application state. The server binds only to `127.0.0.1`. Keep it local: this preview supplies no public-host authentication, rate-limit service or remote deployment configuration. Stop the foreground process with Ctrl-C.

For an MCP client that launches a stdio process, use the package directory as the working directory and the virtual environment's Python executable:

```bash
../aom-preview-venv/bin/python -B -m aom stdio --store ../aom-preview-store
```

Configure the same command and arguments in your client with the package root as its working directory. If the client cannot set that directory, use a launcher script that changes into the extracted package root before executing the command. This source preview is imported from that directory, so absolute interpreter and store paths alone do not replace the working-directory requirement. The library exposes read-only discovery, contents, search, full-text and backlink operations. Administration remains a local CLI action. The HTML reader displays escaped canonical Markdown; it does not execute embedded HTML.

## Inspect the edition and its sources

[package-manifest.json](package-manifest.json) records the files, SHA-256 digests, licenses and `content_id` of the source package. A built snapshot has its own identity, which accompanies library responses. These identities serve different purposes: the package identifies the delivered sources, while the snapshot identifies the selected reading edition.

Read the [bibliography](corpus/bibliography.md) alongside each unit's source references. It distinguishes authored explanations from the source works on which they draw. The package contains the selected corpus and its notices, not the private library, book copies, client records or internal evaluation answers. Draft status is preserved independently of permission to distribute the source package.

Keep the exact source archive and manifest when you need to reproduce this edition. Rebuild and activate from those sources using the commands above. The local `rollback` command can reactivate a previously activated snapshot when you supply the current hash as `--expected-current` and the earlier hash as `--snapshot`. It checks the target and its current operating disposition.

The older `pack-release`, `verify-release` and `restore-release` commands concern internal recovery bundles. `pack-release` rejects public-preview snapshots because that bundle format does not carry the public package's licensing and attribution material. Use the source archive and checked-in selection to rebuild this preview.

## Check a change

The optional authoring parser is needed by source checks, not by normal serving:

```bash
python -m pip install -r requirements-authoring.txt
python -B scripts/check_relations.py
python -B scripts/check_engineering_contracts.py
python -B -m unittest discover -s tests
```

Run checks from the package root. A successful run verifies the exercised implementation and corpus contracts; it does not establish the practical effectiveness of a management method. See [CONTRIBUTING.md](CONTRIBUTING.md) before submitting changes.

## Reuse and dependencies

Owned code, schemas and machine contracts are MIT. Owned corpus texts, narrative examples and public explanatory documentation are CC BY 4.0. Read [LICENSING.md](LICENSING.md) for the exact scope and attribution instructions, and retain [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The full license texts are in `LICENSES/`.

[DEPENDENCIES.json](DEPENDENCIES.json) describes the pinned Python dependencies and their upstream licenses. Recipients install them through pip; this source package contains no wheels, virtual environment, Python interpreter or bundled native libraries. The pins identify versions and are not an artifact-hash installation lock.
