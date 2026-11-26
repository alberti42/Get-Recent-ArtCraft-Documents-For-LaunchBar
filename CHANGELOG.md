# Changelog

All notable changes to the Get Recent ArtCraft Documents actions are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-11-26

### Fixed

- ⌘-Return opened the file instead of revealing it in Finder. It now reveals the file, as for other files in LaunchBar.
- LaunchBar now hides when you open a file or reveal it in Finder.

## [0.1.0] - 2026-11-26

### Added

- Seven LaunchBar actions that list the files recently opened in the ArtCraft applications: Recent WordCraft Documents, Recent DeckCraft Documents, Recent PdfCraft Documents, Recent VectorCraft Documents, Recent PhotoCraft Documents, Recent SolidCraft Documents and Recent CADCraft Documents.
- Return opens the file in the action's application, not in the default application for its type.
- WordCraft, PdfCraft, VectorCraft and PhotoCraft: the actions read the applications' `config.toml`, which their releases after WordCraft 0.19.1, PdfCraft 0.22.0, VectorCraft 0.24.1 and PhotoCraft 0.23.1 write, and the files the earlier releases write.
- Each GitHub release has one ZIP per action and `Get-Recent-ArtCraft-Documents-For-LaunchBar.zip` with all seven, each with a build provenance attestation. The actions are signed with a Developer ID and notarized by Apple.

[Unreleased]: https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/alberti42/Get-Recent-ArtCraft-Documents-For-LaunchBar/releases/tag/v0.1.0
