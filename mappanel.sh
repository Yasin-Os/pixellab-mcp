#!/bin/bash
# mappanel.sh — map one PixelLab panel: tap (or BACK/dump), dump UI XML + screenshot, pull both.
# Usage:
#   mappanel.sh <name> <x> <y>      tap (x,y), then dump+shot+pull
#   mappanel.sh <name> back         BACK key, then dump+shot+pull
#   mappanel.sh <name> dump         dump+shot+pull only (no tap)
#   mappanel.sh <name> script <phone_script>   run phone script, then dump+shot+pull
# Writes: ~/workspace/pixellab-mcp/shots/map-<name>.xml and map-<name>.png
NAME="$1"; MODE="$2"
PHONE_HOME=/data/data/com.termux/files/home
SHOTS=~/workspace/pixellab-mcp/shots
proxy="${HTTPS_PROXY#http://}"; auth="${proxy%%@*}"; phost="${proxy#*@}"; phost="${phost%:*}"
export auth phost
SSH_BASE=(ssh -i /home/hatch/.ssh/id_ed25519 -o UserKnownHostsFile=/home/hatch/.ssh/known_hosts -o ConnectTimeout=50 -o ProxyCommand='socat - PROXY:$phost:%h:%p,proxyport=3130,proxyauth=$auth' -p 8022 u0_a605@100.110.167.6)
SCP_BASE=(scp -i /home/hatch/.ssh/id_ed25519 -o UserKnownHostsFile=/home/hatch/.ssh/known_hosts -o ConnectTimeout=50 -o ProxyCommand='socat - PROXY:$phost:%h:%p,proxyport=3130,proxyauth=$auth' -P 8022)
ssh_run() { auth="$auth" phost="$phost" "${SSH_BASE[@]}" "$1"; }
scp_get() { auth="$auth" phost="$phost" "${SCP_BASE[@]}" "$1" "$2"; }
case "$MODE" in
  back)
    ACT='su -c "input keyevent 4"; sleep 1'
    ;;
  dump)
    ACT='sleep 0.5'
    ;;
  script)
    ACT="su -c \"sh $PHONE_HOME/$3\"; sleep 1"
    ;;
  *)
    ACT="su -c \"input tap $2 $3\"; sleep 1"
    ;;
esac
ssh_run "$ACT; su -c \"uiautomator dump $PHONE_HOME/pixellab-shots/map-$NAME.xml\"; su -c \"screencap -p $PHONE_HOME/pixellab-shots/map-$NAME.png\"; su -c \"dumpsys activity activities | grep -i topResumedActivity\"" || exit 1
scp_get "u0_a605@100.110.167.6:$PHONE_HOME/pixellab-shots/map-$NAME.xml" "$SHOTS/map-$NAME.xml" || exit 1
scp_get "u0_a605@100.110.167.6:$PHONE_HOME/pixellab-shots/map-$NAME.png" "$SHOTS/map-$NAME.png" || exit 1
echo "DONE $NAME"
