---
name: xcraft
description: Build and check the packages of xcp-ng-dist with xcraft, keeping xcraft.builds and xcraft.lock right in each commit. Use when changing, updating, importing or reverting a package, after changing a package others are built against, when updating upstream packages, or when resolving a conflict in xcraft.builds.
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
  packages they build with. Both must be up to date in each commit that changes a package: build before each commit,
  and commit both files with the change, not in a later commit of the branch.
- A package reported as "cached" already has a build of this state. The builds of master are fetched from the remote
  storage, not rebuilt.
- `build -n` shows what would be built, and how long it took; `--nocheck` skips the `%check` of the specs while
  iterating.
- On a failure, `uv run xcraft log <pkg>` shows the build log, and `uv run xcraft shell <pkg>` opens its build
  environment, where `rpmbuild -ba SPECS/<spec>` builds it.
- `uv run xcraft lint <pkg>` checks the spec and the binary packages with rpmlint.
- Before pushing, check as CI does: `uv run xcraft build --ids --locked` fails when `xcraft.builds` isn't the one of the
  commit, without building; `uv run xcraft build --locked` also fails when a build changes `xcraft.lock`.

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

xcraft rebuilds the packages built against a changed package: `uv run xcraft graph <pkg> --dependents` lists them.
It compares each rebuild with the build of master, and reuses that build by itself when they are the same, as "rebuild
matched +b2, reusing +b2" says.

While iterating, build and test only the changed packages, with what they need, not the packages built against them:

```sh
uv run xcraft repo --vm --upgrade <pkg>...         # on the test VM
uv run xcraft boot --unattended --fast <pkg>...    # a partial ISO: the other packages are their latest builds
```

`xcraft iso <pkg>...` makes the same partial ISO. Then, before committing, build all the packages, those built against
the changed ones included, with `uv run xcraft build`: xcraft checks that their rebuilds are the same.

`uv run xcraft reuse <pkg>...` keeps their builds without rebuilding them, to ship a change fast, without waiting for
that check: only when asked to, and say why in the commit message. The weekly Reproduce workflow of master builds them
again, and fails when a rebuild differs.

Order the commits of a branch so that a package changes before those built against it, like sm before xapi:
otherwise, the commit changing sm makes xapi outdated again, and xapi builds twice. Reordering them later makes
conflicts in `xcraft.builds`. `uv run xcraft graph <pkg> --dependents` lists the packages built against a package.

## Conflicts in xcraft.builds

Don't edit it by hand, nor take one side: xcraft drops the packages of its conflicts, of git or jj, and numbers them
again. Resolve the other files, then number the builds again, without building:

```sh
uv run xcraft build --ids
```

Then reuse the builds that master reused, by naming the packages: `xcraft reuse <pkg>...`. Check that no `requires`
line was lost, and that `uv run xcraft build --ids --locked` passes. Build the packages only to test them.

## Reverts

A revert brings back the build IDs of before the change, lower than those of the reverted builds, which `--locked`
refuses: number them again in the revert, without building.

```sh
git revert --no-commit <commit>
uv run xcraft build --ids
git commit
```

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
