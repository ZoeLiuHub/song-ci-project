import subprocess, sys, os
here = os.path.dirname(os.path.abspath(__file__))
data = os.path.join(here, 'data')
out = os.path.join(here, 'out')
os.makedirs(out, exist_ok=True)
steps = [['01_load_stats.py', data, out], ['02_seasons.py', out], ['03_distinctive.py', out],
         ['04_heatmaps.py', out], ['05_full_tables.py', out]]
for s in steps:
    print('running', s[0])
    r = subprocess.run([sys.executable, '-I', os.path.join(here, s[0])] + s[1:])
    if r.returncode != 0:
        sys.exit(1)
