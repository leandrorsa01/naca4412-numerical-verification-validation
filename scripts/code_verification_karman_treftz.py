import shutil
import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

alfa = float(0.0)
ITRT = -1
Re = 9e6

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'code_verification')
outputs_pth.mkdir(parents=True, exist_ok=True)

# Analitical Solution
(outputs_pth / 'solution').mkdir(parents=True, exist_ok=True)

grid_inputs = (inputs_pth / 'karman_treftz.in').read_text().split()
beta = float(grid_inputs[0])
eps = float(grid_inputs[1])
tau = float(grid_inputs[2])
nbp_list = grid_inputs[3::3]
file_name_list = grid_inputs[4::3]
inputs = [str(beta), str(eps), str(tau), str(alfa)]
for nbp in nbp_list:
    inputs.append(nbp)
    inputs.append('1')
inputs[-1] = '0'

solutions_karman_trefts_in = '\n'.join(inputs) + '\n'

subprocess.run([str(bin_pth / 'solution_karman_treftz.exe')], input=solutions_karman_trefts_in, text=True, cwd=(outputs_pth / 'solution'), check=True)
# ----------------------------------------------------------------------------------------------------------------------------------------------------

# asa2d Solution
grid_pth = outputs_pth / 'asa2d' / 'grid'
(outputs_pth / 'asa2d').mkdir(parents=True, exist_ok=True)
grid_pth.mkdir(parents=True, exist_ok=True)

with open(inputs_pth / 'karman_treftz.in') as f:
    subprocess.run([str(bin_pth / 'karman_treftz.exe')], stdin=f, cwd=grid_pth, check=True)

for old in (outputs_pth / 'asa2d').glob('res*.dat'):
    old.unlink()

for file_name in file_name_list:
    inputs = ['grid\\' + file_name + '.dat', str(ITRT), str(Re), str(alfa), str(0)]
    asa2d_in = '\n'.join(inputs) + '\n'
    (outputs_pth / 'asa2d' / 'asa2d.in').write_text(asa2d_in)
    try:
        subprocess.run([str(bin_pth / 'asa2d.exe')], cwd=(outputs_pth / 'asa2d'), check=True)
    finally:
        (outputs_pth / 'asa2d' / 'asa2d.in').unlink(missing_ok=True)

for tipo in ['panel', 'camlim', 'general_output']:
    destino = outputs_pth / 'asa2d' / tipo
    destino.mkdir(exist_ok=True)
    for f in (outputs_pth / 'asa2d').glob(f'{tipo}*.dat'):
        f.replace(destino / f.name)