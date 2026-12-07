REMOTE PERFORMANCE TOOLKIT FOR SCCM RETRO
v1.0 | Unofficial community utility | Experimental first release

SCCM Retro is developed by So-Cal Console Modding. This independent
companion toolkit is not affiliated with, sponsored by, or endorsed by
So-Cal Console Modding. No SCCM Retro software or logos are included.
https://socalconsolemodding.com/

REQUIREMENTS
SCCM Retro Linux, SSH enabled, Android Termux and matching Termux:Widget.
Both devices must be on the same local network. This toolkit is reconstructed
from a working Mariko/OLED setup; this particular package has not been tested
on console hardware. Other models, kernels and installations are unverified.
Dashboard requires Python 3 with curses and TegraStats. Protected readings
require existing passwordless sudo; missing readings show N/A. No sudo policy
is changed. Voltage tools are optional and intended only for Mariko kernels
with the verified writable offset interface. No overclock or undervolt is
applied by installation. Do not use the voltage tools on unverified hardware.

INSTALL FROM ANDROID
1. Download the ZIP to your phone's Downloads folder.
2. In Termux (not SSH), run each line separately:
   pkg install openssh unzip nmap
   termux-setup-storage
   cd "$HOME"
   unzip ~/storage/downloads/Remote-Performance-Toolkit-v1.0.zip
   cd Remote-Performance-Toolkit
3. Find the Switch IP in SCCM Retro network settings. Replace the example
   192.168.0.200 in BOTH commands below with YOUR console's address:
   scp -r "$HOME/Remote-Performance-Toolkit" sccm@192.168.0.200:~/
   ssh sccm@192.168.0.200
   Verify the SSH host identity before accepting it and enter your password.
4. On Switch (sccm@fedora prompt), run:
   cd ~/Remote-Performance-Toolkit
   bash install-switch.sh
   Choose N for read-only monitoring. Voltage tools are entirely optional.
   Test with: bash ~/switch-monitor.sh
   Press Q to exit. Then type exit to return to the Android terminal.
5. In local Termux (~ $ prompt), run:
   cd ~/Remote-Performance-Toolkit
   bash install-termux.sh
6. Install matching Termux:Widget from the SAME source as your Termux app.
   Check source with: echo "$TERMUX_APK_RELEASE"
   GitHub: https://github.com/termux/termux-widget/releases/latest
   F-Droid: https://f-droid.org/packages/com.termux.widget/
   Do not uninstall Termux or mix APK signatures. Google Play builds differ;
   consult their documentation if using that distribution.
   Long press Android home screen > Widgets > Termux:Widget > Termux Shortcut.
   Add Switch-RAM. Add SoC-Control only if you installed the voltage tools.
   If needed, allow Termux to display over other apps for foreground sessions.
7. Tap shortcut; optionally scan your own network, verify candidate IP, press
   Enter or enter the correct IP, then enter your SSH password. IP is saved.
   Discovery lists port 22 candidates, NOT verified Switch identities. Use
   SSH host key verification; never accept unexpected keys blindly.
   Scanning assumes /24; enter the correct local subnet or skip scanning.

DASHBOARD
1.5-second stationary refresh. CPU cores, clocks, loads, regulator readings,
GPU, RAM and EMC, system sensors, fan PWM percentage, battery and IPv4.
Temperature values alone are color coded. Thresholds are illustrative
monitoring warnings, not manufacturer operating limits. Fan percentage is
PWM relative to configured cap, not measured RPM. EMC load may report zero
on unsupported kernels. Battery power is not whole-console power. FPS is
intentionally omitted. Pinch to reduce Termux font or hide keyboard to fit
all rows. Arrow keys scroll if needed; Q exits. No peak SoC temp is added.

OPTIONAL SOC CONTROL
Menu 1/2: one nominal 12.5 mV step; 3: choose DVB equivalent; 4: reset live
custom offset to zero; 5: refresh; 6: disable timer and reset live offset;
7: explicitly save current offset for subsequent boots; 8: restore saved
live offset. Range -10 to +10 is an experimental software bound, NOT a safe
range. Integer mV requests round to hardware steps. Do not assume regulator
voltage equals baseline plus offset. Save and close games before changing.
Unstable voltage can cause crashes, corruption or hardware stress. Test
stability before persisting. Never copy another user's voltage settings.
No setting is saved automatically. The timer is initially disabled. Saving
via option 7 enables it for subsequent boots, nominally after 90 seconds.
The launcher may override it; persistence varies by installation. Option 6
stops both timer and service before resetting. Saved offset file is retained
for manual restore. In case of instability use option 6 or disable from SSH:
   sudo systemctl disable --now soc-undervolt.timer
   sudo systemctl stop soc-undervolt.service
   ~/.local/bin/soc reset
If SSH is unavailable, use Linux recovery access to disable the timer before
normal boot. Do not persist settings unless you have a recovery plan.

UNINSTALL
On Switch, run bash ~/Remote-Performance-Toolkit/uninstall.sh . It removes
installed toolkit files, disables its timer and resets offset if voltage tools
were installed. Backups remain in ~/toolkit-backup-*; restore manually if
needed. On Android remove home screen widgets, then in local Termux:
   rm -f ~/.shortcuts/Switch-RAM ~/.shortcuts/SoC-Control
Do not clear Termux data. Existing shortcut backups remain in home directory.

VALIDATION
Python compilation, Bash syntax and systemd unit verification on build host.
No console hardware, SSH or Android widget integration tests performed for
this distribution. The original user's earlier implementation was confirmed
working on their own Mariko console, not on all consoles.
