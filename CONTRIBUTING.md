# Contributing

Pull requests that add an action for another ArtCraft application, such as GridCraft or LightCraft, are welcome. So are fixes for an application that changed where or how it keeps its recent files.

This document says how an action is added and what a pull request has to contain.

## Before you start

Find where the application keeps its recent files, in its source and in the file it writes on a Mac. Most ArtCraft applications are open source on GitHub; the README's table links them. Note:

- the file in `~/Library/Application Support/` and the keys that lead to the list;
- the order of the list (all applications so far put the newest file first);
- whether the application leaves the key out when the list is empty (CADCraft does);
- whether the application's `main` branch already writes a different file. Several ArtCraft applications move their settings to `config.toml` (the `craft::settings` store); the action then reads `config.toml` when it exists and the old file otherwise.

Give the application's version and the source file you read in the pull request.

## Adding an action

An action for an application `<App>` with the bundle identifier `<bundle id>` needs these changes.

1. **`Actions/Recent <App> Documents.lbaction/Contents/Info.plist`.** Copy the `Info.plist` of an existing action and replace the application's name and bundle identifier everywhere. Keep:
   - `CFBundleIdentifier` = `Alberti42.LaunchBar.action.Recent<App>Documents`;
   - `CFBundleExecutable` = `RecentArtCraftDocuments`;
   - `CFBundleVersion` as in the other actions; the maintainer sets it when releasing;
   - `LBAssociatedApplication`, `LBRequiredApplication` and `CFBundleIconFile` = the application's bundle identifier.

   The `Info.plist` is the only file of the bundle in the repository. `bin/build_actions.sh` adds the scripts and the executable.

2. **`Shared/default.py`.** Add the application to `APPS`, with one reader per file, in the order they are tried: `from_toml`, `from_json` or `from_ron`, with the path relative to `~/Library/Application Support/` and the keys. The script must keep running with the Python 3.9 of the Command Line Tools (`/usr/bin/python3`) and use only the standard library. It must not write files or connect to the network.

3. **`tests/test_default.py`.** Add a test for each file the action reads, with a fixture written the way the application writes it. Run the tests with:

   ```sh
   /usr/bin/python3 tests/test_default.py
   ```

4. **The workflows.** The number of actions and of ZIP files is written in `.github/workflows/build.yml` and `.github/workflows/verify-release.yml` (`-eq`), and in the comments of `.github/workflows/draft-release.yml`. Increase each by one.

5. **The documents.** Add the action to the two tables in `README.md`: in "Install", the application with the download link `releases/latest/download/Recent-<App>-Documents.zip`, which works from the first release that has the action; in "How it works", the file and entries the action reads. Add it to the table in `SECURITY.md` too, and update the number of actions where the text gives it. Describe the change under `## [Unreleased]` in `CHANGELOG.md`, in the format of [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).

## Checking your change

Build the actions, install yours from `build/Actions/`, and use it in LaunchBar:

```sh
bin/build_actions.sh
```

Install from `build/Actions/`, not from `Actions/`: a bundle in `Actions/` holds only its `Info.plist` and does not run.

Check that the action lists the files you recently opened in the application, newest first, and that Return opens a file in that application.

## Commits and pull requests

- Keep the changes for one application in their own commits: the action (its `Info.plist`, its entry in `APPS` and its tests), the workflows, and the documents, as separate commits.
- Write commit messages that say what changed and why, for example "Add the Recent PhotoCraft Documents action", with a body that names the file and keys the action reads.
- Do not change `CFBundleVersion`, the version in `CHANGELOG.md` or the tags. The maintainer releases with `bin/bump_version.sh`, following [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).
- The `Build` workflow runs the tests and builds the actions on every pull request. It must pass.

## Reporting problems

Open an issue for an action that lists no files or the wrong files. Give the application's version and, if you can, the part of the file it writes that holds the recent files, with your own paths removed. Report vulnerabilities privately, as `SECURITY.md` describes.
