import shutil
import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

alfa = [-4, -3, -2, -1, 0, 1, 2]
ITRT = 0
Re = 9e6

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'airfoil_sim')
outputs_pth.mkdir(parents=True, exist_ok=True)

grid_pth = outputs_pth / 'grids'
grid_pth.mkdir(parents=True, exist_ok=True)

shutil.copy(inputs_pth / 'grid_naca4.in', grid_pth / 'grid_naca4.in')
try:
    subprocess.run([str(bin_pth / 'grid_naca4.exe')], cwd=grid_pth, check=True)
finally:
    (grid_pth / 'grid_naca4.in').unlink(missing_ok=True)

for old in (outputs_pth).glob('res*.dat'):
    old.unlink()

grid_inputs = (inputs_pth / 'grid_naca4.in').read_text().split()
A = grid_inputs[0]
B = grid_inputs[1]
CD = grid_inputs[2]
nbp_list = grid_inputs[3::3]
file_name_list = grid_inputs[4::3]

for file_name in file_name_list:
    inputs = ['grids\\' + file_name + '.dat', str(ITRT), str(Re)]
    for a in alfa:
        inputs.append(str(a))
        inputs.append('1')
    inputs[-1] = '0'
    asa2d_in = '\n'.join(inputs) + '\n'
    (outputs_pth / 'asa2d.in').write_text(asa2d_in)
    try:
        subprocess.run([str(bin_pth / 'asa2d.exe')], cwd=(outputs_pth), check=True)
    finally:
        (outputs_pth / 'asa2d.in').unlink(missing_ok=True)

for tipo in ['panel', 'camlim', 'general_output', 'resint_potential', 'resloc_potential', 'resint_final', 'resloc_final']:
    destino = outputs_pth / tipo
    destino.mkdir(exist_ok=True)
    for f in (outputs_pth).glob(f'{tipo}*.dat'):
        f.replace(destino / f.name)