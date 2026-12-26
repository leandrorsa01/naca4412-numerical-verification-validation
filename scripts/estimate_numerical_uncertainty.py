import shutil
import numpy as np
import matplotlib.pyplot as plt
import subprocess
from pathlib import Path

alfa_list = ['m4.00', 'm3.00', 'm2.00', 'm1.00', '0.00', '1.00', '2.00']
number_var = '5'
number_grids = '10'
colunas = [0, 1, 2, 5, 6, 7]

scripts_pth = Path(__file__).parent
bin_pth = Path(scripts_pth.parent / 'bin')
inputs_pth = Path(scripts_pth.parent / 'inputs')
airfoil_sim_pth = Path(scripts_pth.parent / 'outputs' / 'airfoil_sim')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'solution_verification' / f'{number_grids}_grids')
outputs_pth.mkdir(parents=True, exist_ok=True)

for alfa in alfa_list:
    alfa_pth = outputs_pth / f'alfa_{alfa}'
    alfa_pth.mkdir(parents=True, exist_ok=True)
    (alfa_pth / 'report_std.out').unlink(missing_ok=True)

    resint_final = np.loadtxt(airfoil_sim_pth / 'resint_final' / f'resint_final_{alfa}.dat')
    np.savetxt(alfa_pth / f'resint_final_{alfa}.dat', resint_final[::-1, colunas], fmt=['%d'] + ['%.9f'] * 5)

    inputs = ['1', 'report', f'resint_final_{alfa}.dat', '0', number_var, number_grids]
    subprocess.run(bin_pth / 'Estimate_numerical_uncertainty.exe', input='\n'.join(inputs) + '\n', text=True, cwd=alfa_pth, check=True)
# ----------------------------------------------------------------------------------------------------------------------------------------------------

# Post Processing
postProcess_pth = outputs_pth / 'postProcess'
postProcess_pth.mkdir(parents=True, exist_ok=True)

n_plot = 10
r_max = 3.5
alfa_values = [float(alfa.replace('m', '-')) for alfa in alfa_list]
alfa_markers = ['s', 'D', '<', 'o', '>', '^', 'v']

name_list = ['$C_l$ (circulation)', '$C_l$ (pressure)', '$C_d$ ($\\delta^*+\\tau_w$)', '$C_d$ (Squire-Young)', '$C_m$']
file_name_list = ['cl_circulation', 'cl_pressure', 'cd_total', 'cd_squire_young', 'cm']
marker_list = ['^', 'D', 'v', 's', 'o']

table = ['# alfa   phi           phi_0         U             U(%)     fit']
phi_all = []
U_all = []

for i, (name, file_name, marker) in enumerate(zip(name_list, file_name_list, marker_list)):
    (postProcess_pth / file_name).mkdir(parents=True, exist_ok=True)
    table.append(f'# {file_name}')
    phi_list = []
    U_list = []
    grids_list = []
    fit_list = []

    # one figure for each angle
    for alfa, alfa_value in zip(alfa_list, alfa_values):
        tec_file = outputs_pth / f'alfa_{alfa}' / f'tec_report_{i + 1}.dat'
        tec = np.loadtxt(tec_file, comments=['variables', 'ZONE'])
        fit_name = tec_file.read_text().split('"')[9].replace('= ', '=').strip()

        grids = tec[:n_plot]
        fit = tec[-101:-1]
        fit = fit[fit[:,0] <= r_max]
        phi = tec[-1,1]
        U = tec[-1,2]

        phi_list.append(phi)
        U_list.append(U)
        grids_list.append(grids)
        fit_list.append(fit)
        table.append(f'{alfa_value:6.2f}  {phi:12.6f}  {fit[0,1]:12.6f}  {U:12.6f}  {100 * U / abs(phi):8.2f}     {fit_name}')

        plt.figure()
        plt.plot(grids[:,0], grids[:,1], 'k', linestyle='none', marker=marker, mfc='white', label=name)
        plt.plot(fit[:,0], fit[:,1], 'k-', linewidth=1, zorder=3, label=f'fit, {fit_name}')
        plt.errorbar(1, phi, yerr=U, fmt='none', ecolor='k', elinewidth=1, capsize=4, zorder=4, label=f'U = {U:.1e}')
        plt.xlim(0, r_max)
        plt.ticklabel_format(axis='y', useOffset=False)
        plt.xlabel('$r=h_i/h_1$')
        plt.ylabel(name)
        plt.legend(frameon=False, title=f'$\\alpha$ = {alfa_value:.0f}°')
        plt.savefig(postProcess_pth / file_name / f'{file_name}_{alfa}.png', dpi=300, bbox_inches='tight')
        plt.close()

    phi_all.append(phi_list)
    U_all.append(U_list)

    # all the angles in the same figure
    plt.figure()
    for alfa_value, alfa_marker, grids, fit, phi, U in zip(alfa_values, alfa_markers, grids_list, fit_list, phi_list, U_list):
        plt.plot(grids[:,0], grids[:,1], 'k', linestyle='none', marker=alfa_marker, mfc='white', label=f'$\\alpha$ = {alfa_value:.0f}°')
        plt.plot(fit[:,0], fit[:,1], 'k-', linewidth=0.7, zorder=3)
        plt.errorbar(1, phi, yerr=U, fmt='none', ecolor='k', elinewidth=0.7, capsize=4, zorder=4)
    y_min, y_max = plt.ylim()
    plt.ylim(y_min, y_max + 0.2 * (y_max - y_min))
    plt.xlim(0, r_max)
    plt.xlabel('$r=h_i/h_1$')
    plt.ylabel(name)
    plt.legend(frameon=False, ncol=4, loc='upper center')
    plt.savefig(postProcess_pth / f'{file_name}_convergence.png', dpi=300, bbox_inches='tight')
    plt.close()

    # coefficient for each angle
    plt.figure()
    plt.errorbar(alfa_values, phi_list, yerr=U_list, color='k', linestyle='none', elinewidth=1, barsabove=True, marker=marker, mfc='white', capsize=4, label=name)
    plt.xlabel('$\\alpha$ (°)')
    plt.ylabel(name)
    plt.legend(frameon=False)
    plt.savefig(postProcess_pth / f'{file_name}_alfa.png', dpi=300, bbox_inches='tight')
    plt.close()

# both Cl and both Cd in the same figure
for coef, file_name, j in zip(['$C_l$', '$C_d$'], ['cl', 'cd'], [[0, 1], [2, 3]]):
    plt.figure()
    for i in j:
        plt.errorbar(alfa_values, phi_all[i], yerr=U_all[i], color='k', linestyle='none', elinewidth=1, barsabove=True, marker=marker_list[i], mfc='none', capsize=4, label=name_list[i])
    plt.xlabel('$\\alpha$ (°)')
    plt.ylabel(coef)
    plt.legend(frameon=False)
    plt.savefig(postProcess_pth / f'{file_name}_alfa.png', dpi=300, bbox_inches='tight')
    plt.close()

# uncertainty (%) of all the coefficients
plt.figure()
for phi_list, U_list, name, marker in zip(phi_all, U_all, name_list, marker_list):
    plt.semilogy(alfa_values, 100 * np.array(U_list) / np.abs(phi_list), 'k-', linewidth=0.7, marker=marker, mfc='white', label=name)
y_min, y_max = plt.ylim()
plt.ylim(y_min, 5 * y_max)
plt.xlabel('$\\alpha$ (°)')
plt.ylabel('$U(\\phi)/|\\phi|$ (%)')
plt.legend(frameon=False, ncol=2, loc='upper center')
plt.savefig(postProcess_pth / 'U_alfa.png', dpi=300, bbox_inches='tight')
plt.close()

(postProcess_pth / 'uncertainty_table.dat').write_text('\n'.join(table) + '\n')
print('\n'.join(table))