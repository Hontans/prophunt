"""Etape 5g : le texte AbilityName n'arrive pas dans l'AIF SetSelectedAbility. On ajoute l'AIF
SetActiveAbility(Ability: EntityId) : l'objet y passe sa propre entite ; le chasseur lit le nom de
classe (Utils::GetEntityClassName) et le compare a chaque classe d'objet -> PropHunt_Shape_<nom>.
Usage : python step5g_active_ability.py <source step5f> <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
src, dst = sys.argv[1:3]
x = open(src, encoding='utf-8').read()
def G(n): return '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3%03x' % n
GR, NB, NN = G(0xd0), G(0xd1), G(0xd2)
CMP = [G(0xe0 + i) for i in range(len(PROPS))]
SEND = [G(0xf0 + i) for i in range(len(PROPS))]
SIG = [G(0x10 + i) for i in range(len(PROPS))]
assert GR not in x
def hdr(g, typ, ref, xpos, ypos=0):
    return f'''      <header>
       <guid value="{g}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{xpos}"/>
        <Element value="{ypos}"/>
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
nodes = f'''     <Element>
{hdr(NB, 'begin', '', 0)}
      <detail>
       <nodeName value="SetActiveAbility"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
{hdr(NN, 'call_function', 'd812968d-6f6e-4c44-9ec1-1fa876b95dae', 150)}
      <detail>
       <nodeName value="Utils::GetEntityClassName"/>
       <debugLabel value=""/>
       <functionType value="EnvGlobal"/>
       <functionMode value="imperative"/>
       <Entity value="0"/>
      </detail>
     </Element>
'''
for i, (s, cls, _) in enumerate(PROPS):
    nodes += f'''     <Element>
{hdr(CMP[i], 'call condition', 'fd768ad6-4cf0-48f3-bf77-dbbbfdb670ef', 350 + 200 * i, -100)}
      <detail>
       <nodeName value="Types::String::Compare"/>
       <debugLabel value=""/>
       <conditionType value="EnvGlobal"/>
       <A value=""/>
       <B value="{cls}"/>
       <Mode value="Equal"/>
      </detail>
     </Element>
     <Element>
{hdr(SEND[i], 'send_signal', SIG[i], 350 + 200 * i, 100)}
      <detail>
       <nodeName value="Send Signal: PropHunt_Shape_{s}"/>
       <debugLabel value=""/>
       <target value="self"/>
      </detail>
     </Element>
'''
links = link(NB, 'Out', NN, 'In') + link(NB, 'Ability', NN, 'Entity') + link(NN, 'Out', CMP[0], 'In')
for i in range(len(PROPS)):
    links += link(NN, 'Name', CMP[i], 'A') + link(CMP[i], 'True', SEND[i], 'In')
    if i + 1 < len(PROPS):
        links += link(CMP[i], 'False', CMP[i + 1], 'In')
graph = f'''  <Element>
   <header>
    <guid value="{GR}"/>
    <scope_guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e70"/>
    <name value="SetActiveAbility"/>
    <type value="abstract_interface_function"/>
    <context_guid value="04cf8872-522e-47fc-a5fb-c02beb957029"/>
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
i = x.rindex('</graphs>')
assert x[i-10:i].endswith('</Element>'), x[i-30:i]
x = x[:i] + '\n' + graph + x[i:]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
