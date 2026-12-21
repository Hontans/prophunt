"""step7b : la stat DarkSightBoost (1052) ne prend que des valeurs entieres (+0.5 ne fait rien, vu en jeu).
Change le pas du compte a rebours (noeud ...3214) et la periode du minuteur (...3210).
Usage : python step7b_countdown_step.py <hunters.xml avec step7> <sortie> <pas> <periode_s>"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
step, period = sys.argv[3], sys.argv[4]
# periode du minuteur
pat = r'(<guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3210"/>.*?<seconds value=")[^"]*(")'
s, n = re.subn(pat, r'\g<1>' + period + r'\g<2>', s, count=1, flags=re.S); assert n == 1
# pas du noeud d'ajout
pat = r'(<guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3214"/>.*?<Amount value=")[^"]*(")'
s, n = re.subn(pat, r'\g<1>' + step + r'\g<2>', s, count=1, flags=re.S); assert n == 1
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok pas', step, 'periode', period)
