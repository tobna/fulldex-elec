#!/bin/sh
# Stop Kodi on purpose, without LibreELEC mistaking it for a crash loop.
#
# Kodi 21 segfaults at the very end of its shutdown (libinput cleanup, after settings are saved).
# LibreELEC's kodi.sh counts every such crash in crashes.dat; five within 15 minutes activate safe
# mode, which renames /storage/.kodi and reboots. This stop is deliberate, so the counter is put
# aside for its duration. Real crashes are still counted.
history=/run/libreelec/crashes.dat
[ -f "$history" ] && mv "$history" "$history.fulldex"

# No core dump for this one process: writing and analysing it takes about 20 seconds.
kodi_pid=$(pidof kodi.bin)
[ -n "$kodi_pid" ] && python3 -c 'import resource, sys; resource.prlimit(int(sys.argv[1]), resource.RLIMIT_CORE, (0, 0))' "$kodi_pid"

systemctl stop kodi

rm -f "$history"
[ -f "$history.fulldex" ] && mv "$history.fulldex" "$history"
exit 0
