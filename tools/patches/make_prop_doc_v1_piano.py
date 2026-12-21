"""Genere le document Schematyc de l'objet PropHunt_Prop (tonneau interactif).
Usage : python make_prop_doc.py <sortie.xml>
Quand on interagit avec lui (E), il appelle AbilityCaster::SetSelectedAbility("barrel")
sur le chasseur qui interagit ; HunterBasic y repond en passant en Disguised.
"""
import sys
P = '5e1f0a22-7b3c-4d9e-8a10-00000000'  # prefixe des guids fixes de ce document
def g(n): return P + '%04x' % n
DOC, CLASS = g(1), g(2)
C_GEOM, C_PHYS, C_INTER = g(10), g(11), g(12)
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
inter = comp(C_INTER, 'Interaction', 'e0d2ce29-4caf-4731-b2dd-5cb925b725bb', '''    <interactionPreset>
     <enabled value="true"/>
     <value>
      <nameId value="interactions/points/env_distractor.piano"/>
      <guid value="06234747-3ec7-85a3-26d4-87e065ace06e"/>
     </value>
    </interactionPreset>
    <interactionPoints />''')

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
NODES = (node(N_BEGIN, 'begin_signal_receiver', '', '', 'OnTriggerInteractionSucceeded', 0)
         + node(N_E2O, 'call_function', 'e34183b3-d834-47d2-9fe7-d5cc3be306a3', '', 'Utils::EntityToObject', 200, E2O_EXTRA)
         + node(N_CALL, 'call_abstract_interface_function', '398c1350-af81-4632-8f54-eb2eb4452bb3', '45696766-bebc-4575-874c-2015c6b66fe6', 'AbilityCaster::SetSelectedAbility', 400, CALL_EXTRA))
LINKS = (link(N_BEGIN, 'Out', N_E2O, 'In') + link(N_BEGIN, 'InteractingEntityId', N_E2O, 'Entity')
         + link(N_E2O, 'Out', N_CALL, 'In') + link(N_E2O, 'Object', N_CALL, 'Object'))
graph = f'''  <Element>
   <header>
    <guid value="{GR}"/>
    <scope_guid value="{CLASS}"/>
    <name value="OnTriggerInteractionSucceeded"/>
    <type value="signal_receiver"/>
    <context_guid value="458a1fa5-1fd4-4c28-8fe3-a0a6ec706efe"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{NODES}    </nodes>
    <links>
{LINKS}    </links>
   </detail>
  </Element>'''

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
 <state_machines />
 <states />
 <variables />
 <properties />
 <containers />
 <timers />
 <abstract_interface_implementations />
 <component_instances>
{geom}{phys}{inter} </component_instances>
 <action_instances />
 <graphs>
{graph}</graphs>
</schematyc>'''
open(sys.argv[1], 'w', encoding='utf-8', newline='').write(doc)
print('ok', sys.argv[1])
