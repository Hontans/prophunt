"""step14c (sur step14b) : sur les clients, le signal PropHunt_Disguise n'arrive pas (seul l'etat des machines
« server » est recopie). On fait donc envoyer un signal local par les constructeurs des etats de Server_PropHunt,
qui s'executent aussi sur chaque client quand l'etat recopie change :
  Disguised (constructeur ...3222) -> Send PropHunt_ViewOn (nouveau, ...3560)
  Human     (constructeur ...3225) -> Send PropHunt_ViewOff (nouveau, ...3561)
Local_PropView : Idle --ViewOn ou Disguise--> IsLocalHunter ? Mine : Others ; Mine/Others --ViewOff ou Undisguise--> Idle.
Usage : python step14c_view_signal_from_state.py <entree = step14b> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
DIS, UND, ON, OFF = G(0x2e10), G(0x2e11), G(0x3560), G(0x3561)
NIDLE, NMINE, NOTH = G(0x3551), G(0x3506), G(0x3507)
SEND_ON, SEND_OFF = G(0x3562), G(0x3563)
for g in (ON, OFF, SEND_ON, SEND_OFF):
    assert g not in s, g
# 1) signaux (copie de PropHunt_Disguise)
i = s.find(f'<guid value="{DIS}"/>'); a = s.rfind('  <signal>\n', 0, i); b = s.find('  </signal>\n', i) + len('  </signal>\n')
tpl = s[a:b]
new = tpl.replace(DIS, ON).replace('PropHunt_Disguise', 'PropHunt_ViewOn') + tpl.replace(DIS, OFF).replace('PropHunt_Disguise', 'PropHunt_ViewOff')
s = s[:b] + new + s[b:]
# 2) sorties des noeuds d'etat de Local_PropView
def add_output(node, name, guid):
    global s
    i = s.find(f'<guid value="{node}"/>'); assert i > 0
    k = s.find('       </stateOutputs>\n', i); assert 0 < k - i < 1500
    s = s[:k] + f'        <Element>\n         <name value="{name}"/>\n         <guid value="{guid}"/>\n        </Element>\n' + s[k:]
add_output(NIDLE, 'PropHunt_ViewOn', ON)
add_output(NMINE, 'PropHunt_ViewOff', OFF)
add_output(NOTH, 'PropHunt_ViewOff', OFF)
def link(a, out, b, inp):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''
C1 = G(0x3552)
TR = G(0x3501)
gi = s.find(f'<guid value="{TR}"/>'); k = s.find('    </links>', gi)
s = s[:k] + link(NIDLE, 'PropHunt_ViewOn', C1, 'In') + link(NMINE, 'PropHunt_ViewOff', NIDLE, 'Select') + link(NOTH, 'PropHunt_ViewOff', NIDLE, 'Select') + s[k:]
# 3) constructeurs : Set -> Send
def add_send(ctor, set_node, send_guid, sig, name):
    global s
    gi = s.find(f'<guid value="{ctor}"/>'); assert gi > 0
    k = s.find('    </nodes>', gi)
    s = s[:k] + f'''     <Element>
      <header>
       <guid value="{send_guid}"/>
       <type value="send_signal"/>
       <context_guid value=""/>
       <ref_guid value="{sig}"/>
       <pos>
        <Element value="450"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Send Signal: {name}"/>
       <debugLabel value=""/>
       <target value="self"/>
      </detail>
     </Element>
''' + s[k:]
    k = s.find('    </links>', gi)
    s = s[:k] + link(set_node, 'Out', send_guid, 'In') + s[k:]
add_send(G(0x3222), G(0x3224), SEND_ON, ON, 'PropHunt_ViewOn')
add_send(G(0x3225), G(0x3227), SEND_OFF, OFF, 'PropHunt_ViewOff')
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
