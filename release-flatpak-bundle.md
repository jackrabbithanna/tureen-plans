# Making a Flatpak bundle for a release

Builds a single-file `.flatpak` bundle to attach to a GitHub release. First written for 0.20.0 on 2026-11-25.

A bundle only runs on the architecture it was built on. This Raspberry Pi is **aarch64**, so these steps make the ARM bundle. Most desktop users are on x86_64; see [x86_64 bundles](#x86_64-bundles).

Set the version once, from the repo root (`~/Projects/tureen`):

```sh
VERSION=0.21.0
git checkout "$VERSION"   # or confirm: git rev-parse HEAD "$VERSION" print the same commit
```

## 1. Build into a local Flatpak repository

```sh
flatpak run org.flatpak.Builder --user --force-clean --disable-rofiles-fuse \
  --repo=repo --install \
  ~/.cache/tureen-flatpak-build io.github.jackrabbithanna.Tureen.json
```

- `--repo=repo` exports the build into `./repo`, which the bundle is made from. `/repo/` is in `.gitignore`.
- `--install` also installs the build for the user, so the next step can test it.
- The first build downloads and compiles the bundled Python dependencies, so it is slow on the Pi. Later builds reuse `.flatpak-builder/`.

## 2. Smoke-test the installed app

```sh
flatpak run io.github.jackrabbithanna.Tureen
```

Check:

- the icon shows in the app grid
- **About** shows the right name and version
- you can add a cloud host with an API key, and the key is still there after a restart

## 3. Create the bundle

```sh
flatpak build-bundle repo "tureen-$VERSION-aarch64.flatpak" io.github.jackrabbithanna.Tureen master \
  --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo
sha256sum "tureen-$VERSION-aarch64.flatpak" > "tureen-$VERSION-aarch64.flatpak.sha256"
```

- `master` is the branch name, because the manifest doesn't set a `branch`.
- `--runtime-repo` puts Flathub's address in the bundle. When someone installs it, Flatpak fetches the GNOME runtime automatically instead of failing.

## 4. Test installing from the bundle

Check that the bundle replaces the installed build cleanly:

```sh
flatpak uninstall --user -y io.github.jackrabbithanna.Tureen
flatpak install --user -y "./tureen-$VERSION-aarch64.flatpak"
flatpak run io.github.jackrabbithanna.Tureen
```

Don't add `--delete-data` to the uninstall, so test hosts and keys survive.

## 5. Attach it to the release

On the GitHub release page, choose **Edit**, then drag in `tureen-$VERSION-aarch64.flatpak` and its `.sha256` file.

Install section for the release notes:

```markdown
Download `tureen-VERSION-aarch64.flatpak` below, then:

    flatpak install --user ./tureen-VERSION-aarch64.flatpak

The GNOME runtime is installed from Flathub automatically. x86_64 users can build from source for now; see the README.
```

The `.flatpak` and `.sha256` files are created in the repo root and are **not** in `.gitignore`. Don't commit them; move or delete them after uploading.

## x86_64 bundles

Building x86_64 on the Pi would need emulation and take hours. The CI workflow (`.github/workflows/validation.yml`) already builds Flatpaks on both x86_64 and ARM runners. A separate release workflow could run on tag pushes, build both bundles, and attach them with checksums to the GitHub release automatically. It has not been written yet.
