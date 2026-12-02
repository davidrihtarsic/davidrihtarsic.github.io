#!/usr/bin/env python3
"""Graf izhodne napake pri U_vh = 0 v odvisnosti od kompenzacijske napetosti U_komp
(invertirajoci sestevalnik, R1 = 1 kohm, R2 = 100 kohm, R3 = 1 Mohm).
Uporaba (v mapi projekta):  python3 425b_Kompenzacija_napetostnega_premika_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import subprocess, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '425b_Kompenzacija_napetostnega_premika'
subprocess.run(['ngspice', '-b', NAME + '.cir'], capture_output=True)
d = np.loadtxt('d.txt'); os.remove('d.txt')
x = d[:, 0]
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
ax.axhline(0, color='k', lw=.6)
for y, name, color, ls in ((d[:, 1], 'LM741', '#D55E00', '-'), (d[:, 3], 'OPA177', '#009E73', '--')):
    y = y * 1e3
    k, n = np.polyfit(x, y, 1)
    u0 = -n / k
    err = np.interp(0, x, y)
    ax.plot(x, y, ls, color=color, lw=2.2, label=name)
    ax.plot(u0, 0, 's', color=color, ms=6)
    print('%s: napaka pri U_komp = 0: %.3f mV, naklon %.2f mV/V, nicla pri U_komp = %.4f V' % (name, err, k, u0))
ax.set_xlabel('Kompenzacijska napetost U_komp (V)')
ax.set_ylabel('Izhodna napetost U_izh pri U_vh = 0 (mV)')
ax.set_title('Kompenzacija napetostnega premika z invertirajočim seštevalnikom')
ax.set_xlim(-2, 2); ax.grid(True, alpha=.3); ax.legend(fontsize=9)
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
