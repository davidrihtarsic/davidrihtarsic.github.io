#!/usr/bin/env python3
"""Graf izhodne napake zaradi vhodnega toka v odvisnosti od upornosti Rx.
Zazene ngspice za vec vrednosti parametra Rx (R1 = R2 = Rx) in nariše graf.
Uporaba (v mapi projekta):  python3 413_Vhodni_tokovi_graf.py
Potrebuje: ngspice, numpy, matplotlib."""
import re, subprocess, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

NAME = '413_Vhodni_tokovi'
OO = [('LM741', '#D55E00', '--'), ('TL081', '#56B4E9', '-'), ('OPA604', '#332288', '-.')]
VALS = ['1k', '2.2k', '4.7k', '10k', '22k', '47k', '100k', '220k', '470k', '1Meg', '2.2Meg', '4.7Meg', '10Meg']
SI = {'k': 1e3, 'Meg': 1e6}

def ohm(s):
    m = re.fullmatch(r'([\d.]+)(k|Meg)', s)
    return float(m.group(1)) * SI[m.group(2)]

cir = open(NAME + '.cir').read()
res = {k: [] for k, _, _ in OO}
for v in VALS:
    open('_tmp.cir', 'w').write(re.sub(r'\.param Rx=\S+', '.param Rx=' + v, cir))
    out = subprocess.run(['ngspice', '-b', '_tmp.cir'], capture_output=True).stdout.decode('latin1')
    for k, _, _ in OO:
        m = re.search(r'v\(uizh_%s\)\s*=\s*([-\d.e+]+)' % k.lower(), out)
        res[k].append(abs(float(m.group(1))) * 1e3)   # mV
R = np.array([ohm(v) for v in VALS]) / 1e3             # kOhm
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
for k, c, ls in OO:
    ax.loglog(R, res[k], ls, color=c, lw=1.8, marker='o', ms=4, label=k)
ax.set_xlabel('Upornost R = R₁ = R₂ (kΩ)'); ax.set_ylabel('|U_izh| pri U_vh = 0 (mV)')
ax.set_title('Napaka izhoda: pri majhnih R prevladuje napetostni premik,\npri velikih R vhodni tok')
ax.grid(True, which='both', alpha=.3); ax.legend(fontsize=9, loc='upper left')
fig.tight_layout(); fig.savefig(NAME + '_rezultat.png')
import os; os.remove('_tmp.cir')
for k, _, _ in OO:
    print(k, ['%.4g' % x for x in (res[k][0], res[k][3], res[k][-1])], 'mV pri 1k, 10k, 10Meg')
