# Adapter and integration boundaries

Project Koios bootstrap uses the adapter taxonomy incubated in
[`projectkoios-frankenstein` at `88ee1733`](https://github.com/eragasa/projectkoios-frankenstein/blob/88ee17332a5fdf0fddceedf8e08cbd55968cf8d7/docs/architecture/adapters/index.md).
The corresponding
[architecture](https://github.com/eragasa/projectkoios-frankenstein/blob/88ee17332a5fdf0fddceedf8e08cbd55968cf8d7/docs/architecture/adapters/architecture/index.md),
[specification](https://github.com/eragasa/projectkoios-frankenstein/blob/88ee17332a5fdf0fddceedf8e08cbd55968cf8d7/docs/architecture/adapters/specifications/index.md),
and
[tests](https://github.com/eragasa/projectkoios-frankenstein/tree/88ee17332a5fdf0fddceedf8e08cbd55968cf8d7/tests/projectkoios/frankensteins/adapters/base)
are the extraction source.

An **adapter** is a nominal boundary role. It deliberately has no generic
`adapt()` or `execute()` method.

- A **binding** adapts imported or deliberately vendored code. It owns
  dependency API translation and dependency identity, but grants no authority
  to invoke an external application or service.
- An **integration** adapts an external application or service. It owns
  executable or service selection, typed requests and results, bounded external
  effects and failures, artifacts, and external-version evidence.
- An integration may contain a binding through composition. It does not inherit
  from the binding or collapse both authorities into one hybrid role.

The bootstrap-local nominal classes live in
`projectkoios.bootstrap.adapters.base`. Provider behavior belongs beneath
`projectkoios.bootstrap.integrations.<provider>`. Shared package levels do not
re-export every implementation class; a provider leaf may expose an intentional
facade.

This extraction does not claim that bootstrap owns the eventual Project Koios
product-wide adapter taxonomy. The local classes bound coordination-harness
integrations while the source taxonomy remains incubated. Product adapters and
architecture still route to their owning repositories.

## Workflow contract evidence

The [Workflow external-effect adapter contract](src/python/projectkoios/bootstrap/integrations/workflow/external-effect-contract/)
is architecture/test-only compatibility evidence. It verifies a disposable fake
Bootstrap facility adapter against one exact Workflow source tree without adding
a production Workflow dependency or a Bootstrap Workflow-state authority. Run
it only with an explicit clean Workflow worktree:

```sh
./scripts/verify-workflow-external-effect-contract \
  --workflow-root /path/to/exact-workflow-worktree
```

The verifier accepts only local source revision
`9eb117dea3595a106e14673306b049bac82a18e5` and tree
`9a10fce553c365f1e8e9323f6521afa341f98aa2`, the content witness for merged
Workflow revision `46c1796ef6ecc7b186018bcfeb347a6dff981914`. It strips ambient
pytest/plugin controls, requires an exact four-test JUnit report, redirects
bytecode and pytest caches outside both repositories, and rechecks the source
identity and clean worktree after execution. It performs no fetch, ref update,
Workflow write, production effect, or protected operation.
