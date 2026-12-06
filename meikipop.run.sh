#!/bin/sh
# Linux launcher: runs meikipop with the project's .venv, no activation needed.
cd "$(dirname "$(readlink -f "$0")")" || exit 1
# meikipop captures the screen and reads the mouse via X11, so on Wayland
# run its own windows under XWayland too (popup positioning needs it).
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
exec .venv/bin/python -m src.main "$@"
