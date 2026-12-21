"""step14 : corrige « l'objet visible 1 frame chez les autres puis disparait » (serveur, 21/12).
Constat (client de sylvain) : les 2 chasseurs etaient dans Local_PropView::Mine -> IsLocalHunter etait vrai
pour le pote aussi. Cause probable : la condition est evaluee une seule fois, a la creation de l'objet,
quand les ids d'entite ne sont pas encore connus (0 == 0 -> vrai).
Correctif : debut -> etat Wait (1 s) -> IsLocalHunter ; et la condition est re-evaluee en boucle :
  Mine  --0,2 s--> IsLocalHunter ? Mine2 : Others
  Mine2 --0,2 s--> IsLocalHunter ? Mine  : Others
  Others --1 s--> IsLocalHunter ? Mine  : Others2   (Others2 idem vers Others)
Usage : python step14_recheck_local.py <entree> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SM, TR, BEG, COND = G(0x3500), G(0x3501), G(0x3502), G(0x3503)
MINE, OTH, NMINE, NOTH, MINE2, T1, T2, NMINE2 = G(0x3504), G(0x3505), G(0x3506), G(0x3507), G(0x3508), G(0x3509), G(0x350a), G(0x350b)
ISLOCAL = '2628fe66-0624-4ef1-83bf-7d999471e8aa'
WAIT, TWAIT, OTH2, TOTH, TOTH2, NWAIT, NOTH2 = (G(0x3540 + k) for k in range(7))
CW, CA, CB, CC, CD = (G(0x3548 + k) for k in range(5))
for g in (WAIT, TWAIT, OTH2, TOTH, TOTH2, NWAIT, NOTH2, CW, CA, CB, CC, CD):
    assert g not in s, g
for g in (SM, TR, MINE, OTH, MINE2, T1, T2):
    assert g in s, g

def block_end(tag, guid):
    i = s.find(f'<guid value="{guid}"/>'); assert i > 0, guid
    k = s.find(f'</{tag}>\n', i); assert k > 0
    return k + len(f'</{tag}>\n')
def insert_at(k, text):
    global s
    s = s[:k] + text + s[k:]

def state(g, n):
    return f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{SM}"/>
   <name value="{n}"/>
   <partnerGUID value=""/>
  </state>
'''
insert_at(block_end('state', OTH), state(WAIT, 'Wait') + state(OTH2, 'Others2'))

def timer(g, scope, n, sec):
    return f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{scope}"/>
   <name value="{n}"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="{sec}"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="false"/>
   </flags>
  </timer>
'''
insert_at(block_end('timer', T2),
          timer(TWAIT, WAIT, 'PropHunt_ViewWait', '1') +
          timer(TOTH, OTH, 'PropHunt_ViewRecheck1', '1') +
          timer(TOTH2, OTH2, 'PropHunt_ViewRecheck2', '1'))

# --- graphe de transitions : on le remplace entierement
gi = s.find(f'<guid value="{TR}"/>\n    <scope_guid value="{SM}"/>'); assert gi > 0
ns = s.find('<nodes>', gi); le = s.find('</links>', gi) + len('</links>')
assert 0 < ns < le

def node(guid, typ, ref, x, y, detail):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="{y}"/>
       </pos>
      </header>
      <detail>
{detail}      </detail>
     </Element>
'''
def cond(g, x, y):
    return node(g, 'call condition', ISLOCAL, x, y, '       <nodeName value="IsLocalHunter"/>\n       <debugLabel value=""/>\n       <conditionType value="Script"/>\n')
def stnode(g, ref, name, x, y, outs):
    if outs:
        o = '       <stateOutputs>\n' + ''.join(f'        <Element>\n         <name value="{n}"/>\n         <guid value="{t}"/>\n        </Element>\n' for n, t in outs) + '       </stateOutputs>\n'
    else:
        o = '       <stateOutputs />\n'
    return node(g, 'state', ref, x, y, f'       <nodeName value="{name}"/>\n       <debugLabel value=""/>\n{o}')
def link(a, out, b, inp):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''
nodes = node(BEG, 'begin_state', '', 0, 0, '       <nodeName value="Local_PropView"/>\n       <debugLabel value=""/>\n')
nodes += stnode(NWAIT, WAIT, 'Wait', 150, 0, [('PropHunt_ViewWait', TWAIT)])
nodes += cond(CW, 350, 0)
nodes += stnode(NMINE, MINE, 'Mine', 600, -200, [('PropHunt_HideOwnTick1', T1)])
nodes += stnode(NMINE2, MINE2, 'Mine2', 1100, -200, [('PropHunt_HideOwnTick2', T2)])
nodes += stnode(NOTH, OTH, 'Others', 600, 200, [('PropHunt_ViewRecheck1', TOTH)])
nodes += stnode(NOTH2, OTH2, 'Others2', 1100, 200, [('PropHunt_ViewRecheck2', TOTH2)])
nodes += cond(CA, 850, -250) + cond(CB, 1350, -250) + cond(CC, 850, 250) + cond(CD, 1350, 250)
links = link(BEG, 'Out', NWAIT, 'Select')
links += link(NWAIT, 'PropHunt_ViewWait', CW, 'In') + link(CW, 'True', NMINE, 'Select') + link(CW, 'False', NOTH, 'Select')
links += link(NMINE, 'PropHunt_HideOwnTick1', CA, 'In') + link(CA, 'True', NMINE2, 'Select') + link(CA, 'False', NOTH, 'Select')
links += link(NMINE2, 'PropHunt_HideOwnTick2', CB, 'In') + link(CB, 'True', NMINE, 'Select') + link(CB, 'False', NOTH, 'Select')
links += link(NOTH, 'PropHunt_ViewRecheck1', CC, 'In') + link(CC, 'True', NMINE, 'Select') + link(CC, 'False', NOTH2, 'Select')
links += link(NOTH2, 'PropHunt_ViewRecheck2', CD, 'In') + link(CD, 'True', NMINE, 'Select') + link(CD, 'False', NOTH, 'Select')
s = s[:ns] + '<nodes>\n' + nodes + '    </nodes>\n    <links>\n' + links + '    </links>' + s[le:]
# l'ancien noeud condition 3503 disparait : il ne doit plus etre reference
assert COND not in s[ns:ns + len(nodes) + len(links) + 200]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
