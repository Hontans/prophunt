"""Genere le document Schematyc de l'objet PropHunt_Prop (tonneau interactif).
Usage : python make_prop_doc.py <sortie.xml>
Quand on interagit avec lui (E), il appelle AbilityCaster::SetSelectedAbility("barrel")
sur le chasseur qui interagit ; HunterBasic y repond en passant en Disguised.
"""
import sys
P = '5e1f0a22-7b3c-4d9e-8a10-00000000'  # prefixe des guids fixes de ce document
def g(n): return P + '%04x' % n
DOC, CLASS = g(1), g(2)
C_GEOM, C_PHYS, C_INTER, C_UTILS = g(10), g(11), g(12), g(13)
GR, N_BEGIN, N_E2O, N_CALL = g(20), g(21), g(22), g(23)
MODEL = 'objects/props/furniture/wooden_barrel_salt_filled/wooden_barrel_salt_filled_b.cgf'

def comp(guid, name, cguid, props):
    return f'''  <component_instance>
   <guid value="{guid}"/>
   <scope_guid value="{CLASS}"/>
   <name value="{name}"/>
   <component_guid value="{cguid}"/>
   <isDependency value="false"/>
   <isScriptComponent value="false"/>
   <properties>
{props}
   </properties>
   <elementType value="ComponentInstance"/>
   <extensions />
  </component_instance>
'''

geom = comp(C_GEOM, 'Geometry', '2803d9b4-691b-45e6-b8d3-7e205e4ad424', f'''    <geometries>
     <Element>
      <name value="prop"/>
      <modelFileName value="{MODEL}"/>
      <materialFileName value=""/>
      <boneName value=""/>
      <pos>
       <Element value="0"/>
       <Element value="0"/>
       <Element value="0"/>
      </pos>
      <rot>
       <Element value="0"/>
       <Element value="0"/>
       <Element value="0"/>
      </rot>
      <hide value="false"/>
      <streamWhileHidden value="false"/>
     </Element>
    </geometries>''')
phys = comp(C_PHYS, 'Physics', '190120af-defc-4945-901d-0448ead0eee1', '''    <usePreset value="false"/>
    <mode value="static_geometry"/>
    <additionalPrimitives />
    <optionalScale value="-1"/>''')
POINT = '''     <Element>
      <name value="PropHunt_Disguise"/>
      <description value=""/>
      <interactionTypeEnabled value="true"/>
      <typeCategory>
       <nameId value="interactions/hunter.hold"/>
       <guid value="d8743db3-6959-e441-6673-9e7581d4feaf"/>
      </typeCategory>
      <interactionTypeName value="use"/>
      <InteractionPrompt>
       <id value="0"/>
       <cachedName value="Unknown"/>
      </InteractionPrompt>
      <additionalPromptTypeIdOne>
       <id value="0"/>
       <cachedName value="Unknown"/>
      </additionalPromptTypeIdOne>
      <additionalPromptTypeIdTwo>
       <id value="0"/>
       <cachedName value="Unknown"/>
      </additionalPromptTypeIdTwo>
      <interactionHintPreset>
       <enabled value="false"/>
      </interactionHintPreset>
      <hintPreset>
       <enabled value="false"/>
      </hintPreset>
      <behavior value="hold"/>
      <maxHoldTime value="1"/>
      <shouldAddPingToHoldTime value="true"/>
      <maxDistanceWhileHold value="0.5"/>
      <offset>
       <Element value="0"/>
       <Element value="0"/>
       <Element value="0.5"/>
      </offset>
      <worldOffset>
       <Element value="0"/>
       <Element value="0"/>
       <Element value="0"/>
      </worldOffset>
      <queryDirectionOffset value="0"/>
      <movable value="false"/>
      <isAutoInteraction value="false"/>
      <recordsInteractionInHistory value="false"/>
      <releaseAllOfSameType value="true"/>
      <versionDirection value="1"/>
      <type value="none"/>
      <distance value="2"/>
      <interactionDistanceToleranceOverride>
       <enabled value="false"/>
      </interactionDistanceToleranceOverride>
      <overrideErrorTolerance>
       <enabled value="true"/>
       <value value="1.75"/>
      </overrideErrorTolerance>
      <debugText value=""/>
      <debugTextColor>
       <Element value="0.5"/>
       <Element value="0.5"/>
       <Element value="0.5"/>
       <Element value="1"/>
      </debugTextColor>
      <optionalCondition>
       <enabled value="false"/>
      </optionalCondition>
     </Element>'''
utils = comp(C_UTILS, 'Utils', '186c1156-fc9a-4c03-a9c8-73ce08715203', '')
# Preset d'interaction d'un objet joueur existant (projecteur : touche F), lu sur Generator_SpotLight.
PRESET = None  # ('interactions/points/world.spotlight', 'af357507-7bd4-9fc5-2a59-319a59bfd471')
if PRESET:
    inter = comp(C_INTER, 'Interaction', 'e0d2ce29-4caf-4731-b2dd-5cb925b725bb', f'''    <interactionPreset>
     <enabled value="true"/>
     <value>
      <nameId value="{PRESET[0]}"/>
      <guid value="{PRESET[1]}"/>
     </value>
    </interactionPreset>
    <interactionPoints />''')
else:
    inter = comp(C_INTER, 'Interaction', 'e0d2ce29-4caf-4731-b2dd-5cb925b725bb', '''    <interactionPreset>
         <enabled value="false"/>
        </interactionPreset>
        <interactionPoints>
    ''' + POINT + '''
        </interactionPoints>''')


def node(guid, typ, ref, ctx, name, x, extra=''):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="{typ}"/>
       <context_guid value="{ctx}"/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
{extra}      </detail>
     </Element>
'''
def link(a, o, b, i):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{i}"/>
     </Element>
'''
E2O_EXTRA = '       <functionType value="EnvGlobal"/>\n       <functionMode value="imperative"/>\n       <Entity value="0"/>\n'
CALL_EXTRA = '       <AbilityName value="barrel"/>\n'
# Le texte AbilityName n'arrive pas dans l'AIF du chasseur : apres SetSelectedAbility (-> Disguised),
# l'objet appelle AbilityCaster::SetActiveAbility avec sa propre entite ; le chasseur lit sa classe
# (Utils::GetEntityClassName) pour choisir la forme.
MYID_EXTRA = '       <functionType value="EnvComponent"/>\n       <functionMode value="imperative"/>\n'
ACTIVE_EXTRA = '       <Ability value="0"/>\n'
def make_graph(gr, nb, ne, nc, sig, name, nm, na):
    nodes = (node(nb, 'begin_signal_receiver', '', '', name, 0)
             + node(ne, 'call_function', 'e34183b3-d834-47d2-9fe7-d5cc3be306a3', '', 'Utils::EntityToObject', 200, E2O_EXTRA)
             + node(nc, 'call_abstract_interface_function', '398c1350-af81-4632-8f54-eb2eb4452bb3', '45696766-bebc-4575-874c-2015c6b66fe6', 'AbilityCaster::SetSelectedAbility', 400, CALL_EXTRA)
             + node(nm, 'call_function', '0ba6ab65-7d60-4f73-a885-f23e58e9253f', C_UTILS, 'Entity::EntityUtils::GetMyEntityId', 600, MYID_EXTRA)
             + node(na, 'call_abstract_interface_function', '04cf8872-522e-47fc-a5fb-c02beb957029', '45696766-bebc-4575-874c-2015c6b66fe6', 'AbilityCaster::SetActiveAbility', 800, ACTIVE_EXTRA))
    links = (link(nb, 'Out', ne, 'In') + link(nb, 'InteractingEntityId', ne, 'Entity')
             + link(ne, 'Out', nc, 'In') + link(ne, 'Object', nc, 'Object')
             + link(nc, 'Out', nm, 'In') + link(nm, 'Out', na, 'In')
             + link(ne, 'Object', na, 'Object') + link(nm, 'Entity', na, 'Ability'))
    return f'''  <Element>
   <header>
    <guid value="{gr}"/>
    <scope_guid value="{CLASS}"/>
    <name value="{name}"/>
    <type value="signal_receiver"/>
    <context_guid value="{sig}"/>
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
graph = (make_graph(GR, N_BEGIN, N_E2O, N_CALL, '458a1fa5-1fd4-4c28-8fe3-a0a6ec706efe', 'OnTriggerInteractionSucceeded', g(36), g(38)) + '\n'
         + make_graph(g(24), g(25), g(26), g(27), 'b72329d7-381e-4566-8149-16642312349d', 'OnHoldInteractionFinished', g(37), g(39)))


# Machine serveur : un seul etat Active, qui active les points d'interaction (PassiveInteraction),
# comme Server_Interaction_Points du chasseur pour la reanimation.
SM, SM_GR, ST, SM_NB, SM_NA, ACT = g(30), g(31), g(32), g(33), g(34), g(35)
STATE_MACHINES = f''' <state_machines>
  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{CLASS}"/>
   <name value="Server_PropInteraction"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{SM_GR}"/>
   <netType value="server"/>
   <partnerGUID value=""/>
  </state_machine>
 </state_machines>
 <states>
  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{ST}"/>
   <scope_guid value="{SM}"/>
   <name value="Active"/>
   <partnerGUID value=""/>
  </state>
 </states>
'''
ACTIONS = f''' <action_instances>
  <action_instance>
   <guid value="{ACT}"/>
   <scope_guid value="{ST}"/>
   <name value="PassiveInteraction"/>
   <action_guid value="8e85425d-97c2-4936-8777-0b569667d262"/>
   <component_instance_guid value="{C_INTER}"/>
   <properties>
    <enableAllInteractionPoints value="true"/>
    <interactionPointsSelector>
     <isSetBySelector value="false"/>
    </interactionPointsSelector>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
 </action_instances>
'''
SM_GRAPH = f'''  <Element>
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
     <Element>
      <header>
       <guid value="{SM_NB}"/>
       <type value="begin_state"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Server_PropInteraction"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{SM_NA}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ST}"/>
       <pos>
        <Element value="200"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Active"/>
       <debugLabel value=""/>
       <stateOutputs />
      </detail>
     </Element>
    </nodes>
    <links>
     <Element>
      <src_node_guid value="{SM_NB}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{SM_NA}"/>
      <dst_input_name value="Select"/>
     </Element>
    </links>
   </detail>
  </Element>'''
graph = graph + '\n' + SM_GRAPH

empty = ['enumerations', 'structures', 'signals', 'component_interfaces', 'component_interface_implementations',
         'component_interface_dependencies', 'function_declarations', 'abstract_interfaces', 'abstract_interface_functions',
         'abstract_interface_tasks']
doc = f'''<schematyc version="104" guid="{DOC}">
 <includes />
 <groups />
''' + ''.join(f' <{s} />\n' for s in empty) + f''' <schemas>
  <schema>
   <elementType value="Class"/>
   <extensions />
   <guid value="{CLASS}"/>
   <scope_guid value=""/>
   <name value="PropHunt_Prop"/>
   <foundation_guid value="4aa49667-b5e0-43e2-a64e-3c20a6a033ad"/>
   <foundation_properties>
    <category value="PropHunt"/>
    <networkBindingType value="Bound"/>
    <SchedulingProfile value="none"/>
    <icon value="editor/objecticons/item.bmp"/>
    <helper value=""/>
    <hideInEditor value="false"/>
    <triggerAreas value="false"/>
    <noStaticDecals value="false"/>
    <updateStatesInEditor value="false"/>
    <createScriptTable value="true"/>
    <isPlayerEntity value="false"/>
    <flowgraphInputEvents />
    <flowgraphOutputEvents />
   </foundation_properties>
   <userDocumentation>
    <author value="prophunt"/>
    <description value="Objet de prop-hunt : E transforme le joueur"/>
   </userDocumentation>
   <isComponent value="false"/>
   <scriptComponentInterfaceLinks>
    <links />
   </scriptComponentInterfaceLinks>
  </schema>
 </schemas>
 <schema_bases />
''' + STATE_MACHINES + f''' <variables />
 <properties />
 <containers />
 <timers />
 <abstract_interface_implementations />
 <component_instances>
{geom}{phys}{inter}{utils} </component_instances>
''' + ACTIONS + f''' <graphs>
{graph}</graphs>
</schematyc>'''
open(sys.argv[1], 'w', encoding='utf-8', newline='').write(doc)
print('ok', sys.argv[1])
