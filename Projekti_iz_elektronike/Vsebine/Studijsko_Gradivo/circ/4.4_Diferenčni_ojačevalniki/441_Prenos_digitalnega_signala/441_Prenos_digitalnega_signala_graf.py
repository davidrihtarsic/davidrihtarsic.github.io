#!/usr/bin/env python3
"""Graf prenosa digitalnega signala po dveh vodnikih z motnjami in odstevalnika z LM358.
Uporaba (v mapi projekta):  python3 441_Prenos_digitalnega_signala_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import subprocess, os, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '441_Prenos_digitalnega_signala'
subprocess.run(['ngspice', '-b', NAME + '.cir'], capture_output=True)
d = np.loadtxt('d.txt'); os.remove('d.txt')
t = d[:, 0] * 1e3
sig, line_sig, line_gnd, out = d[:, 1], d[:, 3], d[:, 5], d[:, 7]
fig, ax = plt.subplots(3, 1, figsize=(8, 7), dpi=200, sharex=True, sharey=True)
ax[0].plot(t, sig, color='k', lw=1.4)
ax[0].set_title('Poslani signal SIG')
ax[1].plot(t, line_sig, color='#D55E00', lw=.8, label='SIG+EM')
ax[1].plot(t, line_gnd, color='#0072B2', lw=.8, label='GND+EM')
ax[1].set_title('Napetosti na koncu vodnikov (z motnjami)')
ax[1].legend(fontsize=8, loc='upper right', ncol=2)
ax[2].plot(t, out, color='#009E73', lw=1.4)
ax[2].set_title('Izhod odštevalnika OUT1')
for a in ax:
    a.grid(True, alpha=.3); a.set_ylabel('U (V)')
ax[2].set_xlabel('t (ms)'); ax[2].set_xlim(0, 1); ax[2].set_ylim(-2.8, 7.2)
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
hi = ((t > .08) & (t < .2)) | ((t > .48) & (t < .6))
lo = ((t > .28) & (t < .4)) | ((t > .68) & (t < .8))
for name, x in (('SIG+EM', line_sig), ('GND+EM', line_gnd), ('OUT1', out)):
    print('%-7s high %.2f..%.2f V | low %.2f..%.2f V' % (name, x[hi].min(), x[hi].max(), x[lo].min(), x[lo].max()))
