import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

number_grids = '10'

scripts_pth = Path(__file__).parent
uncertainty_pth = Path(scripts_pth.parent / 'outputs' / 'solution_verification' / f'{number_grids}_grids' / 'postProcess')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'validation')
outputs_pth.mkdir(parents=True, exist_ok=True)

# Experimental data: NACA Report 824, page 141, Re = 9e6 (diamonds)
alfa_exp = [-4.25, -2.15, -0.30, 1.80, 3.84, 5.73, 7.65]
cl_exp = [-0.035, 0.180, 0.408, 0.605, 0.832, 1.025, 1.230]

cl_polar_exp = [-0.675, -0.473, -0.270, -0.043, 0.167, 0.400, 0.610, 0.830, 1.033]
cd_polar_exp = [0.0088, 0.0077, 0.0066, 0.0062, 0.0060, 0.0060, 0.0060, 0.0066, 0.0081]

cm_exp = -0.092

# Experimental uncertainty: half of a division of the plot
U_cl_exp = 0.1 / 2
U_cd_exp = 0.001 / 2
U_cm_exp = 0.025 / 2

# Input uncertainty: angle of attack (°), assumed
U_alfa = 0.1

# Simulation (S) and numerical uncertainty (U_num), from the solution verification
table = np.loadtxt(uncertainty_pth / 'uncertainty_table.dat', usecols=(0, 1, 3)).reshape(5, -1, 3)
alfa = table[0,:,0]
S_list = [table[i,:,1] for i in range(5)]
U_num_list = [table[i,:,2] for i in range(5)]

# Cm: from c/2 (asa2d) to c/4 (Report 824)
S_list[4] = -S_list[4] - S_list[1] / 4
U_num_list[4] = U_num_list[4] + U_num_list[1] / 4

# Experiment (D) at the angles of the simulation
a, b = np.polyfit(alfa_exp, cl_exp, 1)
D_cl = a * alfa + b
D_cd = np.interp(D_cl, cl_polar_exp, cd_polar_exp)
D_cm = np.full(len(alfa), cm_exp)

D_list = [D_cl, D_cl, D_cd, D_cd, D_cm]
U_exp_list = [U_cl_exp, U_cl_exp, U_cd_exp, U_cd_exp, U_cm_exp]

name_list = ['$C_l$ (circulation)', '$C_l$ (pressure)', '$C_d$ ($\\delta^*+\\tau_w$)', '$C_d$ (Squire-Young)', '$C_{m,c/4}$']
file_name_list = ['cl_circulation', 'cl_pressure', 'cd_total', 'cd_squire_young', 'cm']
marker_list = ['^', 'D', 'v', 's', 'o']

results = ['# alfa   S             D             E             U_num         U_in          U_exp         U_val         E-U_val       E+U_val']

for S, U_num, D, U_exp, name, file_name, marker in zip(S_list, U_num_list, D_list, U_exp_list, name_list, file_name_list, marker_list):
    E = S - D
    U_in = np.abs(np.gradient(S, alfa)) * U_alfa
    U_exp = np.full(len(alfa), U_exp)
    U_val = np.sqrt(U_num**2 + U_in**2 + U_exp**2)

    results.append(f'# {file_name}')
    for line in zip(alfa, S, D, E, U_num, U_in, U_exp, U_val, E - U_val, E + U_val):
        results.append(f'{line[0]:6.2f}' + ''.join(f'  {value:12.6f}' for value in line[1:]))

    # simulation and experiment
    plt.figure()
    plt.errorbar(alfa, S, yerr=U_num, color='k', linestyle='none', elinewidth=1, barsabove=True, marker=marker, mfc='none', capsize=4, label=name)
    plt.errorbar(alfa, D, yerr=U_exp, color='k', linestyle='none', elinewidth=1, barsabove=True, marker='x', capsize=4, label='Experimental (Report 824)')
    plt.xlabel('$\\alpha$ (°)')
    y_min, y_max = plt.ylim()
    plt.ylim(y_min, y_max + 0.2 * (y_max - y_min))
    plt.ylabel(name)
    plt.legend(frameon=False, loc='upper left')
    plt.savefig(outputs_pth / f'{file_name}_comparison.png', dpi=300, bbox_inches='tight')
    plt.close()

    # comparison error, the modelling error is inside the bar
    plt.figure()
    plt.errorbar(alfa, E, yerr=U_val, color='k', linestyle='none', elinewidth=1, barsabove=True, marker=marker, mfc='white', capsize=4, label=f'E, {name}')
    plt.axhline(0, color='k', linewidth=0.7, linestyle='--')
    plt.xlabel('$\\alpha$ (°)')
    y_min, y_max = plt.ylim()
    plt.ylim(y_min, y_max + 0.2 * (y_max - y_min))
    plt.ylabel('$E \\pm U_{val}$')
    plt.legend(frameon=False, loc='upper left')
    plt.savefig(outputs_pth / f'{file_name}_error.png', dpi=300, bbox_inches='tight')
    plt.close()

    # which uncertainty is the largest
    plt.figure()
    for U, U_marker, U_name in zip([U_num, U_in, U_exp, U_val], ['o', '^', 's', 'D'], ['$U_{num}$', '$U_{in}$', '$U_{exp}$', '$U_{val}$']):
        plt.semilogy(alfa, U, 'k-', linewidth=0.7, marker=U_marker, mfc='white', label=U_name)
    plt.xlabel('$\\alpha$ (°)')
    plt.ylabel(f'U, {name}')
    plt.legend(frameon=False)
    plt.savefig(outputs_pth / f'{file_name}_uncertainties.png', dpi=300, bbox_inches='tight')
    plt.close()

(outputs_pth / 'validation_table.dat').write_text('\n'.join(results) + '\n')
print('\n'.join(results))
