import shutil as cm
import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'grid_naca4')
outputs_pth.mkdir(parents=True, exist_ok=True)

inputs = (inputs_pth / 'grid_naca4.in').read_text().split()
A = int(inputs[0])
B = int(inputs[1])
CD = int(inputs[2])
panels = int(inputs[3])
file_name = inputs[4]

cm.copy(inputs_pth / 'grid_naca4.in', outputs_pth / 'grid_naca4.in')
try:
    subprocess.run([str(bin_pth / 'grid_naca4.exe')], cwd=outputs_pth, check=True)
finally:
    (outputs_pth / 'grid_naca4.in').unlink(missing_ok=True)

grid = np.loadtxt(outputs_pth / f'tec_{file_name}.dat', skiprows=3)
x = grid[:,0]
y = grid[:,1]

fig = plt.figure(figsize=(16, 4))
plt.plot(x, y, '-', markersize=1, linewidth=0.5, label=f'NACA {A}{B}{CD:02d}, {panels} panels')
plt.axis('equal')
plt.xlabel('x/c (%)')
plt.ylabel('y/c (%)')
plt.legend()
plt.savefig(outputs_pth / f'{file_name}.png', dpi=300, bbox_inches='tight')
plt.show()