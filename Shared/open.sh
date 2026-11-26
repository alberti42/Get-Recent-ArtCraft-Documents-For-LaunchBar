#!/bin/sh
#
# LaunchBar runs this script when the user presses Return on a recent file,
# with the file's path as argument. It opens the file in the application named
# by LBAssociatedApplication in the action's Info.plist, so that, for example,
# a .docx opens in WordCraft even when Word is the default application for it.
#
# An item with an action script gets every Return, with any modifier key, so
# the script does what LaunchBar does for a plain file: with Command held
# (LaunchBar sets LB_OPTION_COMMAND_KEY=1), it reveals the file in Finder.
#
# LaunchBar keeps its window open after this script, as it does after
# default.py (LBKeepWindowActive in Info.plist), so the script hides it.

/usr/bin/osascript -e 'tell application id "at.obdev.LaunchBar" to hide' >/dev/null 2>&1

if [ "${LB_OPTION_COMMAND_KEY:-0}" = 1 ]; then
    exec /usr/bin/open -R "$1"
fi

APP=$(/usr/bin/plutil -extract LBAssociatedApplication raw "$(dirname "$0")/../Info.plist") || exit 1
exec /usr/bin/open -b "$APP" "$1"
