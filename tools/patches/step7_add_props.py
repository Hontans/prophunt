"""step7 : ajoute a HunterBasic les objets de props_list.PROPS qui n'y sont pas encore (15 au plus).
Pour chaque nouvel objet i (copie des elements du haybox, i=6) :
 signal PropHunt_Shape_<nom> (3010+i), etat Shape_<nom> (3030+i) de Server_PropShape,
 geometrie prop_<nom> (cachee au depart), action PropHunt_Show_<nom> (31a0+i),
 fonction d'interface Become_<nom> (3110+i, noeuds 3120/3130/3140+i).
Puis le graphe de transitions de Server_PropShape est regenere en entier :
 begin -> Shape_none ; Shape_none -> chaque forme ; chaque forme -> chaque autre forme ; Undisguise -> Shape_none.
Usage : python step7_add_props.py <hunters.xml> <sortie>"""
import sys, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props_list import PROPS
assert len(PROPS) <= 15
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
REF = 6  # haybox
REFN = PROPS[REF][0]
assert REFN == 'haybox'
UNDIS = P + '2e11'
NONE_ST, NONE_NODE, BEGIN = G(0x303f), G(0x305f), G(0x3003)

def block(tag, guid):
    """L'element <tag>...</tag> qui contient <guid value=guid/> juste apres son debut."""
    m = re.search(r'  <%s>\n(?:(?!  </%s>).)*?<guid value="%s"/>.*?  </%s>\n' % (tag, tag, guid, tag), s, re.S)
    assert m, (tag, guid)
    return m.group(0)

def insert_after(anchor, text):
    global s
    k = s.find(anchor); assert k >= 0 and s.count(anchor) == 1, anchor[:80]
    k += len(anchor)
    s = s[:k] + text + s[k:]

added = []
for i, (short, cls, model) in enumerate(PROPS):
    if G(0x3010 + i) in s:
        continue
    added.append(short)
    rn, nn = REFN, short
    # A. signal
    b = block('signal', G(0x3010 + REF))
    nb = b.replace(G(0x3010 + REF), G(0x3010 + i)).replace(f'PropHunt_Shape_{rn}', f'PropHunt_Shape_{nn}')
    insert_after(block('signal', G(0x3010 + i - 1)), nb)
    # B. etat
    b = block('state', G(0x3030 + REF))
    nb = b.replace(G(0x3030 + REF), G(0x3030 + i)).replace(f'Shape_{rn}', f'Shape_{nn}')
    insert_after(block('state', G(0x3030 + i - 1)), nb)
    # C. geometrie
    m = re.search(r'(\s*<Element>\s*<name value="prop_%s"/>.*?</Element>)' % rn, s, re.S)
    el = m.group(1)
    nel = el.replace(f'prop_{rn}', f'prop_{nn}')
    nel = re.sub(r'<modelFileName value="[^"]*"/>', f'<modelFileName value="{model}"/>', nel)
    prev = re.search(r'(\s*<Element>\s*<name value="prop_%s"/>.*?</Element>)' % PROPS[i - 1][0], s, re.S).group(1)
    insert_after(prev, nel)
    # D. action ShowGeometry
    b = block('action_instance', G(0x31a0 + REF))
    nb = (b.replace(G(0x31a0 + REF), G(0x31a0 + i)).replace(G(0x3030 + REF), G(0x3030 + i))
           .replace(f'PropHunt_Show_{rn}', f'PropHunt_Show_{nn}').replace(f'prop_{rn}', f'prop_{nn}'))
    insert_after(block('action_instance', G(0x31a0 + i - 1)), nb)
    # E. Become_<nom>
    m = re.search(r'\n  <Element>\n   <header>\n    <guid value="%s"/>.*?\n  </Element>' % G(0x3110 + REF), s, re.S)
    b = m.group(0)
    nb = b
    for base in (0x3110, 0x3120, 0x3130, 0x3140, 0x3010):
        nb = nb.replace(G(base + REF), G(base + i))
    nb = (nb.replace('5e1f0a22-7b3c-4d9e-8b00-%012x' % (0x10 + REF), '5e1f0a22-7b3c-4d9e-8b00-%012x' % (0x10 + i))
            .replace(f'Become_{rn}', f'Become_{nn}').replace(f'PropHunt_Shape_{rn}', f'PropHunt_Shape_{nn}'))
    mp = re.search(r'\n  <Element>\n   <header>\n    <guid value="%s"/>.*?\n  </Element>' % G(0x3110 + i - 1), s, re.S)
    insert_after(mp.group(0), nb)

# F. graphe de transitions de Server_PropShape
m = re.search(r'(    <guid value="%s"/>\n    <scope_guid value="%s"/>\n    <name value="Transitions"/>.*?<nodes>\n)(.*?)(    </nodes>\n    <links>\n)(.*?)(    </links>)' % (G(0x3002), G(0x3001)), s, re.S)
assert m
nodes = m.group(2)
beginnode = re.search(r'     <Element>\n      <header>\n       <guid value="%s"/>.*?\n     </Element>\n' % BEGIN, nodes, re.S).group(0)
nonenode = re.search(r'     <Element>\n      <header>\n       <guid value="%s"/>.*?\n     </Element>\n' % NONE_NODE, nodes, re.S).group(0)
nonepos = re.search(r'<pos>\s*<Element value="([^"]+)"/>\s*<Element value="([^"]+)"/>', nonenode).groups()

def outputs(with_undis):
    o = ''.join(f'        <Element>\n         <name value="PropHunt_Shape_{sh}"/>\n         <guid value="{G(0x3010 + k)}"/>\n        </Element>\n'
                for k, (sh, _, _) in enumerate(PROPS))
    if with_undis:
        o += f'        <Element>\n         <name value="PropHunt_Undisguise"/>\n         <guid value="{UNDIS}"/>\n        </Element>\n'
    return o

def snode(guid, ref, name, x, y, with_undis):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="state"/>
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
       <stateOutputs>
{outputs(with_undis)}       </stateOutputs>
      </detail>
     </Element>
'''
def link(a, out, b, inp='Select'):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''
newnodes = beginnode
for k, (sh, _, _) in enumerate(PROPS):
    newnodes += snode(G(0x3050 + k), G(0x3030 + k), f'Shape_{sh}', 200 + 200 * k, 0, True)
newnodes += snode(NONE_NODE, NONE_ST, 'Shape_none', nonepos[0], nonepos[1], False)
links = link(BEGIN, 'Out', NONE_NODE)
for k, (sh, _, _) in enumerate(PROPS):
    links += link(NONE_NODE, f'PropHunt_Shape_{sh}', G(0x3050 + k))
    links += link(G(0x3050 + k), 'PropHunt_Undisguise', NONE_NODE)
for a, (sa, _, _) in enumerate(PROPS):
    for b, (sb, _, _) in enumerate(PROPS):
        if a != b:
            links += link(G(0x3050 + a), f'PropHunt_Shape_{sb}', G(0x3050 + b))
s = s[:m.start(2)] + newnodes + m.group(3) + links + s[m.end(4):]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok, added', added, 'total', len(PROPS))
