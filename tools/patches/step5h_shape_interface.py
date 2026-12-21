"""Etape 5h (sur step5e) : HunterBasic inclut prophunt_interface.xml et implemente PropHuntShape.
Become_<nom> -> Send PropHunt_Disguise -> Send PropHunt_Shape_<nom>.
Usage : python step5h_shape_interface.py <source step5e> <sortie>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
src, dst = sys.argv[1:3]
x = open(src, encoding='utf-8').read()
def G(n): return '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3%03x' % n
IP = '5e1f0a22-7b3c-4d9e-8b00-00000000'
IDOC, IFACE = IP + '0001', IP + '0002'
def FUNC(i): return IP + '%04x' % (0x10 + i)
IMPL, INC = G(0x100), G(0x101)
SCHEMA = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'
DISGUISE = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e10'
SHAPE = [G(0x10 + i) for i in range(len(PROPS))]
assert IMPL not in x
def ins_before(tag, block):
    global x
    assert x.count(tag) == 1, tag
    x = x.replace(tag, block + tag)
ins_before(' </includes>', f'''  <include>
   <elementType value="Include"/>
   <extensions />
   <guid value="{INC}"/>
   <scope_guid value="c6a7f8b9-21f4-4165-b81a-09bc94e34fc2"/>
   <fileName value="libs/schematyc/docs/entities/schemas/prophunt/prophunt_interface.xml"/>
   <refGUID value="{IDOC}"/>
  </include>
''')
ins_before(' </abstract_interface_implementations>', f'''  <abstract_interface_implementation>
   <elementType value="AbstractInterfaceImplementation"/>
   <extensions />
   <guid value="{IMPL}"/>
   <scope_guid value="{SCHEMA}"/>
   <name value="PropHuntShape"/>
   <origin value="doc"/>
   <abstract_interface_guid value="{IFACE}"/>
   <netAuthority value="server"/>
  </abstract_interface_implementation>
''')
def node(g, typ, ref, name, xpos):
    return f'''     <Element>
      <header>
       <guid value="{g}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{xpos}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
{'       <target value="self"/>' + chr(10) if typ == 'send_signal' else ''}      </detail>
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
graphs = ''
for i, (s, _, _) in enumerate(PROPS):
    gr, nb, nd, ns = G(0x110 + i), G(0x120 + i), G(0x130 + i), G(0x140 + i)
    graphs += f'''
  <Element>
   <header>
    <guid value="{gr}"/>
    <scope_guid value="{IMPL}"/>
    <name value="Become_{s}"/>
    <type value="abstract_interface_function"/>
    <context_guid value="{FUNC(i)}"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{node(nb, 'begin', '', 'Become_' + s, 0)}{node(nd, 'send_signal', DISGUISE, 'Send Signal: PropHunt_Disguise', 200)}{node(ns, 'send_signal', SHAPE[i], 'Send Signal: PropHunt_Shape_' + s, 400)}    </nodes>
    <links>
{link(nb, 'Out', nd, 'In')}{link(nd, 'Out', ns, 'In')}    </links>
   </detail>
  </Element>'''
i = x.rindex('</graphs>')
x = x[:i] + graphs + x[i:]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
