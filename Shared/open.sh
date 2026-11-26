#!/bin/sh
#
# LaunchBar runs this script when the user presses Return on a recent file,
# with the file's path as argument. It opens the file in the application named
# by LBAssociatedApplication in the action's Info.plist, so that, for example,
# a .docx opens in WordCraft even when Word is the default application for it.

APP=$(/usr/bin/plutil -extract LBAssociatedApplication raw "$(dirname "$0")/../Info.plist") || exit 1
exec /usr/bin/open -b "$APP" "$1"
