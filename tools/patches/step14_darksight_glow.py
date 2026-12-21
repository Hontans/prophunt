"""step14 : en Dark Sight, les objets de prop-hunt ressortent (contour colore).
Post-traitement de prophunt_prop.xml : pour CHAQUE classe d'objet (toutes celles du document), ajoute
  - un composant DarkVisionComponent (darkVisionEnabled = true) ;
  - une machine LOCALE Local_PropGlow : Off <-> On, bascule a chaque signal DarkVisionActive
    (envoye par ce composant quand le joueur local entre / sort de Dark Sight) ;
  - dans Off, un constructeur qui appelle DarkVisionComponent::EnableSendDarkVisionSignals(true) ;
  - dans On, l'action EntitySilhouetteAction (contour de couleur sur l'objet lui-meme).
Ne touche pas hunters.xml. A relancer apres chaque regeneration de prophunt_prop.xml (make_props_doc.py).
Usage : python step14_darksight_glow.py <prophunt_prop.xml> <sortie> [r g b a] [Default|AlwaysVisible]"""
import sys
import xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
color = sys.argv[3:7] if len(sys.argv) >= 7 else ['1', '0.8', '0.15', '1']
mode = sys.argv[7] if len(sys.argv) >= 8 else 'Default'
NET = 'none'  # 'local' : la machine ne bascule pas sur un objet du serveur (teste 21/12)
DARKVIS = '9f3214e3-2e2b-4401-95d6-9910303da04a'
SIG_ACTIVE = '8c09272f-b391-4d4e-99bd-b19ff10628e9'
FN_ENABLE_SIGNALS = 'cf46904b-6b90-46d1-b43b-7def23453fb1'
SILHOUETTE = 'e050ecbb-bbda-48e6-9782-b432b894eba9'
tree = ET.parse(src)
root = tree.getroot()
txt = open(src, encoding='utf-8').read()
assert DARKVIS not in txt, 'deja applique'
sec = {c.tag: c for c in root}

def add(section, xml):
    sec[section].append(ET.fromstring(xml))

n = 0
for sch in sec['schemas']:
    cls = sch.find('guid').get('value')
    pre = cls[:-12]                      # 5e1f0a22-7b3c-4d9e-8aXX-
    def g(k): return pre + '%012x' % (0x60 + k)
    ids = [g(k) for k in range(12)]
    for i in ids:
        assert i not in txt, i
    COMP, SM, TR, OFF, ON, ACT, CTOR, CB, CF, NB, NOFF, NON = ids
    NOFF2 = pre + '%012x' % 0x6c
    assert NOFF2 not in txt
    add('component_instances', f'''<component_instance>
   <guid value="{COMP}"/>
   <scope_guid value="{cls}"/>
   <name value="DarkVisionComponent"/>
   <component_guid value="{DARKVIS}"/>
   <isDependency value="false"/>
   <isScriptComponent value="false"/>
   <properties>
    <darkVisionEnabled value="true"/>
   </properties>
   <elementType value="ComponentInstance"/>
   <extensions />
  </component_instance>''')
    add('state_machines', f'''<state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{cls}"/>
   <name value="Local_PropGlow"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{TR}"/>
   <netType value="{NET}"/>
   <partnerGUID value=""/>
  </state_machine>''')
    for gid, name in ((OFF, 'Off'), (ON, 'On')):
        add('states', f'''<state>
   <elementType value="State"/>
   <extensions />
   <guid value="{gid}"/>
   <scope_guid value="{SM}"/>
   <name value="{name}"/>
   <partnerGUID value=""/>
  </state>''')
    els = ''.join(f'<Element value="{c}"/>' for c in color)
    add('action_instances', f'''<action_instance>
   <guid value="{ACT}"/>
   <scope_guid value="{ON}"/>
   <name value="PropHunt_DarkSightGlow"/>
   <action_guid value="{SILHOUETTE}"/>
   <component_instance_guid value=""/>
   <properties>
    <silhouetteColor>{els}</silhouetteColor>
    <renderMode value="{mode}"/>
    <enabledRenderSlots />
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>''')
    # constructeur de Off : active l'envoi des signaux DarkVisionActive
    add('graphs', f'''<Element>
   <header>
    <guid value="{CTOR}"/>
    <scope_guid value="{OFF}"/>
    <name value="Constructor"/>
    <type value="constructor"/>
    <context_guid value=""/>
   </header>
   <detail>
    <pos><Element value="0"/><Element value="0"/></pos>
    <nodes>
     <Element>
      <header>
       <guid value="{CB}"/>
       <type value="begin_constructor"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos><Element value="0"/><Element value="0"/></pos>
      </header>
      <detail>
       <nodeName value="Constructor"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{CF}"/>
       <type value="call_function"/>
       <context_guid value="{COMP}"/>
       <ref_guid value="{FN_ENABLE_SIGNALS}"/>
       <pos><Element value="200"/><Element value="0"/></pos>
      </header>
      <detail>
       <nodeName value="DarkVisionComponent::EnableSendDarkVisionSignals"/>
       <debugLabel value=""/>
       <functionType value="EnvComponent"/>
       <functionMode value="imperative"/>
       <Enabled value="true"/>
      </detail>
     </Element>
    </nodes>
    <links>
     <Element>
      <src_node_guid value="{CB}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{CF}"/>
      <dst_input_name value="In"/>
     </Element>
    </links>
   </detail>
  </Element>''')
    def st(guid, ref, name, x, outs):
        o = (f'<stateOutputs><Element><name value="DarkVisionActive"/><guid value="{SIG_ACTIVE}"/></Element></stateOutputs>'
             if outs else '<stateOutputs />')
        return f'''<Element>
      <header>
       <guid value="{guid}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos><Element value="{x}"/><Element value="0"/></pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
       {o}
      </detail>
     </Element>'''
    def ln(a, o, b):
        return f'''<Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="Select"/>
     </Element>'''
    add('graphs', f'''<Element>
   <header>
    <guid value="{TR}"/>
    <scope_guid value="{SM}"/>
    <name value="Transitions"/>
    <type value="transition"/>
    <context_guid value=""/>
   </header>
   <detail>
    <pos><Element value="0"/><Element value="0"/></pos>
    <nodes>
     <Element>
      <header>
       <guid value="{NB}"/>
       <type value="begin_state"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos><Element value="0"/><Element value="0"/></pos>
      </header>
      <detail>
       <nodeName value="Local_PropGlow"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     {st(NOFF, OFF, 'Off', 200, True)}
     {st(NON, ON, 'On', 400, True)}
     {st(NOFF2, OFF, 'Off', 600, False)}
    </nodes>
    <links>
     {ln(NB, 'Out', NOFF)}
     {ln(NOFF, 'DarkVisionActive', NON)}
     {ln(NON, 'DarkVisionActive', NOFF2)}
    </links>
   </detail>
  </Element>''')
    n += 1
tree.write(out, encoding='utf-8', xml_declaration=False)
print('ok', n, 'classes', color, mode)
