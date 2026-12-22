import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'karman_treftz')
outputs_pth.mkdir(parents=True, exist_ok=True)

inputs = (inputs_pth / 'karman_treftz.in').read_text().split()
beta = float(inputs[0])
eps = float(inputs[1])
tau = float(inputs[2])
nbp_list = inputs[3::3]
file_name_list = inputs[4::3]

with open(inputs_pth / 'karman_treftz.in') as f:
    subprocess.run([str(bin_pth / 'karman_treftz.exe')], stdin=f, cwd=outputs_pth, check=True)

(outputs_pth / 'grid_figs').mkdir(parents=True, exist_ok=True)

for nbp, file_name in zip(nbp_list, file_name_list):
    panels = int(nbp) - 1

    grid = np.loadtxt(outputs_pth / f'tec_{file_name}.dat', skiprows=3)
    x = grid[:,0]
    y = grid[:,1]

    fig = plt.figure(figsize=(16, 4))
    plt.plot(x, y, 'o-', markersize=1, linewidth=0.5, label=f'Karman-Trefftz ({beta}, {eps}, {tau}), {panels} panels')
    plt.axis('equal')
    plt.xlabel('x/c (%)')
    plt.ylabel('y/c (%)')
    plt.legend()
    plt.savefig(outputs_pth / 'grid_figs' / f'kt_b{beta}_e{eps}_t{tau}_{panels}.png', dpi=300, bbox_inches='tight')
    plt.close()