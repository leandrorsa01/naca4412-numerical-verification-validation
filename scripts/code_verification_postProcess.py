from matplotlib.ticker import NullFormatter
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

scripts_pth = Path(__file__).parent
solution_out_pth = Path(scripts_pth.parent / 'outputs' / 'code_verification' / 'solution')
asa2d_out_pth = Path(scripts_pth.parent / 'outputs' / 'code_verification' / 'asa2d')
outputs_pth = Path(scripts_pth.parent / 'outputs' / 'code_verification' / 'postProcess')
outputs_pth.mkdir(parents=True, exist_ok=True)

ncp_list = []
e_max = []
e_rms = []
ideal_xc_upper_list = []
e_upper_list = []

for ideal_cp_file, real_cp_file in zip(sorted(solution_out_pth.glob('*.dat')), sorted((asa2d_out_pth / 'panel').glob('*.dat'))):
    ideal_cp_list = np.loadtxt(ideal_cp_file, comments=['variables', 'ZONE'])
    sim_cp_list = np.loadtxt(real_cp_file, comments=['variables', 'ZONE'])

    ncp = len(ideal_cp_list)

    dx = (sim_cp_list[:,0] - ideal_cp_list[:,0]) / 100
    dy = (sim_cp_list[:,1] - ideal_cp_list[:,1]) / 100
    e = np.sqrt(dx**2 + dy**2)

    ideal_xc_list = ideal_cp_list[:,0]  
    ideal_xc_upper_list.append(ideal_xc_list[(ncp//2):])
    e_upper_list.append(e[ncp//2:])
    ncp_list.append(ncp)
    e_max.append(e.max())
    e_rms.append(np.sqrt(np.mean(e**2)))

plt.figure()
for ncp, marker in zip([50, 100, 200], ['o', 's', '^']):
    i = ncp_list.index(ncp)

    plt.plot(ideal_xc_upper_list[i] / 100, e_upper_list[i], 'k-', marker=marker, mfc='white', markersize=4, linewidth=1, label=f'{ncp} panels')
plt.xlabel('$x/c$, upper surface')
plt.ylabel('$e_g/c$')
plt.legend(frameon=False)
plt.savefig(outputs_pth / 'geometric_error_xc.png', dpi=300, bbox_inches='tight')
plt.close()

r = max(ncp_list) / np.array(ncp_list)
p_max, b_max = np.polyfit(np.log(r), np.log(e_max), 1)
p_rms, b_rms = np.polyfit(np.log(r), np.log(e_rms), 1)

r_line = np.array([1, 8])
plt.figure()
plt.loglog(r, e_max, 'ko', mfc='white', label=f'$L_\\infty$, p = {p_max:.2f}')
plt.loglog(r, e_rms, 'ks', mfc='white', label=f'$L_2$, p = {p_rms:.2f}')
plt.loglog(r_line, np.exp(b_max) * r_line**p_max, 'k-', linewidth=1)
plt.loglog(r_line, np.exp(b_rms) * r_line**p_rms, 'k-', linewidth=1)
plt.xticks(range(1, 9), range(1, 9))
plt.gca().xaxis.set_minor_formatter(NullFormatter())
plt.xlabel('$r=h_i/h_1$')
plt.ylabel('$e_g$')
plt.legend(frameon=False)
plt.savefig(outputs_pth / 'geometric_error_order.png', dpi=300, bbox_inches='tight')
plt.close()

resint = np.loadtxt(asa2d_out_pth / 'resint_potential_0.00.dat')
cl_exact = ideal_cp_list[0,3]

e_cl_gamma = np.abs(resint[:,1] - cl_exact)
e_cl_p = np.abs(resint[:,2] - cl_exact)
e_cd = np.abs(resint[:,4])

e_cp_max = []
e_cp_rms = []
for ncp in resint[:,0].astype(int):
    ideal_cp_list = np.loadtxt(solution_out_pth / f'ktreftz_0.00_{ncp}.dat', comments=['variables', 'ZONE'])
    sim_cp_list = np.loadtxt(asa2d_out_pth / 'panel' / f'panel_0.00_{ncp}.dat', comments=['variables', 'ZONE'])

    e_cp = np.abs(sim_cp_list[:,2] - ideal_cp_list[:,2])
    e_cp = e_cp[ideal_cp_list[:,0] < 99]
    e_cp_max.append(e_cp.max())
    e_cp_rms.append(np.sqrt(np.mean(e_cp**2)))

r = resint[:,0].max() / resint[:,0]
fine = r <= 2.5

plt.figure()
for error, marker, name in zip([e_cp_max, e_cp_rms, e_cl_gamma, e_cl_p, e_cd],
                               ['o', 's', '^', 'D', 'v'],
                               ['$L_\\infty(C_p)$', '$L_2(C_p)$', '$C_l$ (circulation)', '$C_l$ (pressure)', '$C_d$']):
    error = np.array(error)
    p, b = np.polyfit(np.log(r[fine]), np.log(error[fine]), 1)
    plt.loglog(r, error, 'k', linestyle='none', marker=marker, mfc='white', label=f'{name}, p = {p:.2f}')
    plt.loglog(r_line, np.exp(b) * r_line**p, 'k-', linewidth=1, zorder=3)
plt.xticks(range(1, 9), range(1, 9))
plt.xticks(np.arange(1, 8, 0.2), minor=True)
plt.gca().xaxis.set_minor_formatter(NullFormatter())
plt.xlabel('$r=h_i/h_1$')
plt.ylabel('$e(\\phi)$')
plt.legend(frameon=False)
plt.savefig(outputs_pth / 'discretization_error_order.png', dpi=300, bbox_inches='tight')
plt.close()