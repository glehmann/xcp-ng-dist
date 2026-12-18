# Agent instructions

See the [README](README.md) for the layout of the repository. Build and test with xcraft, as the
[xcraft skill](.agents/skills/xcraft/SKILL.md) explains; for installation tests in a VM, see the
[installer-vm skill](.agents/skills/installer-vm/SKILL.md).

## Releases and changelogs

- **Bump the release of a package once per branch**, in the first commit of the branch that changes it, with
  `uv run xcraft bump <pkg> -m "<entry>"`, or by hand. The next commits of the branch that change it don't bump it
  again: they add their line to the same changelog entry. xcraft gives each new build its own build ID, so test hosts
  install them without more bumps.
- **Changelog entries:** one short line per change, in the imperative, like "Start chronyd once the network is
  online". The details go in the commit message.

## Previews

A preview, `preview/<name>` like `preview/qcow2`, gives users a feature before its release. It starts from master,
takes master by merges, and is developed as master is: bumps, changelog entries and pull requests. Only its build IDs
differ, `+b<n>.0.<name>.<c>`.

- **Start a preview with `uv run xcraft branch preview <name>`**: it makes `preview/<name>` from master, with
  `preview = "<name>"` in `xcraft.toml`, which tells xcraft to number its builds as the preview's.
- **Start the branches of a preview from it**, and target it with their pull requests.
- **Merge master into it**, then resolve with `uv run xcraft resolve` and `uv run xcraft build --ids`: the entries of
  the preview go above master's, and those master has too are master's.
- **Never merge a preview into master**, which `--locked` refuses, for its setting in `xcraft.toml`. Its changes land
  there by branches of their own, numbered for master by `uv run xcraft build --ids`: the same branch merged into
  both, or a copy of the preview's commits on a branch of master.

## Commits

- **One commit per package and per change.** A change touching two packages makes two commits, each building on its
  own; a move of code and its fixes make separate commits, the move first, unchanged.
- **Start new branches from master.**
- **Update `xcraft.lock` in each commit** that needs other upstream packages, with the change needing them: each commit
  must build from its own state.
- **Update `xcraft.builds` at the top of the branch**, with `uv run xcraft build --ids`. The commits before may leave it
  behind, to keep them readable. The head of the branch must pass `uv run xcraft build --ids --locked`, which CI checks,
  and which the `pre-push` hooks of `.pre-commit-config.yaml` check before pushing.
- **Never rewrite the `import/*` branches**, which `xcraft import` makes: no rebase, amend, squash or signature. They
  only move forward, and a merge commit brings them into master.
