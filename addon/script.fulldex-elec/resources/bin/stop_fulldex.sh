#!/bin/sh
# Ask FullDex to quit and wait until it has. On quitting it writes the save and may upload it, which
# can take 12 seconds or more. After a self-update the program is called AppRun until the next start.
while pidof pokemon-ds-wide AppRun > /dev/null; do
  killall -q -TERM pokemon-ds-wide AppRun
  sleep 1
done
exit 0
