#!/bin/sh
set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

toggle_kitty_panel() {
    cls="$1"
    title="$2"
    shift 2
    if pkill -f "kitty --class $cls" 2>/dev/null; then
        exit 0
    fi
    exec kitty --class "$cls" -T "$title" -e "$@"
}

case "${1:-}" in
    wifi)
        toggle_kitty_panel floating-wifi "Wi-Fi (nmtui)" nmtui
        ;;
    bt)
        toggle_kitty_panel floating-bt "Bluetooth" "$SCRIPT_DIR/bt-tui.py"
        ;;
    wifi-radio)
        if [ "$(nmcli -t -f WIFI general 2>/dev/null)" = "enabled" ]; then
            nmcli radio wifi off
        else
            rfkill unblock wifi 2>/dev/null || true
            nmcli radio wifi on
        fi
        ;;
    bt-power)
        if bluetoothctl show 2>/dev/null | grep -q "Powered: yes"; then
            bluetoothctl power off >/dev/null
        else
            rfkill unblock bluetooth 2>/dev/null || true
            bluetoothctl power on >/dev/null
        fi
        ;;
    *)
        printf 'Usage: %s {wifi|bt|wifi-radio|bt-power}\n' "$0" >&2
        exit 2
        ;;
esac
