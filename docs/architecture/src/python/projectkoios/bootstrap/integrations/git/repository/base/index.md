# `projectkoios.bootstrap.integrations.git.repository.base`

**Status:** Current

**Source:** `python/src/projectkoios/bootstrap/integrations/git/repository/base.py`

## Responsibility

`GitRepository` is Bootstrap's Git specialization of
`projectkoios.repository.base.Repository`. The generic fields carry logical
repository name and optional remote URL. The specialization adds the absolute
Git common directory shared by every associated worktree.

GitHub identity and a configured remote name are deliberately separate. A Git
repository can exist without GitHub, and one operation can select a remote
without changing logical repository identity. Branch-migration requests carry
those operation- and host-specific values explicitly.

Direct construction validates nonempty logical names, optional text URL type,
and an absolute `pathlib.Path` common directory. Live worktree factories in
`integrations.git.worktree.base` resolve and validate the common directory from
`.git` and `commondir` metadata.

## Generic foundation

Bootstrap pins Project Koios commit
`48353c3015fa19d3e4f4c3175fd51b318d0f34c7`, published on
`origin/migration/generic-python-foundation`. That commit owns the canonical
`Repository` and `RepositoryWorktree` data objects. Bootstrap adds only the
Git-specific fields and validation it owns.

## Tests

- `python/tests/projectkoios/bootstrap/integrations/git/repository/test__GitRepository.py`
