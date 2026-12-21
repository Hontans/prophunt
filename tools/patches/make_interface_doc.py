"""Genere prophunt_interface.xml : interface abstraite de script PropHuntShape, une fonction
Become_<nom> sans entree par objet de props_list.PROPS. Les objets l'appellent sur le chasseur qui
interagit ; HunterBasic l'implemente (Disguise + PropHunt_Shape_<nom>).
Pourquoi : les entrees (texte, entite) des fonctions d'interface du moteur (AbilityCaster) n'arrivent
pas dans le graphe du chasseur ; un appel sans entree, lui, marche.
Usage : python make_interface_doc.py <sortie.xml>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
P = '5e1f0a22-7b3c-4d9e-8b00-00000000'
def g(n): return P + '%04x' % n
DOC, IFACE = g(1), g(2)
def FUNC(i): return g(0x10 + i)
doc = f'''<schematyc version="104" guid="{DOC}">
 <includes />
 <groups />
 <enumerations />
 <structures />
 <signals />
 <component_interfaces />
 <component_interface_implementations />
 <component_interface_dependencies />
 <function_declarations />
 <abstract_interfaces>
  <abstract_interface>
   <elementType value="AbstractInterface"/>
   <extensions />
   <guid value="{IFACE}"/>
   <scope_guid value=""/>
   <name value="PropHuntShape"/>
   <userDocumentation>
    <author value="prophunt"/>
    <description value="Prop hunt : devenir un objet"/>
   </userDocumentation>
  </abstract_interface>
 </abstract_interfaces>
 <abstract_interface_functions>
''' + ''.join(f'''  <abstract_interface_function>
   <elementType value="AbstractInterfaceFunction"/>
   <extensions />
   <guid value="{FUNC(i)}"/>
   <scope_guid value="{IFACE}"/>
   <name value="Become_{s}"/>
   <inputs />
   <outputs />
   <userDocumentation>
    <author value="prophunt"/>
    <description value=""/>
   </userDocumentation>
  </abstract_interface_function>
''' for i, (s, _, _) in enumerate(PROPS)) + ''' </abstract_interface_functions>
 <abstract_interface_tasks />
 <schemas />
 <schema_bases />
 <state_machines />
 <states />
 <variables />
 <properties />
 <containers />
 <timers />
 <abstract_interface_implementations />
 <component_instances />
 <action_instances />
 <graphs />
</schematyc>
'''
if __name__ == '__main__':
    open(sys.argv[1], 'w', encoding='utf-8', newline='').write(doc)
    print('ok', sys.argv[1])
