#!/usr/bin/env bash
#
# build_actions.sh — Build the LaunchBar actions and pack them into ZIP files in build/.
#
# Usage:
#   bin/build_actions.sh                     # signed ad hoc
#   bin/build_actions.sh "Developer ID Application: Andrea Alberti (9V3X7C8VCK)"
#
# What it does:
#   1. Copies the files of Actions/*.lbaction that git tracks (the Info.plist
#      files) to build/Actions/. Untracked files, such as .DS_Store, stay out
#      of the ZIP.
#   2. Copies Shared/default.py and Shared/open.sh into each bundle's
#      Contents/Scripts/. Every action runs the same script; it reads
#      LBAssociatedApplication from its bundle's Info.plist to know which app
#      it lists.
#   3. Compiles Stub/main.c for arm64 and x86_64 into each bundle's
#      Contents/MacOS/RecentArtCraftDocuments, the CFBundleExecutable.
#      LaunchBar does not run it; it runs Contents/Scripts/default.py.
#   4. Signs each bundle with the identity given as first argument ("-", ad
#      hoc, by default). A Developer ID signature gets the hardened runtime and
#      a secure timestamp, which notarization requires.
# Then it packs each bundle into its own ZIP, named after the bundle with
# hyphens for spaces (build/Recent-WordCraft-Documents.zip), and all bundles
# into build/Get-Recent-ArtCraft-Documents-For-LaunchBar.zip. A release
# attaches all of them.
#
# Gatekeeper rejects a downloaded action whose bundle is not signed and
# notarized. Apple's notary service issues tickets only for Mach-O code, so the
# bundle needs the stub as its executable: signing the bundle embeds the
# signature, which seals default.py, in the stub.

set -euo pipefail
cd "$(dirname "$0")/.."

IDENTITY="${1:--}"
EXE=RecentArtCraftDocuments
OUT=build/Actions
ZIP=build/Get-Recent-ArtCraft-Documents-For-LaunchBar.zip

rm -rf "$OUT" build/*.zip
mkdir -p "$OUT"

# ditto creates the parent folders and keeps the file mode.
git ls-files -z -- Actions | while IFS= read -r -d '' F; do
    ditto "$F" "build/$F"
done

STUB=$(mktemp -d)/$EXE
xcrun clang -arch arm64 -arch x86_64 -mmacosx-version-min=10.13 -O2 -Wall -Werror \
    -o "$STUB" Stub/main.c

for BUNDLE in "$OUT"/*.lbaction; do
    echo "── ${BUNDLE#"$OUT"/}"
    plutil -lint "$BUNDLE/Contents/Info.plist"
    test "$(plutil -extract CFBundleExecutable raw "$BUNDLE/Contents/Info.plist")" = "$EXE"

    ditto Shared/default.py "$BUNDLE/Contents/Scripts/default.py"
    ditto Shared/open.sh "$BUNDLE/Contents/Scripts/open.sh"
    ditto "$STUB" "$BUNDLE/Contents/MacOS/$EXE"

    ID=$(plutil -extract CFBundleIdentifier raw "$BUNDLE/Contents/Info.plist")
    if [[ "$IDENTITY" == "-" ]]; then
        codesign --force --sign - --identifier "$ID" "$BUNDLE"
    else
        codesign --force --sign "$IDENTITY" --identifier "$ID" \
            --options runtime --timestamp "$BUNDLE"
    fi
    codesign --verify --strict --deep "$BUNDLE"
    (cd "$BUNDLE" && find . -type f | sort)
done

# ditto keeps the bundle layout; --norsrc leaves out extended attributes.
# --keepParent puts the .lbaction folder itself at the top of the ZIP.
for BUNDLE in "$OUT"/*.lbaction; do
    NAME=$(basename "$BUNDLE" .lbaction)
    (cd "$OUT" && ditto -c -k --norsrc --keepParent "$NAME.lbaction" "../${NAME// /-}.zip")
    echo "── build/${NAME// /-}.zip"
done
(cd "$OUT" && ditto -c -k --norsrc . "../${ZIP#build/}")
echo "── $ZIP"
