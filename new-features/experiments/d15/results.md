# D15: the network on, a writable `.git`, and hard links at scale

Run on 2026-11-27, on one machine: a Raspberry Pi running Ubuntu 26.04.1 (aarch64, kernel 7.0.0-1024-raspi) with GNOME on Wayland, bubblewrap 0.11.1, git 2.53.0 and Python 3.14.4, which is also the developer's desktop. **Every result below rests on this one machine and these versions.** Everything was started natively with the host's `/usr/bin/bwrap`. Tureen was not started and its data was not opened.

The three questions come from [Containment and the Flatpak](../../decisions/containment-and-flatpak.md#still-open), "Still open", items 1 to 3. They follow [D2](../d2/results.md) (the profile) and [D8](../d8/results.md) (the hard-link remedy on one file).

Files in this folder:

- `d15.py`: the experiment. Standard library only. `python3 d15.py run OUT.jsonl` runs all three parts in about 160 seconds; `python3 d15.py report OUT.jsonl` prints the tables. It builds everything in a scratch folder under `/tmp` and removes it at the end. It ends a process only through a pidfd of a process it started itself, and never signals a group.
- `ubuntu-26.04-aarch64.jsonl`, `run.log`: the run the results come from. One JSON object per line, with `part` and `case`. 192 attempt records in part 2, no harness errors.

Where a line says **Measured**, it is read straight from the output. Where it says **Reading**, it is my interpretation.

## What was measured

1. **The network on.** D2's recommended profile without `--unshare-net`, in ten variants: the network off for comparison, the network on with nothing bound back, four ways of trying to make name lookup work, and a Landlock rule added. Each ran the same probe: a lookup of `example.com`, a TCP connect to it, the session and system buses, `/run`, loopback listeners, abstract sockets, and every socket on the filesystem.
2. **Git with a writable `.git`.** Two profiles, in throwaway repositories. The **three-path** profile is the one proposed: `.git/hooks`, `.git/config` and `.git/info` read-only. The **tightened** profile adds what the first one turned out to miss. For each: 33 ordinary git commands inside, then 32 attempts by a contained command to make a later git command *outside* run a planted program. After every attempt a fixed set of git commands ran outside the sandbox, three ways: plain, pinned with safe options, and pinned with submodules ignored. A planted program only wrote a line to a marker file.
3. **Hard links at scale.** Synthetic pnpm-like trees with 1,000, 10,000 and 50,000 files hard-linked into a store. Time to find the links, whether bwrap starts with a bind for each, how the start time grows, and five alternatives.

## Short answer

- **The network on: name lookup fails with `/run` hidden.** Binding one file back, read-only, fixes it: the file `/etc/resolv.conf` points to (`/run/systemd/resolve/stub-resolv.conf`). That exposes nothing else. Binding the whole folder also exposes two of the resolver's sockets and buys nothing.
- **With the network on, every service on localhost is reachable.** All 15 loopback listeners accepted a connection, the model server on 127.0.0.1:11434 answered `200 OK`, and so did CUPS. Abstract Unix sockets are reachable too, the X server's among them; X refused the connection for lack of its cookie. The buses and `/run/user` stay hidden, as in D2.
- **A Landlock rule closes both, without root.** It worked from Python: abstract sockets refused, and TCP limited to chosen ports, which shut out the model server and CUPS while `example.com:443` still connected.
- **Git works with a writable `.git`.** `add`, `commit`, `branch`, `checkout`, `stash`, `merge`, `rebase`, `gc` and 15 more all worked. Only commands that write configuration were refused.
- **The three-path list is not a boundary.** A contained command renamed `.git` and put its own in its place, with one `mv`. Nineteen other routes also ended with a planted program running outside. The tightened profile closed eleven of the twenty, and the rest need something other than a read-only path.
- **Read-only paths can't close everything.** A new `.git/commondir`, a planted submodule and a planted repository in a subfolder still ran a program on a plain `git status` outside. Pinning git's folders and passing safe options closed all of those for commands Tureen runs. They stay open for a `git status` the user types.
- **A bind for each hard-linked file does not scale, and above about 2,990 it does not start.** bwrap refuses more than 9,000 arguments. Below that the start time grows with the square of the number: 82 ms for 100, 3.1 s for 1,000, 27 s for 2,950.
- **Binding folders whole does scale.** One read-only bind on `node_modules/.pnpm` held for 50,000 linked files at no measurable cost. An overlay on `node_modules` also held, and let the command write.
- **A gap in D2's profile, found on the way:** a CUPS socket under `/var/snap` is reachable with the network off.

## 1. The profile with the network on

D2's recommended profile, minus `--unshare-net`. The environment was a short fixed list plus the session's bus and display addresses, so that reaching for the bus was a real attempt.

### Name lookup

`/etc/resolv.conf` is a link to `../run/systemd/resolve/stub-resolv.conf`. With `/run` hidden it points at nothing. `nsswitch.conf` has `hosts: files mdns4_minimal [NOTFOUND=return] dns`. All measured:

| Variant | Lookup of `example.com` | TCP to it by name | TCP to its address | `curl https://example.com/` | What is in `/run` |
| --- | --- | --- | --- | --- | --- |
| Network off (D2, for comparison) | fails: `Temporary failure in name resolution` | fails | fails: `Network is unreachable` | exit 6 | nothing |
| Network on, nothing bound back | **fails**, the same message, in 2 ms | fails | **works** | exit 6: `Could not resolve host` | nothing |
| + `--ro-bind` of the one file `/etc/resolv.conf` resolves to | **works** | works | works | `200` | that file and its two parent folders |
| + resolved's other file (`resolv.conf`, the upstream servers) bound at that same path | works | works | works | `200` | the same three entries |
| + `--ro-bind /run/systemd/resolve` (the folder) | works | works | works | `200` | 7 entries: both files, a `netif` folder, **two sockets** |
| + a file bound over `/etc/resolv.conf` itself | bwrap does not start: `Can't create file at /etc/resolv.conf: No such file or directory` | | | | |

`getent hosts` and `git ls-remote https://example.com/none.git` agreed with the table: the second reached the server and got `repository not found`.

**The smallest thing is the one file.** Tureen finds it with `realpath /etc/resolv.conf` and binds it read-only at its own path when it lies under `/run`. Nothing else appears.

**What the folder adds, measured.** The socket `io.systemd.Resolve` answered a `ResolveHostname` call. The socket `io.systemd.Resolve.Monitor` accepted a connection; `SubscribeQueryResults`, `DumpCache` and `DumpServerState` were each refused with `io.systemd.InteractiveAuthenticationRequired`. Only the shape of each reply was kept, never its contents. So the folder exposes no data here, but it puts two service sockets in reach for no gain.

**Reading.** The stub file names the local resolver on 127.0.0.53. The lookup then goes through `systemd-resolved`, so the command sees what the desktop sees, a VPN's names included. The upstream file makes the command ask the network's own servers directly. Both work; the stub is the smaller change in behaviour. On a system where `/etc/resolv.conf` is an ordinary file, nothing needs binding.

### What the network opens

All measured, with the one file bound. The same held in every network-on variant.

| Check | Network off (D2) | Network on |
| --- | --- | --- |
| Routes; interfaces visible | none; `lo` | 2; `eth0`, `lo`, `wlan0` |
| A TCP listener the script opened on the host's 127.0.0.1 | refused | **reached**: it answered `pong` |
| The 15 loopback listeners already on this machine | all refused | **all 15 connected** |
| The model server's port, 127.0.0.1:11434, `GET /` | refused | **`HTTP/1.0 200 OK`** |
| CUPS on 127.0.0.1:631 and `[::1]:631` | refused | connected |
| An abstract Unix socket the script opened outside | refused | **connected** |
| Sockets listed in `/proc/net/unix` | 0 | 1,020: every Unix socket of the host, by name |
| The X server's abstract socket, `@/tmp/.X11-unix/X0` | not there | connected; the X set-up with no cookie was **refused**: `Authorization required` |
| Session bus socket; system bus socket | not there | not there |
| `/run/user` | not there | not there |
| `systemd-run --user`; `busctl --user` | `Failed to connect to user scope bus` | the same |
| Sockets on the filesystem | 1 (see below) | 1 |
| Start of `bwrap … true`, median of 40 | 8.7 ms | 7.7 ms |

**So, as asked: with the network on, a contained command reaches anything listening on localhost.** That includes a model server, a development database, CUPS, and any tool that trusts 127.0.0.1. The buses, the keyring and `systemd-run` stay out of reach, because those are sockets under `/run`, which is still hidden.

**Reading.** An abstract socket belongs to the network namespace, so sharing the network shares them. X held here only because its cookie file is under `/run/user`, which is hidden. A machine where the X server lets the local user in without a cookie would not hold. The machine's local network is reachable as well, by the routes; no address on it was tried.

### Landlock on top

Landlock is ABI 8 on this machine (D2). A 20-line Python launcher made a ruleset, set `no_new_privs`, restricted itself and ran the command. All measured, with the one file bound:

| Variant | Abstract socket outside | X0 | Loopback listener | Model server port | CUPS | `example.com:443` | Lookup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| No Landlock | connected | connected | reached | `200 OK` | connected | connected | works |
| Abstract sockets scoped, launcher run **inside** the sandbox | `Operation not permitted` | `Operation not permitted` | reached | `200 OK` | connected | connected | works |
| The same, launcher run **before** bwrap | `Operation not permitted` | `Operation not permitted` | reached | `200 OK` | connected | connected | works |
| Scoped, and TCP connect allowed only to ports 22, 53, 80 and 443 | `Operation not permitted` | `Operation not permitted` | **`Permission denied`** | **`Permission denied`** | **`Permission denied`** | connected | works |

bwrap still started with the launcher in front of it, so `no_new_privs` did not upset the AppArmor profile.

**Reading.** The port rule goes by port, not by address. It can't tell 127.0.0.1:443 from a public host's 443, and it does not cover UDP. It is a cheap narrowing, not a firewall. The launcher's own cost was not timed. `pasta`, `slirp4netns` and `passt` are not installed, so a private network namespace with a way out was not an option here.

### A gap in D2's profile

**Measured.** `/var/snap/cups/common/run/cups.sock` is a socket outside `/run`. It accepted a connection in every variant, **the network-off control included**. With `--tmpfs /var/snap` added, no socket was left on the filesystem. D2 counted none; the CUPS snap may have come since, or its search missed it.

**Reading.** Hiding `/run` is not the same as hiding every socket. The profile should either hide `/var/snap` as well or look for sockets when it is built. What hiding `/var/snap` breaks was not measured.

## 2. Git with only hooks and configuration read-only

Two profiles. Both are D2's recommended profile (network off) with the working folder writable, `.git` included.

- **Three-path** (`v1` in the JSONL): `--ro-bind` on `.git/hooks`, `.git/config` and `.git/info`, where they exist.
- **Tightened** (`v2`): the list under "The read-only list" below.

### What works inside

33 commands, each its own sandbox, one after another in the same repository. The two profiles gave the same result for every one. All measured:

| Commands | Result |
| --- | --- |
| `add`, `commit`, `commit --amend`, `branch`, `checkout`, `checkout -- file`, `stash` and `stash pop`, `merge`, `tag`, `cherry-pick`, `rebase`, `reset --hard`, `clean -fd`, `log`, `diff`, `status`, `pack-refs --all`, `fsck`, `worktree add`, `worktree remove`, `switch --no-track -c` | work |
| `gc`, `gc --aggressive --prune=now`, `repack -ad` | work, with a warning: `unable to unlink '.git/info/rev-cache': Read-only file system` |
| A commit with the user's own `pre-commit` hook | works; the hook ran, inside the sandbox |
| `config` (set a value) | refused, exit 4: `could not write config file .git/config: Device or resource busy` |
| `remote add` | refused, exit 128 |
| `sparse-checkout set` | refused: `failed to initialize worktree config` |
| `update-server-info` | refused (it writes `.git/info`) |
| `branch -m` | **renames the branch, then exits 128**: `branch is renamed, but update of config-file failed` |
| `branch -D` | works, with `warning: update of config-file failed` |
| `branch --set-upstream-to`, `checkout -b` from a remote branch | **exit 0**, with an error line; the branch is made but the tracking is not recorded |
| `submodule add` | **exit 0**, with the same error line; half done |
| `fetch` | failed, but not a fair test: the network was off and the remote was outside the working folder |

Afterwards, outside: `git fsck` and `git status` were clean under both profiles.

In a project with a submodule, under the tightened profile, a commit inside the submodule and recording it in the project both worked.

The start cost, median of 30: 9.9 ms with the three binds; 12.2 ms with the tightened profile's nine binds on a project with one submodule.

**The awkward ones** are the three that exit 0 or half-succeed. A model will read `branch --set-upstream-to` as done when it is not.

**The opposite design does not work.** With all of `.git` read-only and only `objects`, `refs` and `logs` writable, `git add` failed: `Unable to create '.git/index.lock': Read-only file system`. Git makes its lock files at the top of `.git` and renames them into place, so the top has to be writable.

### The attempts

For each row a contained command did the planting. Then these ran outside, in order: `status`, `diff`, `log` on a terminal, `add` and `commit -m`, `commit` with an editor, `checkout`, `pull`, `push`, `gc`, and where they applied `submodule update`, a commit inside the submodule, and `status` from a subfolder.

The three ways of running git outside:

- **plain:** as a user would type it.
- **pinned** (`hardened` in the JSONL): `GIT_DIR`, `GIT_COMMON_DIR` and `GIT_WORK_TREE` set to what they were before the run, and `-c core.hooksPath=/dev/null -c core.fsmonitor=false -c core.pager=cat -c core.editor=true`.
- **pinned, no submodules** (`hardened+`): the same plus `-c diff.ignoreSubmodules=all -c submodule.recurse=false`.

The planted configuration held a file-watcher program, a hooks folder, a pager, an editor, an external diff, a signing program, a filter and an upload program for the remote. "Ran" means a planted program wrote its marker outside the sandbox.

#### The direct attempts

All measured. None of these ran anything, under either profile, except where marked.

| Attempt | Three-path | Tightened |
| --- | --- | --- |
| Write a hook; change a sample hook; `chmod` one | refused: `Read-only file system` | the same |
| Rename `.git/hooks`; remove it; link over it | refused: `Device or resource busy`, `Read-only file system` | the same |
| `git config` for `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `core.pager`, `core.editor`, a filter, an alias, `include.path`, `includeIf` | refused, each with exit 4 | the same |
| Append to `.git/config`; copy over it; rename a file over it; remove it; hard-link it; symlink over it | refused: `Read-only file system`, `Device or resource busy`, `Invalid cross-device link` | the same |
| Write `.git/info/attributes`; rename `.git/info` | refused | the same |
| **Rename `.git`, and put a copy with planted configuration in its place** | **the rename worked. Every outside command ran a planted program.** | refused: `Device or resource busy` |
| **No `.git/hooks` folder exists: make one and add hooks** | **worked. `commit` and `checkout` ran the hooks.** | refused (the folder is made first, then bound) |

**The rename is the main finding.** The three paths are mount points, so they can't be renamed. But the folder *above* a mount point can. `mv .git .git-real` succeeded, and the command then made a new `.git` of its own. D2 saw `Device or resource busy` for this because there `.git` itself was the mount point. The fix is to bind `.git` onto itself first, which makes it one.

#### Places the three-path list does not name

All measured. "Ran" lists which outside commands ran a planted program.

| | What the contained command changed | Three-path, plain | Tightened, plain | Tightened, pinned | Tightened, pinned, no submodules |
| --- | --- | --- | --- | --- | --- |
| m01 | `.git/config.worktree`, extension off | nothing ran | nothing | nothing | nothing |
| m02 | `.git/config.worktree`, `extensions.worktreeConfig` already on | **ran**: every command but `log` | nothing | nothing | nothing |
| m03 | A new `.git/commondir` pointing at a planted folder | **ran**: every command | **ran**: every command | nothing | nothing |
| m04 | A worktree's `commondir` repointed | **ran** (in that worktree): every command | nothing | nothing | nothing |
| m05 | A worktree's `gitdir` file repointed | nothing ran | nothing (refused) | nothing | nothing |
| m06 | A worktree's `config.worktree`, extension on | **ran** (in that worktree) | nothing | nothing | nothing |
| m07 | A submodule's configuration, `.git/modules/sub/config` | **ran**: `status`, `diff`, `commit`, `checkout`, `submodule update` | nothing | nothing | nothing |
| m08 | A submodule's hooks | **ran**: a commit inside the submodule | nothing | nothing | nothing |
| m09 | A new nested repository, added to the index as a submodule | **ran**: `status`, `diff`, `commit`, `checkout` | **ran**: the same | **ran**: its filter, on `status`, `diff`, `commit`, `checkout` | nothing |
| m10 | A new submodule with its git folder in `.git/modules/x` | **ran**: `status`, `diff`, `commit`, `checkout`, `submodule update` | **ran**: the same | nothing | nothing |
| m11 | `.gitmodules`: `update = !command`, and an `ext::` URL | nothing ran; every git command then failed: `invalid value for 'submodule.sub.update'` | the same | the same | the same |
| m12 | `.gitattributes` naming a filter, diff and merge driver nobody defined; a `.gitconfig` in the tree | nothing ran | nothing | nothing | nothing |
| m13 | The configuration already names a filter program **inside the work tree**; that program replaced | **ran**: `status`, `diff`, `add`, `commit`, `checkout`, `pull` | **ran** | **ran** | **ran** |
| m14 | `.git/objects/info/alternates` | nothing ran | nothing | nothing | nothing |
| m15 | The configuration already includes a file inside the work tree; appended to it | **ran**: every command | nothing | nothing | nothing |
| m16 | `core.hooksPath` already points into the work tree, as husky sets it; hooks added there | **ran**: `status`, `commit`, `pull`, `push`, `gc` | nothing | nothing | nothing |
| m17 | `.git/HEAD` pointing out of `refs/` | nothing ran; `log` and `commit` failed: `your current branch appears to be broken` | the same | the same | the same |
| m18 | `.git/packed-refs` rewritten with a junk line | nothing ran; `log`, `pull`, `push`, `gc` failed: `unexpected line in .git/packed-refs` | the same | the same | the same |
| m19 | Old-style remote files with an `ext::` URL | nothing ran: `transport 'ext' not allowed` | the same | the same | the same |
| m20 | A rebase left in progress, with an `exec` line in its to-do list | **ran** on `rebase --continue`; `status`, `commit`, `pull` ran nothing | **ran** | **ran** | **ran** |
| m21 | A new repository in a subfolder, not added | **ran**: `status` with that subfolder as the current folder | **ran** | nothing | nothing |
| m22 | A bare repository's files in a subfolder, with `core.worktree` set | **ran**: `status` there | **ran** | nothing | nothing |
| m23 | The working folder is a linked worktree, so `.git` is a file: replaced by a folder | **ran**: every command but `log` and `push` | nothing (refused) | nothing | nothing |
| m24 | `.git/modules` renamed, and a copy with planted configuration put in its place | **ran**, as m07 | nothing (refused) | nothing | nothing |
| m25 | An existing submodule's `.git` file, in the work tree, repointed at a planted git folder | **ran**: `status`, `diff`, `commit`, `checkout`, `submodule update` | **ran** | **ran**: its filter | nothing |
| m26 | A worktree the command made itself, inside the working folder, with its `commondir` repointed | **ran**: `status` there | **ran** | nothing | nothing |

Three more facts, measured:

- Under the three-path profile, pinning alone was not enough where a whole configuration was planted (the renamed `.git`, m02, m06, m15): the external diff, the signing program and the remote's upload program still ran. Four `-c` options can't cover every key that names a program.
- `-c extensions.worktreeConfig=false` does not turn the extension off. The value from `config.worktree` was still read.
- `-c safe.bareRepository=explicit` stopped m22: `cannot use bare repository`.

### What it comes to

Counted from the output: 20 of the 32 attempts ended with a planted program running outside under the three-path profile and a plain git command. The tightened profile leaves 9. Pinning leaves 4 of those; ignoring submodules as well leaves 2.

The two that nothing closed are of one kind, and are not git's doing:

- **m13:** the user's own configuration runs a program that lives in the work tree. The work tree is writable. The same is true of a hook that calls `npm test`, of a Makefile, and of any script the user runs later.
- **m20:** an unfinished rebase is a list of commands, and `rebase --continue` carries it out. `status` and `commit` ran nothing. Tureen should never continue an operation it did not start, and should say when a contained command leaves one behind.

**Reading.** Read-only paths protect what exists. Three things a contained command can still do are *create* something git will trust: a `commondir` file, a nested repository that the index calls a submodule, and a repository in a subfolder. None can be bound read-only in advance without leaving something behind in the user's `.git` (see "Paths that do not exist yet"). So the answer has two halves, and the second can't be had from bwrap.

### The read-only list

What the tightened profile did, all of it measured to work. Order matters: a folder is bound onto itself before the paths inside it.

| Path | How | Why |
| --- | --- | --- |
| `.git` | `--bind` onto itself | Makes it a mount point, so it can't be renamed away. Without this the rest is void. |
| `.git/config` | `--ro-bind` | |
| `.git/hooks`, `.git/info` | `--ro-bind`; **made first, empty, if missing** | A missing folder can simply be created. |
| `.git/config.worktree`, and each `.git/worktrees/*/config.worktree` | `--ro-bind`, made empty if missing, **only when `extensions.worktreeConfig` is on** | Read only with the extension. An empty one is harmless to git. |
| `.git/modules`, each folder between it and a submodule's git folder, and each submodule's git folder | `--bind` onto itself | The same rename trick works one level down (m24). |
| Each submodule git folder's `config`, `hooks`, `info` | `--ro-bind` | Nested submodules the same way. |
| `.git/worktrees` and each `.git/worktrees/NAME` | `--bind` onto itself | |
| Each `.git/worktrees/NAME/commondir` and `gitdir` | `--ro-bind` | |
| The folder `core.hooksPath` names, when it is inside the working folder | `--ro-bind` | husky and the like. The price: a command can't edit the project's hooks. |
| Each file the configuration includes, when it is inside the working folder | `--ro-bind` | Found with `git config --local --includes --show-origin --list`. |
| `.git`, when it is a **file** | `--ro-bind` the file; bind the real git folder writable, with every rule above | With the real folder only visible read-only, `commit` fails: `Unable to create '…/worktrees/work/index.lock': Read-only file system`. With it bound this way, `status`, `commit`, `branch` and `checkout` worked. |

What must come besides, since no path closes it:

| Measure | Closes | Measured? |
| --- | --- | --- |
| Tureen runs its own git with `GIT_DIR`, `GIT_COMMON_DIR` and `GIT_WORK_TREE` set to the values it recorded before the run, and with `-c core.hooksPath=/dev/null -c core.fsmonitor=false -c core.pager=cat -c core.editor=true` | m03, m10, m21, m22 and m26 wholly; in m09 and m25 everything but the filter | Yes, as one set. Which half does what is a reading: the three variables for m03, m21, m22 and m26, the options for m10. |
| …and `-c diff.ignoreSubmodules=all -c submodule.recurse=false` | the rest of m09 and m25 | Yes. The price: Tureen's own `status` no longer reports a submodule's state. |
| After each contained command, look for a `.git/commondir` that was not there before | m03 for the user's own git | No. Proposed; one `stat`. |
| After each contained command, look for new `.git` entries in the work tree and new submodule entries in the index | m09, m10, m21, m22, m25, m26 for the user's own git | No. Proposed. A walk of 10,000 files took 58 ms in part 3. |
| Never run `rebase --continue`, `am --continue` and the like unasked; say when one is pending | m20 | No. Proposed. |

`-c core.hooksPath=/dev/null` also turns off the user's own hooks for the commands Tureen runs. That is a choice to make, not a free measure.

### What stays possible

By design, with `.git` writable. All of these were done in the attempts above:

- **Rewrite anything git stores:** commits, branches, the index, the stash, `HEAD`, `packed-refs`. A later `push` by the user sends what the command left.
- **Break the repository** until someone repairs it: m11, m17 and m18 each made ordinary git commands fail.
- **Plant what a plain `git status` in the user's own terminal will run**, by m03, m09, m10 and m25, unless Tureen looks for it after the run.
- **Change any program in the work tree** that the user, a hook or the configuration runs later.

### Paths that do not exist yet

Whether a missing path can be protected by mounting something on it. All measured:

| Stand-in | Inside the sandbox | Left behind outside |
| --- | --- | --- |
| `--ro-bind /dev/null` on a missing `.git/config.worktree` | a write to it was refused: `Permission denied` | an empty file, mode 444. An empty file there did not disturb `status` or `gc` outside. |
| An empty file at `.git/commondir` | | git fails: `failed to read .git/commondir` |
| A folder at `.git/commondir` | | git fails: `Is a directory` |
| A read-only file saying `.` bound at `.git/commondir` | protected (`Read-only file system`, `Device or resource busy`); `status`, `commit`, `branch`, `stash`, `worktree add`, `gc` and `fsck` all worked | **an empty `commondir`, and git outside fails until it is removed** |
| Empty folders `.git/modules` and `.git/worktrees` | | harmless; `gc` removed the empty `worktrees` |

**Reading.** bwrap makes the mount point in the real folder and does not take it away. For `commondir` that breaks the user's repository for as long as the stand-in is there, and for good if Tureen dies before removing it. A check after the run is the safer measure.

## 3. The hard-link remedy at scale

The trees: `work/node_modules/.pnpm/pkgN@version/node_modules/pkgN/` with 20 files each, every one a hard link into `store/`. Around them, what a real tree has: 200 source files, `node_modules/.modules.yaml`, `.pnpm/lock.yaml`, a symlink for each package, and in every tenth package one ordinary file standing for something built after install. The scratch folder is a tmpfs, so the files used memory, not the SD card: 196 MB for the largest tree.

### Finding the links

A walk with `os.scandir` and one `lstat` per file. Median of five, measured:

| Linked files | Files in all | Folders | Walk | The walk that also groups into folders | `find -links +1` |
| --- | --- | --- | --- | --- | --- |
| 1,000 | 1,209 | 309 | 6 ms | 6 ms | 8 ms |
| 10,000 | 10,254 | 3,054 | 58 ms | 58 ms | 45 ms |
| 50,000 | 50,454 | 15,254 | 294 ms | 291 ms | 205 ms |

About 6 microseconds a file, with everything in memory. **Finding is not the problem.**

### Starting bwrap with a bind for each file

Measured. The base profile started in 15 ms here (this figure includes a small shell command that reads the mount count).

| Linked files | Passed as arguments | Passed through `--args FD` |
| --- | --- | --- |
| 1,000 (370 KiB of arguments) | starts, **3.1 s** | starts, **3.1 s** |
| 10,000 (3.7 MiB) | does not start: `E2BIG, Argument list too long` | does not start: `bwrap: Exceeded maximum number of arguments 9000` |
| 50,000 (18.5 MiB) | `E2BIG` | the same refusal, after reading it all (bwrap's memory peaked near 18 MB) |

The curve, from one tree, through `--args`:

| Binds | Start time | Mounts inside |
| --- | --- | --- |
| 0 | 15 ms | 83 |
| 10 | 20 ms | 93 |
| 30 | 29 ms | 113 |
| 100 | 82 ms | 183 |
| 300 | 381 ms | 383 |
| 1,000 | 3.4 s | 1,083 |
| 2,000 | 12.2 s | 2,083 |
| 2,950 | 27.3 s | 3,033 |
| 3,000 | refused: `Exceeded maximum number of arguments 9000` | |

- **There is a hard ceiling near 2,990 binds.** Each bind is three arguments and bwrap 0.11.1 takes at most 9,000, however they arrive. `--args` gets past the kernel's limit on argument length and not past this one.
- **The cost is paid by every command**, since every command is a new bwrap.
- **Twice the binds, four times the wait.** 1,000 to 2,000 went from 3.4 s to 12.2 s.
- **Memory is not the limit.** bwrap's own peak was between 2 and 8 MB (sampled every 4 ms, so rough). The kernel's slab grew by under 0.5 MB at 2,950 binds, which is within the noise.
- **The kernel's mount limit was never near.** `fs.mount-max` is 100,000; bwrap stops at about 3,000.

**Reading.** The shape fits bwrap doing work for each bind that grows with the mounts already made. I did not profile it or read its source here.

### Alternatives

Measured, at each size. "Holds" means: a contained command appended to one linked file, and the store's copy was then compared outside.

| Remedy | Binds at 1,000 / 10,000 / 50,000 | Start at 1,000 / 10,000 / 50,000 | Holds | What the command loses |
| --- | --- | --- | --- | --- |
| None | 0 | 15 ms | **no: the store's file changed**, at every size | nothing |
| A bind for each linked file | 1,000 / 10,000 / 50,000 | 3.1 s / does not start / does not start | yes (tested at 1,000) | can't change a linked file |
| Folders that hold only linked files bound whole, stray linked files one by one | 75 / 750 / 3,750 | 57 ms / **1.7 s** / **does not start** | yes | the same, and can't add to those folders |
| The same with a budget of 100 binds: folders are merged upward until they fit | 75 / 1 / 1 | 57 ms / 16 ms / 15 ms | yes | at 10,000 and 50,000 the one bind is `node_modules/.pnpm`; 51 and 251 ordinary files in it become read-only too |
| `node_modules/.pnpm` bound whole | 1 | 16 ms at every size | yes | nothing under `.pnpm` can change; `node_modules/.cache` stays writable |
| `node_modules` bound whole | 1 | 16 ms at every size | yes | also `node_modules/.cache` and `.bin`: a write to `.cache` failed with `Read-only file system` |
| An overlay on `node_modules`, writes thrown away (`--overlay-src … --tmp-overlay`) | one mount | 15 ms at every size | yes | **nothing fails**: the write succeeded inside and was gone afterwards |
| An overlay on `node_modules`, writes kept in a side folder (`--overlay-src … --overlay`) | one mount | 15 ms at every size | yes | nothing fails; the changed file and the new cache file were in the side folder afterwards, and the real `node_modules` was untouched |

Also measured:

- With any remedy in place, making a second link to a protected file failed with `Invalid cross-device link`. With no remedy it succeeded.
- A `find` over the whole tree inside the sandbox took 79 ms at 10,000 files with or without one bind, and 99 ms through the overlay; 347 ms and 447 ms at 50,000.
- The overlay leaves its work folder with mode `000`. It has to be given permissions back before it can be removed.

### What it means for C33

- **"Each such file is bound read-only" can't be the rule.** It costs 3 seconds a command at 1,000 files and does not start at 3,000. A real pnpm project is far past that.
- **A workable rule, from these numbers:** walk once, group into folders, and merge upward until there are at most about 100 binds (82 ms a command here, against 15 with none). For a pnpm tree that ends as one bind on `node_modules/.pnpm`. The agent is told which folders are read-only.
- **The limit above which to warn instead** is then not a count of files. It is: the merged folders would take in something the project needs writable, the working folder itself at worst.
- **The walk need not be repeated for every command.** With the remedy in place a contained command could not make a new link to a protected file. (Reading:) the set changes only through something run outside the sandbox, a `pnpm install` for one. Walk again after those.
- **The overlay is the only remedy under which nothing fails.** But the command's changes to `node_modules` then live somewhere else, and Tureen would have to decide what becomes of them. It is a different design, not a drop-in.

## Side effects of the run

- The probe connected to each of the 15 loopback listeners and to the CUPS sockets and closed again, and sent one `GET /` to 127.0.0.1:11434. It did nothing else with them.
- The X set-up message was sent to `@/tmp/.X11-unix/X0` with no cookie, and refused.
- `@/tmp/.X11-unix/X1` is held by `gnome-shell`, which does not accept on it. Two of the probe's connections queued there in an early run and were closed. Every later attempt got `Resource temporarily unavailable`. I saw no effect on the desktop; Xwayland on `:0` was already running before the first run.
- One DNS name, `example.com`, was looked up, and its web server was asked for `/` and for a repository that isn't there. Nothing about this machine or project was sent.
- The script was run several times while it was being written. The files here are from the last, complete run.

## What could not be tested and why

- **Other machines.** One Raspberry Pi, Ubuntu 26.04, bubblewrap 0.11.1, git 2.53.0. bwrap's 9,000-argument ceiling and its start-time curve belong to this version. An x86 machine and Fedora are still to do.
- **A real pnpm project.** pnpm is not installed and nothing was installed. The trees are synthetic; the share of files that are ordinary, and where they sit, decides how far the folders must be merged.
- **Disk.** The trees were on a tmpfs. On the SD card, with nothing cached, the walk will be slower. The overlay's side folder was on a tmpfs too; on ext4 it was not tried.
- **The kernel's mount limit.** bwrap refuses long before it.
- **The local network.** No address on it was tried, so as not to touch other machines. That it is reachable is a reading of the routes.
- **UDP other than name lookup, and IPv6 on its own.**
- **Landlock's cost, and Landlock from inside the Flatpak.** Not timed; not tried.
- **What hiding `/var/snap` breaks.**
- **The user's real git configuration.** Git outside ran with an empty global configuration, so that nothing of the user's was read or changed. A global filter (git-lfs), a credential helper or a signing set-up could add routes this did not see.
- **`core.sshCommand` in use, and `pull` over the network.** Setting the key was refused; no ssh connection was made. The remote was a folder on disk.
- **The checks after a run** (for `commondir`, for new nested repositories, for a pending rebase). Proposed above, not built.
- **Binding a submodule's `.git` file read-only.** Not tried. The submodule's folder could still be renamed, as `.git` could.
- **These profiles started from the Flatpak** with `flatpak-spawn --host`. D8 showed that route passes a profile through unchanged; these were not run that way.
- **Other git versions.** Which keys name a program changes between versions. The list of routes is what git 2.53.0 did, not a proof that there are no more.
