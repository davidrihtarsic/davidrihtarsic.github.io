#!/usr/bin/env python3
"""Graf izhodne napetosti pri U_vh = 0 v odvisnosti od upornosti R_P1 (potenciometer
med sponkama 1 in 5 (offset null) OO LM741 v invertirajocem sistemu z ojacanjem -100.
Zazene ngspice (.cir izpise vrstice DATA) in narise graf.
Uporaba (v mapi projekta):  python3 424b_Kompenzacija_offset_null_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import subprocess, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '424b_Kompenzacija_offset_null'
GAIN = 101   # 1 + R2/R1
out = subprocess.run(['ngspice', '-b', NAME + '.cir'], capture_output=True).stdout.decode('latin1')
d = np.array([[float(v) for v in l.split()[1:3]] for l in out.splitlines() if l.startswith('DATA')])
r1, u = d[:, 0] / 1e3, d[:, 1]                        # R_P1 (kohm), U_izh (V)
i = np.where(np.diff(np.sign(u)))[0][0]               # zero crossing
r0 = r1[i] - u[i] * (r1[i + 1] - r1[i]) / (u[i + 1] - u[i])
mid = np.interp(5, r1, u)

fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
ax.axhline(0, color='k', lw=.6)
ax.plot(r1, u * 1e3, color='#D55E00', lw=2.2, label='LM741 (R₁ = 1 kΩ, R₂ = 100 kΩ)')
ax.plot(5, mid * 1e3, 'o', color='#332288', ms=6, label='sredina, R_P1 = 5 kΩ: %.0f mV' % (mid * 1e3))
ax.plot(r0, 0, 's', color='#009E73', ms=7, label=('U_izh = 0 pri R_P1 = %.2f kΩ' % r0).replace('.', ','))
ax.set_xlabel('Upornost R_P1 (kΩ), R_P2 = 10 kΩ − R_P1')
ax.set_ylabel('Izhodna napetost U_izh pri U_vh = 0 (mV)')
ax.set_title('Kompenzacija napetostnega premika s potenciometrom (offset null)')
ax.set_xlim(0, 10); ax.grid(True, alpha=.3); ax.legend(fontsize=9, loc='upper left')
sec = ax.secondary_yaxis('right', functions=(lambda y: y / GAIN, lambda y: y * GAIN))
sec.set_ylabel('Preračunano na vhod, U_izh / 101 (mV)')
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
print('tock: %d' % len(r1))
print('U_izh: R_P1=10 -> %.0f mV, 5k -> %.1f mV, 9990 -> %.0f mV' % (u[0] * 1e3, mid * 1e3, u[-1] * 1e3))
print('na vhodu: %.2f do %.2f mV; nicla pri R_P1 = %.3f kohm' % (u[0] / GAIN * 1e3, u[-1] / GAIN * 1e3, r0))
