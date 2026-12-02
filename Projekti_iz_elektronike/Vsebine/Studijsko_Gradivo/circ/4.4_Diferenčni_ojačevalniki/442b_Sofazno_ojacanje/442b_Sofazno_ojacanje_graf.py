#!/usr/bin/env python3
"""Graf izhodne napetosti diferencnega sistema (A = 10) pri sofazni vhodni napetosti.
Uporaba (v mapi projekta):  python3 442b_Sofazno_ojacanje_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import subprocess, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '442b_Sofazno_ojacanje'
subprocess.run(['ngspice', '-b', NAME + '.cir'], capture_output=True)
d = np.loadtxt('d.txt'); os.remove('d.txt')
x = d[:, 0]
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
for col, name, color, ls in ((1, 'a) enaki upori', '#009E73', '-'),
                             (3, 'b) samo R4 za 1 % večji', '#0072B2', '--'),
                             (5, 'c) vsi štirje za 1 %, najslabši primer', '#D55E00', '-.')):
    y = d[:, col]
    k = np.polyfit(x, y, 1)[0]
    ax.plot(x, y * 1e3, ls, color=color, lw=2.2, label=name)
    cmrr = ', CMRR = %.1f dB' % (20 * np.log10(10 / abs(k))) if abs(k) > 1e-6 else ''
    print("%s: A'_s = %.5f%s, U_o(5 V) = %.2f mV" % (name, k, cmrr, np.interp(5, x, y) * 1e3))
ax.set_xlabel('Sofazna vhodna napetost U_S (V)')
ax.set_ylabel('Izhodna napetost U_o (mV)')
ax.set_title("Vpliv neenakih uporov na sofazno ojačanje (A' = 10, idealni OO)")
ax.set_xlim(-5, 5); ax.grid(True, alpha=.3); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
