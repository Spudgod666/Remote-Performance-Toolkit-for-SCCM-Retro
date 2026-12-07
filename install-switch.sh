#!/bin/bash
set -e
cd "$(dirname "$0")"
command -v tegrastats >/dev/null || { echo 'TegraStats not found; unsupported installation.'; exit 1; }
python3 -c 'import curses' || exit 1
backup="$HOME/toolkit-backup-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$backup" "$HOME/.local/bin"
for f in switch-dashboard.py switch-monitor.sh; do
 [[ ! -e "$HOME/$f" ]] || cp -a "$HOME/$f" "$backup/"
 install -m 700 "$f" "$HOME/$f"
done
mkdir -p "$HOME/.local/share/remote-performance-toolkit"
touch "$HOME/.local/share/remote-performance-toolkit/dashboard-installed"
echo 'Read-only dashboard installed.'
read -r -p 'Install experimental Mariko voltage controls? [y/N]: ' choice
if [[ $choice == y ]]; then
 echo 'Only for verified SCCM Retro Mariko kernels. Negative offsets are experimental; instability may corrupt data.'
 read -r -p 'Confirm this is a Mariko Switch and you accept the risks [y/N]: ' choice
 if [[ $choice == y ]]; then
  sudo -n test -w /sys/kernel/debug/tegra_dvfs/vdd_core_offs || { echo 'Writable offset interface/passwordless sudo unavailable'; exit 1; }
  for f in soc-control.sh .local/bin/soc; do [[ ! -e "$HOME/$f" ]] || cp -a "$HOME/$f" "$backup/"; done
  for f in soc-undervolt.service soc-undervolt.timer; do
   if sudo -n test -e "/etc/systemd/system/$f"; then echo "Existing $f found. Refusing to overwrite existing persistence configuration. Use dashboard only or review manually."; exit 1; fi
  done
  install -m 700 soc "$HOME/.local/bin/soc"; install -m 700 soc-control.sh "$HOME/soc-control.sh"
  sudo -n install -m 644 soc-undervolt.service soc-undervolt.timer /etc/systemd/system/
  sudo -n systemctl daemon-reload
  touch "$HOME/.local/share/remote-performance-toolkit/voltage-installed"
  echo 'Voltage tools installed. No offset applied and startup timer NOT enabled.'
 fi
fi
echo "Backups: $backup"
