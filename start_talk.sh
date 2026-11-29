#!/bin/bash
# Opens Reflecting's Talk page. Always starts the server afresh on the scratch record, so the page runs the code as
# it stands now (Matty's choice, November 24, 2026): a server already running is stopped first, and the new one's
# output is written to interface/talk_server.log. Waits up to a minute for it to answer, then opens the browser.
# An answer still being worked on when the icon is clicked stops with the old server.
URL="http://127.0.0.1:5100/talk"
LOG="$HOME/reflecting/interface/talk_server.log"
pkill -f "python3 server.py"
for i in $(seq 1 10); do
    pgrep -f "python3 server.py" > /dev/null || break
    sleep 1
done
if pgrep -f "python3 server.py" > /dev/null; then
    echo "start_talk $(date): the old server did not stop, so no new one was started." >> "$LOG"
    exit 1
fi
cd "$HOME/reflecting/interface" || exit 1
echo "start_talk $(date): starting the server" >> "$LOG"
nohup python3 server.py >> "$LOG" 2>&1 &
disown
for i in $(seq 1 60); do
    curl -sf -o /dev/null "$URL" && break
    sleep 1
done
xdg-open "$URL"
