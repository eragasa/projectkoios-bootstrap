# Project Koios Bootstrap Python library

The Python package provides the repository-local Project Koios bootstrap
coordination, inspection, and bounded harness candidates.

Source is under `src/projectkoios/bootstrap/`; tests are under
`tests/projectkoios/bootstrap/`.

The package consumes shared serialization contracts from Project Koios at the
immutable commit pinned in `pyproject.toml`. Bootstrap-specific repository and
Git objects extend those contracts rather than copying them locally.

An installed environment exposes bounded console process control:

```bash
projectkoios-bootstrap console start
projectkoios-bootstrap console stop
```

The commands manage only the repository-local loopback OpenUI console and store
no durable task or preview state.
