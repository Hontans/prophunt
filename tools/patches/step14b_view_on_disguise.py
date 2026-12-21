"""step14b (remplace step14) : Local_PropView decide « c'est moi ? » au moment du deguisement.
step14 (timers) a echoue : les timers de Local_PropView ne tournent pas (etat Wait bloque, timers absents a l'execution).
Graphe : debut -> Idle ; Idle --PropHunt_Disguise--> IsLocalHunter ? Mine : Others ;
Mine/Others --PropHunt_Undisguise--> Idle. netType none (comme Unbound_SpectatorMode du jeu, qui utilise aussi IsLocalHunter). Plus aucun timer (Mine2 reste defini mais n'est plus utilise).
Usage : python step14b_view_on_disguise.py <entree = step13b_msg10> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SM, TR, BEG = G(0x3500), G(0x3501), G(0x3502)
MINE, OTH, NMINE, NOTH = G(0x3504), G(0x3505), G(0x3506), G(0x3507)
DIS, UND = G(0x2e10), G(0x2e11)
ISLOCAL = '2628fe66-0624-4ef1-83bf-7d999471e8aa'
IDLE, NIDLE, C1 = G(0x3550), G(0x3551), G(0x3552)
for g in (IDLE, NIDLE, C1):
    assert g not in s, g
for g in (SM, TR, MINE, OTH, DIS, UND):
    assert g in s, g
i = s.find(f'<guid value="{OTH}"/>'); k = s.find('</state>\n', i) + len('</state>\n')
s = s[:k] + f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{IDLE}"/>
   <scope_guid value="{SM}"/>
   <name value="Idle"/>
   <partnerGUID value=""/>
  </state>
''' + s[k:]
gi = s.find(f'<guid value="{TR}"/>\n    <scope_guid value="{SM}"/>'); assert gi > 0
ns = s.find('<nodes>', gi); le = s.find('</links>', gi) + len('</links>')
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
def stnode(g, ref, name, x, y, outs):
    o = '       <stateOutputs>\n' + ''.join(f'        <Element>\n         <name value="{n}"/>\n         <guid value="{t}"/>\n        </Element>\n' for n, t in outs) + '       </stateOutputs>\n'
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
nodes += stnode(NIDLE, IDLE, 'Idle', 150, 0, [('PropHunt_Disguise', DIS)])
nodes += node(C1, 'call condition', ISLOCAL, 400, 0, '       <nodeName value="IsLocalHunter"/>\n       <debugLabel value=""/>\n       <conditionType value="Script"/>\n')
nodes += stnode(NMINE, MINE, 'Mine', 650, -100, [('PropHunt_Undisguise', UND)])
nodes += stnode(NOTH, OTH, 'Others', 650, 100, [('PropHunt_Undisguise', UND)])
links = link(BEG, 'Out', NIDLE, 'Select')
links += link(NIDLE, 'PropHunt_Disguise', C1, 'In') + link(C1, 'True', NMINE, 'Select') + link(C1, 'False', NOTH, 'Select')
links += link(NMINE, 'PropHunt_Undisguise', NIDLE, 'Select') + link(NOTH, 'PropHunt_Undisguise', NIDLE, 'Select')
s = s[:ns] + '<nodes>\n' + nodes + '    </nodes>\n    <links>\n' + links + '    </links>' + s[le:]
i = s.find('<name value="Local_PropView"/>'); j = s.find('<netType value="local"/>', i); assert 0 < j - i < 300
s = s[:j] + '<netType value="none"/>' + s[j + len('<netType value="local"/>'):]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
