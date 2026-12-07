#!/bin/bash
set -e
read -r -p 'Remove toolkit files from this Switch? [y/N]: ' a
[[ $a == y ]] || exit 0
marker="$HOME/.local/share/remote-performance-toolkit"
if [[ -f "$marker/voltage-installed" ]]; then
 sudo -n systemctl disable --now soc-undervolt.timer
 sudo -n systemctl stop soc-undervolt.service
 sudo -n systemctl disable soc-undervolt.service
 if [[ -x "$HOME/.local/bin/soc" ]]; then "$HOME/.local/bin/soc" reset; fi
 sudo -n rm -f /etc/systemd/system/soc-undervolt.timer /etc/systemd/system/soc-undervolt.service /etc/sccm/custom-soc-offset
 sudo -n systemctl daemon-reload
 rm -f "$HOME/soc-control.sh" "$HOME/.local/bin/soc" "$marker/voltage-installed"
fi
if [[ -f "$marker/dashboard-installed" ]]; then
 rm -f "$HOME/switch-dashboard.py" "$HOME/switch-monitor.sh" "$marker/dashboard-installed"
fi
echo 'Removed. Backups retained. On Android remove the widgets and their two shortcut files manually.'
