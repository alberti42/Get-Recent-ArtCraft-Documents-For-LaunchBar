# Get Recent ArtCraft Documents for LaunchBar

[![made for LaunchBar](https://img.shields.io/badge/made%20for-LaunchBar-blue)](https://www.obdev.at/products/launchbar/index.html)
[![notarized download](https://img.shields.io/github/actions/workflow/status/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/verify-release.yml?label=notarized%20download&logo=apple)](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/actions/workflows/verify-release.yml)
[![license](https://img.shields.io/github/license/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar)](LICENSE)

Seven actions for [LaunchBar](https://www.obdev.at/products/launchbar/index.html) that list the files you recently opened in the ArtCraft applications. Choose a file and press Return to open it in its application.

<img alt="Screenshot of Recent VectorCraft Documents in LaunchBar" src="Images/VectorCraft_screenshot.png" width="687">

## Install

1. Click **Download** next to your application in the table below.
2. Open the downloaded file: Safari unpacks the ZIP by itself; otherwise, double-click the ZIP in your Downloads folder.
3. Double-click the action, for example `Recent WordCraft Documents.lbaction`. LaunchBar asks whether you want to install it; confirm.

| Application | Action |
|---|---|
| [WordCraft](https://github.com/storytold/wordcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-WordCraft-Documents.zip) |
| [DeckCraft](https://github.com/storytold/deckcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-DeckCraft-Documents.zip) |
| [PdfCraft](https://github.com/storytold/pdfcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-PdfCraft-Documents.zip) |
| [VectorCraft](https://github.com/storytold/vectorcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-VectorCraft-Documents.zip) |
| [PhotoCraft](https://github.com/storytold/photocraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-PhotoCraft-Documents.zip) |
| [SolidCraft](https://github.com/tangency-labs/solidcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-SolidCraft-Documents.zip) |
| [CADCraft](https://github.com/storytold/cadcraft) | [Download](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Recent-CADCraft-Documents.zip) |

To install all seven at once, download [Get-Recent-ArtCraft-Documents-For-LaunchBar.zip](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest/download/Get-Recent-ArtCraft-Documents-For-LaunchBar.zip) and double-click each action in it.

The actions are signed and notarized by Apple, so macOS opens them without a warning. The links always point to the [latest release](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest).

## Use

Open LaunchBar, type the name of the action (for example "Recent WordCraft"), and press Space or the right arrow. The list shows the newest file first; files that no longer exist are left out. Press Return to open a file in the action's application, even when another application is the default for that type: a `.docx` opens in WordCraft even when Word is installed.

## How it works

Each action reads the file in which its application keeps the list of recent files, in `~/Library/Application Support/`:

| Action | File (entries read) |
|---|---|
| Recent WordCraft Documents | `WordCraft/config.toml` (`recent`), else `WordCraft/ui.json` (`recent`) |
| Recent DeckCraft Documents | `DeckCraft/ui.json` (`recent`) |
| Recent PdfCraft Documents | `PdfCraft/config.toml` (`[recent]` `recent`), else `PdfCraft/app.ron` (`pdfcraft` → `recent`) |
| Recent VectorCraft Documents | `VectorCraft/config.toml` (`[ui]` `recent_files`), else `VectorCraft/ui.json` (`recent_files`) |
| Recent PhotoCraft Documents | `Photocraft/config.toml` (`[fileHandling]` `recentFiles`), else `Photocraft/preferences.json` (`fileHandling` → `recentFiles`) |
| Recent SolidCraft Documents | `SolidCraft/app.ron` (`solidcraft.prefs` → `recent`) |
| Recent CADCraft Documents | `ai.storyteller.cadcraft/app.ron` (`cadcraft.prefs` → `recentFiles`) |

WordCraft, PdfCraft, VectorCraft and PhotoCraft move their settings to `config.toml` after the versions installed on 2026-11-26 (WordCraft 0.19.1, PdfCraft 0.22.0, VectorCraft 0.24.1, PhotoCraft 0.23.1); their source on `main` already writes it. The actions read `config.toml` when it exists and the old file otherwise.

Every action runs the same Python script, `Shared/default.py`. It reads `LBAssociatedApplication` from the action's `Info.plist` and looks up that bundle identifier in the table `APPS`. It runs with the Python 3.9 of the Command Line Tools (`/usr/bin/python3`) and uses only the standard library. Each item carries `action: open.sh`; `Shared/open.sh` runs `open -b <LBAssociatedApplication> <path>`.

`tests/test_default.py` checks the script on files written the way each application writes them:

```sh
/usr/bin/python3 tests/test_default.py
```

## Compilation Instructions

Compilation from the source code is not necessary if you simply plan to use the actions. Requirements: Xcode or the Xcode Command Line Tools.

1. **Build** the actions:
   ```sh
   bin/build_actions.sh
   ```
   The script copies the `Info.plist` files that git tracks to `build/Actions/`, copies `Shared/default.py` and `Shared/open.sh` into each bundle's `Contents/Scripts/`, compiles `Stub/main.c` for arm64 and x86_64 into each bundle's `Contents/MacOS/RecentArtCraftDocuments`, signs each bundle, and packs one ZIP per action and `build/Get-Recent-ArtCraft-Documents-For-LaunchBar.zip` with all seven. Without an argument it signs ad hoc. To sign with a Developer ID, give the identity as argument:
   ```sh
   bin/build_actions.sh "Developer ID Application: Your Name (TEAMID)"
   ```
   LaunchBar runs `Contents/Scripts/default.py`, not the compiled program. The program is the bundle's executable so that the bundle's signature, which seals the scripts, can be notarized: Apple's notary service issues tickets only for compiled code.

2. **Install** a built action by double-clicking it in `build/Actions/`.

## Releasing

`CHANGELOG.md` is based on [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html). Pre-releases carry a `-beta.N` suffix (`vX.Y.Z-beta.N`). The seven actions share one version.

1. Describe the changes under `## [Unreleased]` in `CHANGELOG.md` (Keep a Changelog 1.1.0).
2. `bin/bump_version.sh vX.Y.Z` (or `vX.Y.Z-beta.N`): sets `CFBundleVersion` in `Actions/*.lbaction/Contents/Info.plist`, moves the `[Unreleased]` entries under the version with `bin/changelog.py` (releases only), commits and tags.
3. `git push origin main --tags`. The tag starts `.github/workflows/draft-release.yml`: build with the Developer ID, notarize `Get-Recent-ArtCraft-Documents-For-LaunchBar.zip` with `notarytool`, attest the build provenance of the eight ZIP files, and create a draft release with them. The release notes are the version's `CHANGELOG.md` section and a link to the commits since the previous tag. The workflow fails if the tag does not match `CFBundleVersion`.
4. Publish the draft on GitHub. `.github/workflows/verify-release.yml` then checks the published ZIP files (provenance, signature, team, notarization); it also runs weekly.

## Contributing

Pull requests that add an action for another ArtCraft application are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md).

## Security

To report a vulnerability, see [SECURITY.md](SECURITY.md).

## Author

- **Author:** Andrea Alberti
- **GitHub Profile:** [alberti42](https://github.com/alberti42)
- **Donations:** [![Buy Me a Coffee](https://img.shields.io/badge/Donate-Buy%20Me%20a%20Coffee-orange)](https://buymeacoffee.com/alberti)
