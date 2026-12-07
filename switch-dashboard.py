#!/usr/bin/env python3
import curses, glob, re, subprocess, threading, time
from pathlib import Path
INTERVAL=1.5
latest=''
BAT=Path('/sys/class/power_supply/battery')
def read(p):
    try: return Path(p).read_text().strip()
    except OSError:
        try: return subprocess.run(['sudo','-n','cat',str(p)],capture_output=True,text=True,timeout=0.4).stdout.strip() or 'N/A'
        except (OSError,subprocess.TimeoutExpired): return 'N/A'
def num(p,d=1,n=1):
    try: return f'{float(read(p))/d:.{n}f}'
    except ValueError: return 'N/A'
def match(p,s):
    m=re.search(p,s); return m.group(1) if m else 'N/A'
def bar(v,n=8):
    try: k=max(0,min(n,round(float(v)*n/100))); return '['+'#'*k+'-'*(n-k)+']'
    except ValueError: return '[????????]'
def collect(p):
    global latest
    for line in p.stdout: latest=line.strip()
def main(st):
    try: curses.curs_set(0)
    except curses.error: pass
    st.timeout(150)
    colors=curses.has_colors()
    if colors:
        curses.start_color(); curses.use_default_colors()
        for i,(ext,basic) in enumerate([(82,2),(33,4),(141,5),(220,3),(51,6),(213,5),(255,7),(39,6),(82,2),(226,3),(208,3),(196,1),(201,5)],1):
            if i<curses.COLOR_PAIRS: curses.init_pair(i,ext if curses.COLORS>=256 else basic,-1)
    def sty(i): return curses.color_pair(i) if colors and i<curses.COLOR_PAIRS else 0
    rails={read(p+'/name'):p+'/microvolts' for p in glob.glob('/sys/class/regulator/regulator.*')}
    zones={read(p+'/type'):p+'/temp' for p in glob.glob('/sys/class/thermal/thermal_zone*')}
    fan=next((Path(p) for p in glob.glob('/sys/class/hwmon/hwmon*') if read(p+'/name')=='tegra_pwmfan'),None)
    def rail(n): return num(rails[n],1000) if n in rails else 'N/A'
    def temp(n): return num(zones[n],1000) if n in zones else 'N/A'
    def tcolor(v,s):
        try: v=float(v)
        except ValueError: return 7
        limits=(25,38,43,45,50) if s=='battery' else (35,50,60,70,80) if s in ('Tboard_tegra','Tdiode_tegra','thermal-fan-est') else (40,60,70,80,90)
        return next((8+i for i,x in enumerate(limits) if v<x),13)
    def T(label,s,v=None):
        v=temp(s) if v is None else v
        return [(label+': ',7),(v,tcolor(v,s)),(' C',7)]
    def F(s,c=7): return [(s,c)]
    def pair(a,b): return a+[(' '*max(2,28-sum(len(x) for x,c in a)),7)]+b
    p=subprocess.Popen(['tegrastats','--interval','1500'],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
    threading.Thread(target=collect,args=(p,),daemon=True).start()
    rows=[]; last=0; offset=0; oldsize=None; dirty=True
    try:
        while True:
            h,w=st.getmaxyx(); now=time.monotonic()
            if now-last>=INTERVAL or oldsize!=(h,w):
                last=now; oldsize=(h,w); dirty=True; s=latest; rows=[]
                def add(x): rows.append(x if isinstance(x,list) else F(x))
                def section(n,c): add(''); add(F(n,c))
                def dual(a,b):
                    if sum(len(x) for x,c in pair(a,b))<w: add(pair(a,b))
                    else: add(a); add(b)
                add('SWITCH | PERFORMANCE'); add(time.strftime('%H:%M:%S')+' | Refresh: 1.5s')
                try: ip=subprocess.check_output(['hostname','-I'],text=True,timeout=1).split(); ip=next((x for x in ip if re.fullmatch(r'\d+\.\d+\.\d+\.\d+',x)),'N/A')
                except (OSError,subprocess.SubprocessError): ip='N/A'
                add('IP: '+ip); add(F('CPU',1))
                cores=match(r'CPU \[([^]]+)\]',s).split(',')
                for i,core in enumerate(cores):
                    m=re.search(r'(\d+)%@(\d+)',core)
                    if m: l,f=m.groups(); add(F(f'C{i} {bar(l)} {l:>3}% {f} MHz',1))
                    else: add(F(f'C{i}: {core}',1))
                dual(F('CPU voltage: '+rail('vdd-cpu')+' mV'),T('CPU temp','CPU-therm'))
                section('GPU',2); load=match(r'GR3D_FREQ (\d+)%',s); add(F(f'Load: {bar(load,12)} {load}%',2))
                gpu=num('/sys/devices/gpu.0/devfreq/57000000.gpu/cur_freq',1e6)
                if gpu=='N/A': gpu=num('/sys/class/devfreq/57000000.gpu/cur_freq',1e6)
                dual(F('GPU clock: '+gpu+' MHz'),F('GPU voltage: '+rail('vdd-gpu')+' mV')); add(T('GPU temp','GPU-therm'))
                section('RAM / EMC',3); m=re.search(r'RAM (\d+)/(\d+)MB',s)
                if m:
                    u,t=map(int,m.groups()); pct=100*u/max(t,1); add(F(f'RAM: {u}/{t} MB {bar(pct)} {pct:.1f}%',3))
                else: add('RAM: N/A')
                emc=num('/sys/kernel/debug/clk/emc/clk_rate',1e6,0); load=match(r'EMC_FREQ (\d+)%',s)
                dual(F('EMC clock: '+emc+' MHz'),F('EMC load*: '+load+'%')); dual(F('VDD2: '+rail('vdd-ddr')+' mV'),F('VDDQ: '+rail('vddio-ddr')+' mV')); add('Swap: '+match(r'SWAP (\d+/\d+MB)',s))
                section('SYSTEM',4); add('SoC voltage: '+rail('vdd-core')+' mV'); section('SYSTEM TEMPERATURES',4)
                dual(T('Board','Tboard_tegra'),T('Diode','Tdiode_tegra')); dual(T('PMIC','PMIC-Die'),T('Charger','Charger-Die')); dual(T('PLL','PLL-therm'),T('AO','AO-therm')); add(T('Fan estimate','thermal-fan-est'))
                section('COOLING',5)
                if fan:
                    pwm,cap,target=map(lambda n:read(fan/n),('cur_pwm','pwm_cap','target_pwm'))
                    try: duty=100*float(pwm)/float(cap); goal=100*float(target)/float(cap); add(F(f'Fan PWM: {bar(duty)} {duty:.1f}% | Target {goal:.1f}%',5))
                    except (ValueError,ZeroDivisionError): add('Fan PWM: N/A')
                    tach=read(fan/'tach_enable'); add('Fan RPM: '+(read(fan/'rpm_measured') if tach=='1' else 'N/A (tach disabled/unreadable)'))
                else: add('Fan: N/A')
                section('BATTERY',6); dual(F('Charge: '+read(BAT/'capacity')+'%'),F('Voltage: '+num(BAT/'voltage_now',1e6,3)+' V')); dual(F('Current: '+num(BAT/'current_now',1000)+' mA'),F('Battery power: '+num(BAT/'power_now',1e6,2)+' W')); dual(T('Temperature','battery',num(BAT/'temp',10)),F('Capacity: '+num(BAT/'charge_full',1000)+' mAh')); dual(F('Cycles: '+read(BAT/'cycle_count')),F('Status: '+read(BAT/'status')))
                add('* EMC load may be unsupported')
                if p.poll() is not None: add('TegraStats stopped; restart monitor')
            visible=max(1,h-1); offset=max(0,min(offset,max(0,len(rows)-visible)))
            if dirty:
                st.erase()
                for y,row in enumerate(rows[offset:offset+visible]):
                    x=0
                    for txt,c in row:
                        if x>=w-1: break
                        try: st.addnstr(y,x,txt,w-1-x,sty(c))
                        except curses.error: pass
                        x+=len(txt)
                try: st.addnstr(h-1,0,'UP/DOWN: Scroll | Q: Exit',w-1,sty(1))
                except curses.error: pass
                st.noutrefresh(); curses.doupdate(); dirty=False
            key=st.getch()
            if key in (ord('q'),ord('Q')): break
            if key in (curses.KEY_UP,curses.KEY_DOWN,curses.KEY_NPAGE,curses.KEY_PPAGE):
                offset+= {curses.KEY_UP:-1,curses.KEY_DOWN:1,curses.KEY_NPAGE:visible,curses.KEY_PPAGE:-visible}[key]; dirty=True
    finally:
        p.terminate()
        try: p.wait(timeout=2)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
if __name__=='__main__':
    try: curses.wrapper(main)
    except KeyboardInterrupt: pass
