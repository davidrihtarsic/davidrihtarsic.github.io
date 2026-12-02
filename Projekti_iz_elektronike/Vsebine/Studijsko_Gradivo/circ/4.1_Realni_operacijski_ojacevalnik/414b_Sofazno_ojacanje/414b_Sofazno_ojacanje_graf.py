#!/usr/bin/env python3
"""Graf izhodne napetosti OO, katerega oba vhoda sta povezana skupaj na U_vh
(diferencna napetost je nic, sofazna napetost je enaka U_vh, brez povratne vezi).
Zazene ngspice (.cir zapise d.txt) in narise graf.
Uporaba (v mapi projekta):  python3 414b_Sofazno_ojacanje_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import subprocess, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '414b_Sofazno_ojacanje'
subprocess.run(['ngspice', '-b', NAME + '.cir'], capture_output=True)
d = np.loadtxt('d.txt'); os.remove('d.txt')
x, lm741, opa177, tlc = d[:, 0], d[:, 1], d[:, 3], d[:, 5]

# Sofazno ojacanje = naklon premice v linearnem obmocju izhoda
m = np.abs(opa177) < 13
a_opa, b_opa = np.polyfit(x[m], opa177[m], 1)
# TLC2272 (napajanje +-5 V): veljavno vhodno obmocje je od -5 V do +4 V
ok = (x >= -5) & (x <= 4)
m = ok & (np.abs(tlc) < 3.5)
a_tlc, b_tlc = np.polyfit(x[m], tlc[m], 1)
u0 = -b_tlc / a_tlc

fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
ax.axhline(0, color='k', lw=.6)
ax.plot(x, lm741, '--', color='#D55E00', lw=2.2,
        label='LM741, ±15 V (nasičenje, %.1f V)' % lm741.mean())
ax.plot(x, opa177, ':', color='#009E73', lw=2.6,
        label='OPA177, ±15 V (A_sof = %.2f V/V)' % a_opa)
ax.plot(x[ok], tlc[ok], '-', color='#332288', lw=1.8,
        label='TLC2272, ±5 V (A_sof = %.2f V/V, prehod pri %.1f V)' % (a_tlc, u0))
ax.set_xlabel('Sofazna vhodna napetost U_vh (V)')
ax.set_ylabel('Izhodna napetost U_izh (V)')
ax.set_title('Oba vhoda skupaj na U_vh (U_d = 0), brez povratne vezi')
ax.set_ylim(-16, 16); ax.grid(True, alpha=.3); ax.legend(fontsize=8, loc='lower left')
ax.text(9.8, -13.5, 'TLC2272: model velja le za\nU_vh od −5 V do +4 V (vhodno območje)', fontsize=7, va='bottom', ha='right')
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
print('OPA177: A_sof = %.3f V/V, U_izh(0) = %.3f V' % (a_opa, b_opa))
print('TLC2272: A_sof = %.3f V/V, izhod preide skozi 0 pri U_vh = %.2f V' % (a_tlc, u0))
print('LM741: U_izh od %.2f V do %.2f V' % (lm741.min(), lm741.max()))
