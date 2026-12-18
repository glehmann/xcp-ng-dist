---
name: xcraft
description: Build and check the packages of xcp-ng-dist with xcraft, keeping xcraft.lock right in each commit, and xcraft.builds at the top of the branch. Use when changing, updating, importing or reverting a package, after changing a package others are built against, when updating upstream packages, or when resolving a conflict in xcraft.builds.
---

# xcraft

Run it with `uv run xcraft`, in the version `pyproject.toml` pins. `uv run xcraft <command> --help` documents each
command. For installations and tests on a VM, see the [installer-vm skill](../installer-vm/SKILL.md).

## Build each commit

```sh
uv run xcraft status             # what is not ready, without building
uv run xcraft build <pkg>...     # the packages, and what they need first
```

- `build` updates `xcraft.builds`, the build IDs and the requirements of the packages, and `xcraft.lock`, the upstream
  packages they build with.
- `build -n` shows what would be built, and how long it took; `--nocheck` skips the `%check` of the specs while
  iterating.
- On a failure, `uv run xcraft log <pkg>` shows the build log, and `uv run xcraft shell <pkg>` opens its build
  environment, where `rpmbuild -ba SPECS/<spec>` builds it.
- `uv run xcraft lint <pkg>` checks the spec and the binary packages with rpmlint.
- CI builds with `uv run xcraft build --locked`, which fails when a build changes `xcraft.lock`.

## Iterate on a package

While iterating, build and test without what a final build needs, then build normally before committing:

```sh
uv run xcraft build --nocheck <pkg>               # without the %check tests of the spec
uv run xcraft build --dune-cache <pkg>            # with the cache of dune, for the OCaml packages, like xapi
uv run xcraft repo --vm --upgrade --nocheck <pkg>  # the same builds, on the test VM
```

- `--nocheck` works with `build`, `repo`, `iso` and `boot`. Its builds are marked: a build without it makes them again,
  with the tests, and they are never pushed.
- `--dune-cache` builds never match those of master, so they never reuse them.

`xcraft link` and `xcraft patchset` take the git clone of a packaged project. These clones are often next to this
checkout, like `../xen-api` or `../host-installer`: look there before cloning one.

To change the code of a project, rather than the spec or the patches, link the package to the git tree of the project.
Each build then takes the files of the tree as they are, committed or not, and only compiles what changed:

```sh
uv run xcraft link ../xen-api --package xapi   # named after the repository without --package
uv run xcraft build --nocheck xapi             # as many times as needed, after each edit of the tree
uv run xcraft repo --vm --upgrade --nocheck xapi
uv run xcraft unlink                           # done: back to the archive and patches of the package
```

- `uv run xcraft link` alone lists the linked packages.
- The builds of a linked package never change `xcraft.builds`, and are never pushed.
- Use `--nocheck` always or never with a linked package: its build tree is kept from one build to the next, with what
  the tests left in it. `uv run xcraft clean <pkg>` removes that tree.

To ship the change, turn the commits of the project's branch into the patches of the package, with the repository
of the project on that branch:

```sh
uv run xcraft patchset ../xen-api --package xapi --base v26.4.0   # --base: the tag of the version by default
```

`patchset` replaces the patches it exported before, numbered from 1000, and checks that `%prep` applies them. Then
unlink the package, build it, and commit the patches with `xcraft.builds` and `xcraft.lock`.

`patchset` also lists the patches added, removed and updated since master in the changelog entry of the branch. When
the branch hasn't bumped the release yet, it bumps it, making that entry: that is the bump of the branch. `-m` gives the
entry its line; `--no-bump` doesn't bump, and lists nothing then.

## Packages built against a changed one

- Iterate with `repo`, `iso` or `boot` on the changed packages, which don't rebuild those built against them, then run
  `uv run xcraft build` before committing: it rebuilds them, and keeps the builds of master their rebuilds match.
- `uv run xcraft reuse <pkg>...` keeps their builds without that check, to ship fast: only when asked, saying why in
  the commit message.
- Change a package before those built against it, like sm before xapi, or they build twice.

## Conflicts in xcraft.builds

Don't edit it by hand: resolve the other files, run `uv run xcraft build --ids`, and follow its hints.

## Previews

On a preview, `preview/<name>`, or a branch of one, bump and write changelog entries as on master: only the build IDs
differ, numbered after master's build of the same release, `+b42.0.qcow2.3`, or `+b0.0.qcow2.1` for a release master
never built. xcraft tells the preview by its `xcraft.toml`, which declares it with `preview = "<name>"`: `uv run xcraft
branch preview <name>` starts the branch from master with that setting. A merge of master into a preview: `uv run
xcraft resolve` for the specs, then `uv run xcraft build --ids`, as for any conflict in `xcraft.builds`, keeping the
setting. Never merge a preview into master: `--locked` refuses the setting there, and its build IDs. A change of the
preview lands on master by a branch of master, numbered there by `uv run xcraft build --ids`.

## Upstream packages

```sh
uv run xcraft lock --update <pkg>...     # to the latest versions all the architectures have; all without <pkg>
uv run xcraft contents --diff master     # the upstream packages added or removed since master
uv run xcraft contents --why <pkg>       # what pulls a package in
```

Commit `xcraft.lock` with the change needing it, and name a new upstream package pulled in, and why, in the commit
message.

## Versions and new packages

- `uv run xcraft bump <pkg> --version <v>` updates a package to a new version, with the archive of its `Source0`.
- `uv run xcraft import <pkg>` imports the history of a package from `xcp-ng-rpms/<pkg>` as the branch
  `import/<pkg>/master`. Merge it with a merge commit, `git merge import/<pkg>/master`, to bring a new package, which
  must not be in `base/` before. Never rewrite the import branches, by a rebase, an amend, a squash or a signature:
  they only move forward, shared with the others.
