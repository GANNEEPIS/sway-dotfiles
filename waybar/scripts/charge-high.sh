#!/bin/sh
for supply in /sys/class/power_supply/*; do
    [ -r "$supply/type" ] || continue
    [ "$(cat "$supply/type")" = Battery ] || continue
    [ -r "$supply/status" ] && [ -r "$supply/capacity" ] || continue
    [ "$(cat "$supply/status")" = Charging ] || continue
    capacity=$(cat "$supply/capacity")
    if [ "$capacity" -gt 90 ] 2>/dev/null; then
        printf 'CHG >90%%\n'
        exit 0
    fi
done
