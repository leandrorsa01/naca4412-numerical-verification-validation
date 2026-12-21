import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'karman-trefftz')

outputs_pth.mkdir(parents=True, exist_ok=True)

with open(inputs_pth / 'kt_21.in') as f:
    subprocess.run([str(bin_pth / 'karman_treftz.exe')], stdin=f, cwd=outputs_pth, check=True)

grid = np.loadtxt(outputs_pth / 'tec_kt_21.dat', skiprows=3)
x = grid[:,0]
y = grid[:,1]

fig = plt.figure(figsize=(16, 4))
plt.plot(x, y, 'o-', markersize=1, linewidth=0.5, label='Karman-Trefftz, 20 panels')
plt.axis('equal')
plt.xlabel('x/c (%)')
plt.ylabel('y/c (%)')
plt.legend()
plt.savefig(outputs_pth / 'kt_21.png', dpi=300, bbox_inches='tight')
plt.show()