# Python source architecture

**Status:** Current

Python source uses the language-first root `python/src/`; tests use
`python/tests/`. The package and test trees preserve the `projectkoios`
namespace where ownership overlaps.

## Namespaces

- [`projectkoios`](projectkoios/)
