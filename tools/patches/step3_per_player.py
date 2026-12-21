"""Etape 3 : transformation par joueur.
Ajoute a HunterBasic une machine d'etats serveur Server_PropHunt (Human / Disguised)
pilotee par deux signaux, et y deplace le tonneau et le corps invisible.
Usage : python step3_per_player.py <hunters.xml source> <hunters.xml sortie>
"""
import sys

SRC, DST = sys.argv[1], sys.argv[2]
G = {  # identifiants fixes, pour pouvoir envoyer les signaux par leur guid
    'grp_sig':   '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e01',
    'grp_sys':   '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e02',
    'grp_sm':    '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e03',
    'sig_on':    '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10',  # PropHunt_Disguise
    'sig_off':   '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e11',  # PropHunt_Undisguise
    'sm':        '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e20',
    'graph':     '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e21',
    'st_human':  '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e30',
    'st_prop':   '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e31',
    'act_hide':  '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e40',
    'act_show':  '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e41',
    'n_begin':   '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e50',
    'n_human1':  '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e51',
    'n_prop':    '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e52',
    'n_human2':  '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e53',
}
SCHEMA = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'   # HunterBasic
SIGNALS = 'bb9d8b06-3c3b-4069-b154-7f1ae8bcd86e'  # HunterBasic/Signals
SYSTEMS = '23492989-30c3-4da8-900a-ec5776a5f7ee'  # HunterBasic/Systems
GEOM = '210edc9f-c082-4094-bd27-5b09f625cb03'     # composant Geometry (tonneau "prop")
ACT_SETGEOM = '0564671a-271c-45e9-9d62-01a4d6f3aacf'  # PropHunt_SetGeometry (racine)
ACT_INVIS = '886759da-b48b-4b28-8854-1e0e30bad771'    # PropHunt_InvisibleBody (Server_Health/Life)

x = open(SRC, encoding='utf-8').read()
assert G['sm'] not in x, 'deja applique'

def group(g, scope, name):
    return f'''  <group>
   <elementType value="Group"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{scope}"/>
   <name value="{name}"/>
  </group>
'''

def signal(g, name):
    return f'''  <signal>
   <elementType value="Signal"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{G['grp_sig']}"/>
   <context_guid value=""/>
   <name value="{name}"/>
   <componentAccessor value="Private"/>
   <inputs />
   <userDocumentation>
    <author value="prophunt"/>
    <description value=""/>
   </userDocumentation>
  </signal>
'''

def state(g, name):
    return f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{g}"/>
   <scope_guid value="{G['sm']}"/>
   <name value="{name}"/>
   <partnerGUID value=""/>
  </state>
'''

def show_geom(g, scope, name, show):
    return f'''  <action_instance>
   <guid value="{g}"/>
   <scope_guid value="{scope}"/>
   <name value="{name}"/>
   <action_guid value="9ec54ae4-c093-424c-9962-6bc542fe2170"/>
   <component_instance_guid value="{GEOM}"/>
   <properties>
    <geometryRef>
     <enabled value="false"/>
    </geometryRef>
    <name value="prop"/>
    <show value="{show}"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''

def node(g, ref, name, x_, outputs):
    outs = ''.join(f'''        <Element>
         <name value="{n}"/>
         <guid value="{s}"/>
        </Element>
''' for n, s in outputs)
    outs = f'''       <stateOutputs>
{outs}       </stateOutputs>
''' if outputs else '       <stateOutputs />\n'
    return f'''     <Element>
      <header>
       <guid value="{g}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x_}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
{outs}      </detail>
     </Element>
'''

def link(a, out, b):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="Select"/>
     </Element>
'''

graph = f'''  <Element>
   <header>
    <guid value="{G['graph']}"/>
    <scope_guid value="{G['sm']}"/>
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
     <Element>
      <header>
       <guid value="{G['n_begin']}"/>
       <type value="begin_state"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Server_PropHunt"/>
       <debugLabel value=""/>
      </detail>
     </Element>
{node(G['n_human1'], G['st_human'], 'Human', 150, [('PropHunt_Disguise', G['sig_on'])])}{node(G['n_prop'], G['st_prop'], 'Disguised', 450, [('PropHunt_Undisguise', G['sig_off'])])}{node(G['n_human2'], G['st_human'], 'Human', 750, [])}    </nodes>
    <links>
{link(G['n_begin'], 'Out', G['n_human1'])}{link(G['n_human1'], 'PropHunt_Disguise', G['n_prop'])}{link(G['n_prop'], 'PropHunt_Undisguise', G['n_human2'])}    </links>
   </detail>
  </Element>
'''

sm = f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{G['sm']}"/>
   <scope_guid value="{G['grp_sm']}"/>
   <name value="Server_PropHunt"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{G['graph']}"/>
   <netType value="server"/>
   <partnerGUID value=""/>
  </state_machine>
'''

def insert_before(text, tag, block):
    tag = '\n' + tag + '\n'  # balise fermante de section, en debut de ligne
    assert text.count(tag) == 1, tag
    return text.replace(tag, '\n' + block.rstrip('\n') + tag)

x = insert_before(x, ' </groups>', group(G['grp_sig'], SIGNALS, 'PropHunt') + group(G['grp_sys'], SYSTEMS, 'PropHunt') + group(G['grp_sm'], G['grp_sys'], 'StateMachines'))
x = insert_before(x, ' </signals>', signal(G['sig_on'], 'PropHunt_Disguise') + signal(G['sig_off'], 'PropHunt_Undisguise'))
x = insert_before(x, ' </state_machines>', sm)
x = insert_before(x, ' </states>', state(G['st_human'], 'Human') + state(G['st_prop'], 'Disguised'))
x = insert_before(x, ' </action_instances>', show_geom(G['act_hide'], G['st_human'], 'PropHunt_HideProp', 'false') + show_geom(G['act_show'], G['st_prop'], 'PropHunt_ShowProp', 'true'))
tail = '</Element></graphs>\n</schematyc>'  # le fichier finit ainsi
assert x.rstrip().endswith(tail.rstrip())
i = x.rindex('</Element></graphs>')
x = x[:i] + '</Element>\n' + graph.rstrip('\n') + '</graphs>' + x[i + len('</Element></graphs>'):]

# deplacer les deux actions existantes dans l'etat Disguised
for act, old_scope in ((ACT_SETGEOM, SCHEMA), (ACT_INVIS, 'fa2300bc-8635-4162-a66d-db22ed2d112f')):
    old = f'<guid value="{act}"/>\n   <scope_guid value="{old_scope}"/>'
    assert x.count(old) == 1, act
    x = x.replace(old, f'<guid value="{act}"/>\n   <scope_guid value="{G["st_prop"]}"/>')

open(DST, 'w', encoding='utf-8', newline='').write(x)
print('ok', DST)
