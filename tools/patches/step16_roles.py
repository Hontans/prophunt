"""step16 (sur step15) : choix du role par carte de tarot, cote serveur.
Machine serveur Server_PropRole : Choice -> (carte The Sun) Hunter | (carte The Moon) Hider ; Hunter ou Hider -> (carte The World) Choice.
L'equipement de chaque role est donne par tools/patches/loadouts.js qui lit cet etat.
Usage : python step16_roles.py <entree> <sortie>"""
import sys
import xml.etree.ElementTree as ET
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SUN, MOON, WORLD = '2eConsumableTarotWC0050TheSun', '2eConsumableTarotWC0043TheMoon', '2eConsumableTarotWC0042TheWorld'
EV = ['TarotCardUsed', 'TarotCardUsedServer', 'TarotCardUsedClient']
SM, TR, BEG = G(0x3a00), G(0x3a01), G(0x3a02)
ST = {'Choice': G(0x3a10), 'Hunter': G(0x3a11), 'Hider': G(0x3a12)}
ND = {'Choice': G(0x3a18), 'Hunter': G(0x3a19), 'Hider': G(0x3a1a)}
SG = {'PropHunt_RoleHunter': G(0x3a21), 'PropHunt_RoleHider': G(0x3a22), 'PropHunt_RoleChoice': G(0x3a23)}
assert P + '3a' not in s
def before(tag, xml):
    global s
    assert s.count(tag) == 1, (tag, s.count(tag)); s = s.replace(tag, xml + tag)
def E(name, value): return f'<{name} value="{value}"/>'
VIEWON = G(0x3560)
i = s.index(f'<guid value="{VIEWON}"/>'); a = s.rfind('  <signal>', 0, i); b = s.index('  </signal>\n', i) + len('  </signal>\n')
tpl = s[a:b]
s = s[:b] + ''.join(tpl.replace(VIEWON, g).replace('PropHunt_ViewOn', n) for n, g in SG.items()) + s[b:]
before(' </state_machines>', f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{G(0x2e03)}"/>
   <name value="Server_PropRole"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{TR}"/>
   <netType value="server"/>
   <partnerGUID value=""/>
  </state_machine>
''')
before('\n </states>', ''.join(f'''
  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{SM}"/>
   <name value="{n}"/>
   <partnerGUID value=""/>
  </state>''' for n, g in ST.items()))
def node(g, typ, ref, x, y, name, extra=''): return f'''     <Element>
      <header>
       <guid value="{g}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="{y}"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
{extra}      </detail>
     </Element>
'''
def link(a, o, b, i): return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{i}"/>
     </Element>
'''
def graph(g, scope, name, typ, ctx, nodes, links): return f'''
  <Element>
   <header>
    <guid value="{g}"/>
    <scope_guid value="{scope}"/>
    <name value="{name}"/>
    <type value="{typ}"/>
    <context_guid value="{ctx}"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{nodes}    </nodes>
    <links>
{links}    </links>
   </detail>
  </Element>'''
def outs(names): return '       <stateOutputs>\n' + ''.join(f'''        <Element>
         <name value="{n}"/>
         <guid value="{SG[n]}"/>
        </Element>
''' for n in names) + '       </stateOutputs>\n'
def switch(vals): return '''       <typeId>
        <domain value="env"/>
        <guid value="02b79308-c51c-4841-99ec-c887577217a7"/>
       </typeId>
       <cases>
''' + ''.join(f'''        <Element>
         <value value="{v}"/>
         <label value="{v}"/>
        </Element>
''' for v in vals) + '       </cases>\n'
H, D, C = SG
g = graph(TR, SM, 'Transitions', 'transition', '',
    node(BEG, 'begin_state', '', 0, 0, 'Server_PropRole')
    + node(ND['Choice'], 'state', ST['Choice'], 200, 0, 'Choice', outs([H, D]))
    + node(ND['Hunter'], 'state', ST['Hunter'], 450, -100, 'Hunter', outs([C]))
    + node(ND['Hider'], 'state', ST['Hider'], 450, 100, 'Hider', outs([C])),
    link(BEG, 'Out', ND['Choice'], 'Select') + link(ND['Choice'], H, ND['Hunter'], 'Select') + link(ND['Choice'], D, ND['Hider'], 'Select')
    + link(ND['Hunter'], C, ND['Choice'], 'Select') + link(ND['Hider'], C, ND['Choice'], 'Select'))
def receiver(base, scope, table):
    gr, b, sw, cl, sw2 = (G(base + k) for k in range(5)); sends = [G(base + 5 + k) for k in range(len(table))]
    n = node(b, 'begin_signal_receiver', '', 0, 0, 'OnItemEvent') + node(sw, 'switch', '', 170, 0, 'Switch', switch(EV)) \
        + node(cl, 'call_function', 'd812968d-6f6e-4c44-9ec1-1fa876b95dae', 170, 160, 'Utils::GetEntityClassName',
               '       <functionType value="EnvGlobal"/>\n       <functionMode value="munctional"/>\n       <Entity value="0"/>\n') \
        + node(sw2, 'switch', '', 420, 0, 'Switch', switch([c for c, _ in table])) \
        + ''.join(node(sg, 'send_signal', SG[sig], 700, 100 * k, 'Send Signal: ' + sig, '       <target value="self"/>\n') for k, (sg, (_, sig)) in enumerate(zip(sends, table)))
    l = link(b, 'Out', sw, 'In') + link(b, 'Event', sw, 'Value') + link(b, 'WeaponId', cl, 'Entity') + link(cl, 'Name', sw2, 'Value') \
        + ''.join(link(sw, e, sw2, 'In') for e in EV) + ''.join(link(sw2, c, sg, 'In') for sg, (c, _) in zip(sends, table))
    return graph(gr, scope, 'OnItemEvent', 'signal_receiver', '3f27b768-8ff9-4242-a29b-fb3d1e9ae198', n, l)
g += receiver(0x3a30, ST['Choice'], [(SUN, H), (MOON, D)]) + receiver(0x3a40, ST['Hider'], [(WORLD, C)]) + receiver(0x3a50, ST['Hunter'], [(WORLD, C)])
assert s.count('</Element></graphs>') == 1
k = s.index('</graphs>'); s = s[:k] + g + s[k:]
ET.fromstring(s.encode('utf-8'))
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('xml ok')
