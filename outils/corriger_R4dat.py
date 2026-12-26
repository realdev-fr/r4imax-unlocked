#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Recrée le R4.dat sans date d'expiration à partir du R4.dat V4.5 d'origine.
Usage : python3 corriger_R4dat.py R4.dat R4_corrige.dat"""
import hashlib, sys
AVANT = "5ef7990fe0a750648482e49ea75b13d462bae7d8141a90899a106de34da977c5"
APRES = "f1f701abaf77e0e088e2d9c5da2a8de68853c918848157706f83fe49a3ef0454"
PATCHS = [
    (0x65CC,  "1300009a", "130000ea"),  # date : la liste des jeux n'est plus vidée
    (0x1EE64, "f204008a", "0000a0e1"),  # date : plus de message rouge
    (0x495F4, "61f5",     "5efc"),      # contrôle n°1 : somme du programme
    (0x495FA, "66501e",   "b072b5"),    # contrôle n°2 : somme de la table de contrôle
]
src, dst = sys.argv[1:3]
d = bytearray(open(src, "rb").read())
if hashlib.sha256(d).hexdigest() != AVANT:
    sys.exit("Ce n'est pas le R4.dat V4.5 d'origine : arrêt.")
for pos, old, new in PATCHS:
    old, new = bytes.fromhex(old), bytes.fromhex(new)
    assert d[pos:pos + len(old)] == old
    d[pos:pos + len(new)] = new
assert hashlib.sha256(d).hexdigest() == APRES
with open(dst, "xb") as f:
    f.write(d)
print("OK :", dst)
