"""Essai rapide : change le materiau du corps deguise (PropHunt_InvisibleBody).
usage : test_body_mtl.py <entree> <sortie> <materiau>"""
import sys
a,b,m=sys.argv[1:4]
s=open(a,encoding='utf-8',newline='').read()
i=s.index('<name value="PropHunt_InvisibleBody"/>')
k='<materialFileName value="'
j=s.index(k,i)+len(k); e=s.index('"',j)
assert e-i<900
open(b,'w',encoding='utf-8',newline='').write(s[:j]+m+s[e:])
print(s[j:e],'->',m)
