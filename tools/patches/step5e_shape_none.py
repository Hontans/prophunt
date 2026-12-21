"""Etape 5e : Server_PropShape commence dans Shape_none (aucun modele sur le chasseur).
Avant, Shape_barrel etait actif des le depart : le modele du tonneau etait pose (invisible) sur le
chasseur humain et pouvait bloquer son interaction. Retour a Shape_none sur PropHunt_Undisguise.
Usage : python step5e_shape_none.py <source step5d> <sortie>"""
import sys, re
sys.path.insert(0, __file__.rsplit('/', 1)[0] if '/' in __file__ else '.')
from props_list import PROPS
src, dst = sys.argv[1:3]
x = open(src, encoding='utf-8').read()
def G(n): return '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3%03x' % n
SM, SM_NB = G(1), G(3)
ST_NONE, NODE_NONE = G(0x3f), G(0x5f)  # 0x37/0x57 avant l'arbre (8e objet)
UNDIS = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e11'
SIG = {s: G(0x10 + i) for i, (s, _, _) in enumerate(PROPS)}
NODE = {s: G(0x50 + i) for i, (s, _, _) in enumerate(PROPS)}
assert ST_NONE not in x
t = '\n </states>\n'; assert x.count(t) == 1
x = x.replace(t, f'''
  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{ST_NONE}"/>
   <scope_guid value="{SM}"/>
   <name value="Shape_none"/>
   <partnerGUID value=""/>
  </state>''' + t)
def link(a, o, b, i):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{i}"/>
     </Element>
'''
undis_out = f'''        <Element>
         <name value="PropHunt_Undisguise"/>
         <guid value="{UNDIS}"/>
        </Element>
'''
gi = x.index(f'<guid value="{G(2)}"/>')
ge = x.index('</links>', gi)
g = x[gi:ge]
# each shape node also leaves on Undisguise
n = g.count('       </stateOutputs>')
assert n == len(PROPS), n
g = g.replace('       </stateOutputs>', undis_out + '       </stateOutputs>')
outs = ''.join(f'''        <Element>
         <name value="PropHunt_Shape_{s}"/>
         <guid value="{SIG[s]}"/>
        </Element>
''' for s, _, _ in PROPS)
none_node = f'''     <Element>
      <header>
       <guid value="{NODE_NONE}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ST_NONE}"/>
       <pos>
        <Element value="100"/>
        <Element value="200"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Shape_none"/>
       <debugLabel value=""/>
       <stateOutputs>
{outs}       </stateOutputs>
      </detail>
     </Element>
'''
k = g.index('    </nodes>')
g = g[:k] + none_node + g[k:]
old = link(SM_NB, 'Out', NODE[PROPS[0][0]], 'Select')
assert g.count(old) == 1
g = g.replace(old, link(SM_NB, 'Out', NODE_NONE, 'Select')
              + ''.join(link(NODE_NONE, f'PropHunt_Shape_{s}', NODE[s], 'Select') + link(NODE[s], 'PropHunt_Undisguise', NODE_NONE, 'Select') for s, _, _ in PROPS))
x = x[:gi] + g + x[ge:]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
