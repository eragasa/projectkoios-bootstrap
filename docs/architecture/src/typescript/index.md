# TypeScript source architecture

**Status:** Current

Reusable TypeScript source uses `typescript/src/`; tests use
`typescript/tests/`. Application composition uses `typescript/apps/` and keeps
its own package, compiler, browser-build, and test configuration.

## Namespaces

- [`projectkoios`](projectkoios/)
