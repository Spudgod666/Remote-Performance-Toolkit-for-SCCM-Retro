#!/data/data/com.termux/files/usr/bin/bash
set -e
mkdir -p "$HOME/.shortcuts"
cd "$(dirname "$0")"
for name in Switch-RAM SoC-Control; do
 if [[ -e "$HOME/.shortcuts/$name" ]]; then cp -a "$HOME/.shortcuts/$name" "$HOME/$name.backup-$(date +%s)"; fi
 install -m 700 "$name" "$HOME/.shortcuts/$name"
done
echo 'Shortcuts installed. Refresh Termux:Widget and add Switch-RAM. Add SoC-Control only if installed on Switch.'
