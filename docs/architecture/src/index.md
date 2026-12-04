# Bootstrap source architecture

Source architecture pages document implementing code by language and namespace.
They explain nontrivial symbols, data structures, control flow, lifecycle,
algorithms, failure behavior, security boundaries, and mapped tests in more
detail than local docstrings can provide.

The tree is intentionally sparse. A package, module, or class receives its own
page only when it owns substantial invariants or behavior. Source pages link to
the capabilities they implement and must not duplicate end-to-end capability
prose.

## Languages

- [Python](python/)
- [TypeScript](typescript/)

Both language trees mirror the `projectkoios` namespace where concepts overlap.
They do not require placeholder parity for language-specific implementation.
