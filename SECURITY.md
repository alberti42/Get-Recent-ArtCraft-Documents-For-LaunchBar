# Security Policy

## Supported versions

Only the latest release receives fixes. To update, download the action's ZIP, or `Get-Recent-ArtCraft-Documents-For-LaunchBar.zip` with all seven actions, from the [latest release](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/latest) and install the actions again.

## Reporting a vulnerability

Report a vulnerability privately through GitHub: open the [Security tab](https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/security) of this repository and choose **Report a vulnerability**. Do not open a public issue for a vulnerability.

Include the action and its version (`CFBundleVersion` in the action's `Contents/Info.plist`), the macOS version, and the steps to reproduce the problem.

## What the actions do that matters for security

- Each action runs the Python script `Contents/Scripts/default.py`, which reads the files its application writes, in `~/Library/Application Support/`:

  | Action | Files | Entries read |
  |---|---|---|
  | Recent WordCraft Documents | `WordCraft/config.toml`, else `WordCraft/ui.json` | `recent` |
  | Recent DeckCraft Documents | `DeckCraft/ui.json` | `recent` |
  | Recent PdfCraft Documents | `PdfCraft/config.toml`, else `PdfCraft/app.ron` | `[recent]` `recent`; `pdfcraft` → `recent` → `path` |
  | Recent VectorCraft Documents | `VectorCraft/config.toml`, else `VectorCraft/ui.json` | `[ui]` `recent_files`; `recent_files` |
  | Recent PhotoCraft Documents | `Photocraft/config.toml`, else `Photocraft/preferences.json` | `[fileHandling]` `recentFiles`; `fileHandling` → `recentFiles` |
  | Recent SolidCraft Documents | `SolidCraft/app.ron` | `solidcraft.prefs` → `recent` |
  | Recent CADCraft Documents | `ai.storyteller.cadcraft/app.ron` | `cadcraft.prefs` → `recentFiles` |

  The script prints the documents that exist (name, folder and path) as JSON to LaunchBar. It does not open the documents. If a file is missing or has a different format, it prints an empty list.
- When you press Return on a document, LaunchBar runs `Contents/Scripts/open.sh` with the document's path, which runs `open -b <bundle identifier> <path>` with the bundle identifier of `LBAssociatedApplication` in the action's `Info.plist`.
- The scripts write no file and make no network connection.
- The actions in a release are built by GitHub Actions from the tagged source. Each `.lbaction` bundle is signed with a Developer ID with the hardened runtime and notarized by Apple; the signature seals `default.py` and `open.sh`. The bundle's executable, `Contents/MacOS/RecentArtCraftDocuments`, is a small program compiled from `Stub/main.c` that does nothing; LaunchBar does not run it. Gatekeeper fetches the notarization ticket online the first time you open the action. Each ZIP carries a build provenance attestation. To check where a downloaded ZIP was built:

  ```sh
  gh attestation verify Recent-WordCraft-Documents.zip --repo alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar
  ```

  The attestation names the workflow (`.github/workflows/draft-release.yml`), the tag and the commit the ZIP was built from.
- To check a downloaded action before you install it:

  ```sh
  spctl --assess --type open --context context:primary-signature --verbose "Recent WordCraft Documents.lbaction"
  ```

  Gatekeeper answers `accepted` and `source=Notarized Developer ID`.
