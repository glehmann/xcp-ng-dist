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

## Commits

- **One commit per package and per change.** A change touching two packages makes two commits, each building on its
  own; a move of code and its fixes make separate commits, the move first, unchanged.
- **Start new branches from master.**
- **Update `xcraft.builds` and `xcraft.lock` in each commit** that changes a package, not only in the last commit of the
  branch: build the changed packages before committing, and commit both files with the change. Each commit must build
  from its own state, and pass `uv run xcraft build --ids --locked`, as CI checks.
- **Never rewrite the `import/*` branches**, which `xcraft import` makes: no rebase, amend, squash or signature. They
  only move forward, and a merge commit brings them into master.
