# Third-party notices

The project's MIT and CC BY 4.0 grants cover the selected owned work. Third-party materials retain the notices below and any item-specific notices. A bibliography entry is an acknowledgement of a source, not a claim that the source itself is distributed under the project's license.

## MCP Python SDK

The adapters use the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), distributed under MIT. The [serving requirements](requirements-serving.lock) pin the SDK and its protocol types.

Copyright (c) 2024 Anthropic, PBC

The complete [SDK MIT notice](LICENSES/MCP-Python-SDK-MIT.txt) came from [SDK 1.26.0](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v1.26.0/LICENSE) and matches the [2.3.0 license](https://raw.githubusercontent.com/modelcontextprotocol/python-sdk/v2.3.0/LICENSE) byte for byte. The adapters were developed with the SDK's examples. Preserve the notice for any SDK or example expression copied or adapted into the adapters. The source package does not vendor the SDK distribution.

## First Principles Framework

The corpus refers to the First Principles Framework and the identified original Domain Principles Framework texts by **Anatoly Levenchuk**. Their original framework texts are offered under **Creative Commons Attribution 4.0 International**, subject to the scope and exclusions in the upstream notice. The editions cited by the AOM corpus have these exact notices:

- [FPF revision 423f9d3fef92bafec7b092b910e8ce056a0f607d](https://github.com/ailev/FPF/blob/423f9d3fef92bafec7b092b910e8ce056a0f607d/LICENSING.md).
- [FPF revision 6888fbeafda36109c23755ae3bf8869c82d9cfc0](https://github.com/ailev/FPF/blob/6888fbeafda36109c23755ae3bf8869c82d9cfc0/LICENSING.md).
- [FPF revision d325a051ac7b2bb37cd870f90b4ed8b2d0426e58](https://github.com/ailev/FPF/blob/d325a051ac7b2bb37cd870f90b4ed8b2d0426e58/LICENSING.md).
- [Engineering DPF Suite baseline used by the Software Operations profile](https://github.com/ailev/FPF/blob/453144eda2870a14d47fd9c066deeb0405eee86f/LICENSING.md).
- [Operations Management revision used in Software Operations for work admission and commitments](https://github.com/ailev/FPF/blob/f2bc67dd6f3d8525bc63965a98165abf59b48e2f/LICENSING.md).
- [FPF revision used for the Maintenance & Field Service profile and current method routes](https://github.com/ailev/FPF/blob/9d38fbfe4ce5b72d8fe05e839cbca0025a5b31cf/LICENSING.md).

Where the corpus reuses or adapts framework expression, that material retains its CC BY 4.0 attribution. AOM presents selected concepts in its own unit structure, explanations and constructed operations examples; it is not an unchanged copy or an official FPF publication. Unit source references and the [bibliography](corpus/bibliography.md) identify the relevant framework edition and use. The upstream grant does not relicense imported literature, separately credited material or repository tools, and citing FPF does not by itself determine the license of an independently authored work.

The [CC BY 4.0 legal code](LICENSES/CC-BY-4.0.txt) is supplied unchanged from [Creative Commons](https://creativecommons.org/licenses/by/4.0/legalcode.txt), including its disclaimers.

The Software Operations guide (OM.G09) is Anna Lubenchenko's English adaptation of her *Software Operations — Engineering Suite Application Profile* 1.3.0 and *Software Operations DPF* 0.2.0, which draw on Anatoly Levenchuk's Engineering DPF Suite. AOM selected the management decisions, wrote the examples and connected them to its own methods. The bibliography identifies the framework editions and the contribution of each source. [Software Operations profile and domain patterns](corpus/bibliography.md#software-operations-profile-and-domain-patterns).

## Books and other source works

The [bibliography](corpus/bibliography.md) preserves author, title, edition and source locators for the methods discussed in the corpus. Their copyrights and any separate asset credits remain with their respective rights holders. The package does not include book scans, extracted source-book chapters, course materials, participant recordings or private research maps. Original AOM explanations and calculations remain distinct from the expression of the works they cite.

## Installed dependencies

[DEPENDENCIES.json](DEPENDENCIES.json) lists the serving and optional authoring dependencies with license expressions, exact-version PyPI metadata and upstream locations. Recipients install those dependencies from the requirements files. The package contains no wheels, virtual environment, interpreter, container image or bundled native libraries.

The inventory describes the declared Python dependencies. It is not a complete inventory of components compiled into every platform-specific wheel. Redistributing an installed environment or binary bundle requires preserving the applicable component licenses and notices, including covered-source obligations where relevant. Such a bundle is outside this source package.

The human reader uses [markdown-it-py 4.0.0](https://pypi.org/project/markdown-it-py/4.0.0/) and [mdurl 0.1.2](https://pypi.org/project/mdurl/0.1.2/), both MIT-licensed dependencies installed separately. The reader disables raw HTML and embedded images and validates link destinations. See the [bounded dependency review](docs/reading-dependency-review.json).
