# Python source-mirrored test-layout verification

## Scope

This is a common Bootstrap coordination check for new, copied, or renamed
Python class-owned, artifact-owned, and package-export test modules in Project
Koios owner repositories. Each agent performing applicable Python work runs it
against the exact base and head revisions for that repository.

It supplements the owner repository's accepted contracts, `AGENTS.md`,
`pyproject.toml`, maintained commands, and the Project Koios Python test policy.
It does not create a second semantic test policy or replace owner-specific test,
lint, type, package, numerical, scientific, or review requirements.

## Source-mirrored convention

For a production module:

```text
python/src/<package>/<subpackage>/<modulename>.py
```

class and public-method tests use a directory named for the production module:

```text
python/tests/<package>/<subpackage>/<modulename>/
  test__ClassName__methodname.py
  test__ClassName__methodname__slugname.py
```

The optional `slugname` is a concise snake-case facet. When a meaningful
public-construction contract is tested, use the method token `constructor`
rather than `init` or `__init__`. Do not add an empty production constructor or
a no-op constructor test merely to satisfy the filename convention.

A package export test lives directly at the mirrored package directory:

```text
python/src/<package>/<subpackage>/__init__.py
python/tests/<package>/<subpackage>/test__init__exports.py
```

For example:

```text
python/src/example/calculators/dft/pw/calculator.py
python/tests/example/calculators/dft/pw/calculator/
  test__PlaneWaveCalculator__execute.py
python/src/example/calculators/__init__.py
python/tests/example/calculators/test__init__exports.py
```

Evidence categories including `software_verification`,
`numerical_verification`, `scientific_validation`, and
`uncertainty_quantification` are pytest markers and declaration metadata. They
are not test-directory layers.

An artifact-owned test uses repository vocabulary and lives at the mirrored
source package directory:

```text
python/src/<package>/<subpackage>/
python/tests/<package>/<subpackage>/test__artifact_name.py
```

The check requires that the mirrored source package contains a tracked file at
the selected head revision. The owner repository and shared Python test policy
still determine whether a schema, command, fixture family, wire contract,
dependency rule, or cross-object agreement is a legitimate primary artifact;
path conformance alone cannot establish that ownership.

## Required command

Run the explicit-input, read-only verifier from Bootstrap:

```bash
./scripts/verify-python-test-layout \
  --repository /absolute/path/to/owner-repository \
  --base-ref <exact-base-ref> \
  --head-ref <exact-head-ref> \
  --source-root python/src \
  --test-root python/tests
```

Repositories using another accepted package layout pass their actual roots,
for example `--source-root src/python --test-root tests`. The command resolves
both refs to exact commit identities and reports them with the result.

A repository may separately adopt the optional convention against ordinary
single-leading-underscore module names:

```bash
./scripts/verify-python-test-layout \
  ... \
  --forbid-leading-underscore-modules
```

That option does not prohibit Python special files such as `__init__.py` or
`__main__.py`. Without the option, `_calculator.py` and similar ordinary module
names are not rejected by this layout check. Renaming a module remains an owner
change and must preserve supported package imports where required; package
surface behavior is verified separately through `test__init__exports.py`.

## Applicability and migration boundary

The verifier checks only added, copied, and renamed-to paths between the exact
base and head commits. It deliberately ignores modified pre-existing test
paths, so adopting the check does not authorize a repository-wide legacy
rewrite. An owner may separately authorize a bounded migration.

Run the check when a slice adds, copies, or renames:

- a class-owned Python test module;
- an artifact-owned Python test module;
- a package export test;
- a production module when the owner enables the optional leading-underscore
  rule; or
- a test path previously organized by evidence category rather than source
  ownership.

A result with no applicable changed paths is a pass for this structural target,
not evidence that the changed behavior has adequate tests.

## Representative failures

| Noncompliant path | Reason |
|---|---|
| `python/tests/example/calculators/dft/pw/test__PlaneWaveCalculator__execute.py` | Missing the `calculator/` module-name directory. |
| `python/tests/software_verification/example/calculators/dft/pw/calculator/test__PlaneWaveCalculator__execute.py` | Evidence class is a marker, not a path layer. |
| `python/tests/example/calculators/dft/pw/calculator/test__PlaneWaveCalculator.py` | Class-owned filename omits the public method token. |
| `python/tests/example/calculators/__init__/test__init__exports.py` | Export test belongs at the mirrored package directory, not an `__init__/` directory. |
| `python/tests/example/calculators/test_exports.py` | New artifact tests use `test__artifact_name.py`. |
| `python/tests/example/missing/test__wire_contract.py` | Artifact test does not mirror an existing source package. |

The maintained synthetic fixture is under
`python/tests/fixtures/python-test-layout/`. Its calculator source raises if
imported, proving the verifier uses Git path evidence without importing or
executing production or fixture code.

## Outcome and evidence limits

The command exits with:

- `0` when every applicable changed path conforms;
- `1` when structural findings exist; or
- `2` when explicit inputs or Git evidence are invalid.

A pass establishes only source-mirrored path shape for the inspected revisions.
It does not establish test ownership semantics, oracle independence, behavioral
coverage, marker/declaration validity, calculator execution, software
correctness, numerical verification, scientific validity, release readiness,
or production adoption.
