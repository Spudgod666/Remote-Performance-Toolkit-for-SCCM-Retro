#!/bin/bash
SOC="$HOME/.local/bin/soc"
RAIL=/sys/kernel/debug/tegra_dvfs/vdd_core_offs
SAVE=/etc/sccm/custom-soc-offset
SERVICE=soc-undervolt.service
TIMER=soc-undervolt.timer
confirm(){ read -r -p 'Confirm? [y/N]: ' a; [[ $a == y ]]; }
pause(){ read -r -p 'Press Enter to continue...' a; }
valid(){ [[ $1 =~ ^-?[0-9]{1,3}$ ]] && (( $1 >= -125 && $1 <= 125 )); }
while true; do
 clear; printf '\033[1;33mSWITCH | SOC CONTROL\033[0m\n'
 "$SOC" || { echo 'Voltage interface unavailable'; pause; exit 1; }
 saved=$(sudo -n cat "$SAVE" 2>/dev/null || :)
 if valid "$saved"; then echo "Saved offset: $saved mV"; awk -v v="$saved" 'BEGIN{printf "Saved DVB: %+.0f\n",v/12.5}'; else echo 'Saved offset: None'; fi
 echo "Startup timer: $(systemctl is-enabled "$TIMER" 2>/dev/null || :)"
 echo 'Range: -10 to +10 DVB | ~12.5 mV/step'; echo 'Nominal startup delay: 90 seconds'
 printf '\033[32m[1] Increase (+1 DVB)\n\033[36m[2] Decrease (-1 DVB)\n\033[33m[3] Set custom DVB\n\033[31m[4] Reset current offset\n\033[0m[5] Refresh\n[6] Disable saved offset & reset\n[7] Save current offset for boot\n[8] Restore saved offset\n[0] Exit\n'
 read -r -p 'Select option: ' c || exit 0
 case $c in
  1) confirm && "$SOC" up;; 2) confirm && "$SOC" down;;
  3) read -r -p 'DVB (-10..10): ' v; confirm && "$SOC" dvb "$v";;
  4) confirm && "$SOC" reset;; 5) continue;;
  6) if confirm; then sudo -n systemctl disable --now "$TIMER" && sudo -n systemctl stop "$SERVICE" && sudo -n systemctl disable "$SERVICE" && "$SOC" reset; fi;;
  7) v=$(sudo -n cat "$RAIL"); if valid "$v"; then echo "Save $v mV? Only persist a thoroughly tested offset."; if confirm; then sudo -n mkdir -p /etc/sccm && printf '%s\n' "$v" | sudo -n tee "$SAVE" >/dev/null && sudo -n systemctl disable "$SERVICE" && sudo -n systemctl enable "$TIMER" && echo 'Saved for next boot'; fi; else echo 'Invalid offset'; fi;;
  8) if valid "$saved"; then echo "Restore $saved mV?"; if confirm; then printf '%s\n' "$saved" | sudo -n tee "$RAIL" >/dev/null && "$SOC"; fi; else echo 'No saved offset'; fi;;
  0) exit 0;; *) continue;;
 esac
 pause
done
