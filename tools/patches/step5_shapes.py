"""Etape 5 : plusieurs formes. Ajoute a HunterBasic (apres step4) :
- un signal PropHunt_Shape_<nom> par objet de props_list.PROPS,
- une machine serveur Server_PropShape (un etat par forme, chacun avec SetGeometry de son modele
  sur l'emplacement "prop"), l'action SetGeometry du tonneau quittant l'etat Disguised,
- SetSelectedAbility : Switch sur AbilityName -> PropHunt_Shape_<nom> puis PropHunt_Disguise.
Usage : python step5_shapes.py <source> <sortie>
"""
import sys, re
from props_list import PROPS
src, dst = sys.argv[1:3]
x = open(src, encoding='utf-8').read()
def G(n): return '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3%03x' % n
assert G(1) not in x
SCHEMA = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'
GEOM = '210edc9f-c082-4094-bd27-5b09f625cb03'
GRP_SIG, GRP_SM = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e01', '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e03'
SIG_ON = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10'
ACT_SETGEOM_OLD = '0564671a-271c-45e9-9d62-01a4d6f3aacf'
ST_DISGUISED = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e31'
AIF_GR, AIF_BEGIN, AIF_SEND = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e71', '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e72', '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e73'
SM, SM_GR, SM_NB = G(1), G(2), G(3)
SIG = {s: G(0x10 + i) for i, (s, _, _) in enumerate(PROPS)}
ST = {s: G(0x30 + i) for i, (s, _, _) in enumerate(PROPS)}
NODE = {s: G(0x50 + i) for i, (s, _, _) in enumerate(PROPS)}
ACT = {s: G(0x70 + i) for i, (s, _, _) in enumerate(PROPS)}
SEND = {s: G(0x90 + i) for i, (s, _, _) in enumerate(PROPS)}
SWITCH = G(0xb0)

def ins(tag, block):
    global x
    t = '\n' + tag + '\n'
    assert x.count(t) == 1, tag
    x = x.replace(t, '\n' + block.rstrip('\n') + t)

ins(' </signals>', ''.join(f'''  <signal>
   <elementType value="Signal"/>
   <extensions />
   <guid value="{SIG[s]}"/>
   <scope_guid value="{GRP_SIG}"/>
   <context_guid value=""/>
   <name value="PropHunt_Shape_{s}"/>
   <componentAccessor value="Private"/>
   <inputs />
   <userDocumentation>
    <author value="prophunt"/>
    <description value=""/>
   </userDocumentation>
  </signal>
''' for s, _, _ in PROPS))
ins(' </state_machines>', f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{GRP_SM}"/>
   <name value="Server_PropShape"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{SM_GR}"/>
   <netType value="server"/>
   <partnerGUID value=""/>
  </state_machine>''')
ins(' </states>', ''.join(f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{ST[s]}"/>
   <scope_guid value="{SM}"/>
   <name value="Shape_{s}"/>
   <partnerGUID value=""/>
  </state>
''' for s, _, _ in PROPS))
ins(' </action_instances>', ''.join(f'''  <action_instance>
   <guid value="{ACT[s]}"/>
   <scope_guid value="{ST[s]}"/>
   <name value="PropHunt_SetGeometry_{s}"/>
   <action_guid value="3dce38e4-4a1f-4efc-b388-687a74d9830b"/>
   <component_instance_guid value="{GEOM}"/>
   <properties>
    <geometryRef>
     <enabled value="false"/>
    </geometryRef>
    <name value="prop"/>
    <modelFilename value="{m}"/>
    <materialFilename value=""/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
''' for s, _, m in PROPS))
# l'ancien SetGeometry (tonneau) de Disguised est remplace par Shape_barrel : on le supprime
k = x.index(f'<guid value="{ACT_SETGEOM_OLD}"/>')
a = x.rindex('  <action_instance>', 0, k)
b = x.index('</action_instance>', k) + len('</action_instance>\n')
assert ST_DISGUISED in x[a:b]
x = x[:a] + x[b:]

def hdr(guid, typ, ref, ctx, xpos):
    return f'''      <header>
       <guid value="{guid}"/>
       <type value="{typ}"/>
       <context_guid value="{ctx}"/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{xpos}"/>
        <Element value="0"/>
       </pos>
      </header>'''
def link(a, o, b, i):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{i}"/>
     </Element>
'''
outs = ''.join(f'''        <Element>
         <name value="PropHunt_Shape_{s}"/>
         <guid value="{SIG[s]}"/>
        </Element>
''' for s, _, _ in PROPS)
nodes = f'''     <Element>
{hdr(SM_NB, 'begin_state', '', '', 0)}
      <detail>
       <nodeName value="Server_PropShape"/>
       <debugLabel value=""/>
      </detail>
     </Element>
''' + ''.join(f'''     <Element>
{hdr(NODE[s], 'state', ST[s], '', 200 + 200 * i)}
      <detail>
       <nodeName value="Shape_{s}"/>
       <debugLabel value=""/>
       <stateOutputs>
{outs}       </stateOutputs>
      </detail>
     </Element>
''' for i, (s, _, _) in enumerate(PROPS))
links = link(SM_NB, 'Out', NODE[PROPS[0][0]], 'Select') + ''.join(
    link(NODE[a], f'PropHunt_Shape_{b}', NODE[b], 'Select') for a, _, _ in PROPS for b, _, _ in PROPS if a != b)
sm_graph = f'''  <Element>
   <header>
    <guid value="{SM_GR}"/>
    <scope_guid value="{SM}"/>
    <name value="Transitions"/>
    <type value="transition"/>
    <context_guid value=""/>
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
i = x.rindex('</Element></graphs>')
x = x[:i] + '</Element>\n' + sm_graph + '</graphs>' + x[i + len('</Element></graphs>'):]

# SetSelectedAbility : begin -> Switch(AbilityName) -> send Shape_x -> send Disguise
gi = x.index(f'<guid value="{AIF_GR}"/>')
ni = x.index('    <nodes>\n', gi) + len('    <nodes>\n')
cases = ''.join(f'''        <Element>
         <value value="{s}"/>
         <label value="{s}"/>
        </Element>
''' for s, _, _ in PROPS)
new_nodes = f'''     <Element>
{hdr(SWITCH, 'switch', '', '', 150)}
      <detail>
       <nodeName value="Switch"/>
       <debugLabel value=""/>
       <typeId>
        <domain value="env"/>
        <guid value="02b79308-c51c-4841-99ec-c887577217a7"/>
       </typeId>
       <cases>
{cases}       </cases>
      </detail>
     </Element>
''' + ''.join(f'''     <Element>
{hdr(SEND[s], 'send_signal', SIG[s], '', 350)}
      <detail>
       <nodeName value="Send Signal: PropHunt_Shape_{s}"/>
       <debugLabel value=""/>
       <target value="self"/>
      </detail>
     </Element>
''' for s, _, _ in PROPS)
x = x[:ni] + new_nodes + x[ni:]
old_link = link(AIF_BEGIN, 'Out', AIF_SEND, 'In')
assert x.count(old_link) == 1
new_links = link(AIF_BEGIN, 'Out', SWITCH, 'In') + link(AIF_BEGIN, 'AbilityName', SWITCH, 'Value') + ''.join(
    link(SWITCH, s, SEND[s], 'In') + link(SEND[s], 'Out', AIF_SEND, 'In') for s, _, _ in PROPS)
x = x.replace(old_link, new_links)
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
