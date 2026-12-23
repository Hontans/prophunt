"""step16 cote objets (post-traitement de prophunt_prop.xml v21) : surbrillance et transformation reservees au role « objet ».
Role reconnu a son equipement : Decoys dans le 1er emplacement d'outils (donne par loadouts.js, voir step16_roles.py).
 - condition PropHunt_LocalIsHider (joueur local) testee avant d'allumer Local_PropGlow ; sinon etat Blocked ;
 - condition sur le joueur qui interagit avant PropHuntShape::Become_*.
Usage : python step16_props_hider_only.py <entree> <sortie>"""
import sys, re
import xml.etree.ElementTree as ET
DEC = '2tToolDistractionWT0006Decoys'
CONT = '8cbc79a9-b9d4-404b-a325-fd7134ac0e2b'
LOCAL = 'a7fe334c-39db-44fb-92c6-52b2e8ce90e2'
SIG = '8c09272f-b391-4d4e-99bd-b19ff10628e9'
E2O = 'e34183b3-d834-47d2-9fe7-d5cc3be306a3'
BOOL = '03211ee1-b8d3-42a5-bfdc-296fc535fe43'
tree = ET.parse(sys.argv[1]); root = tree.getroot(); txt = open(sys.argv[1], encoding='utf-8').read()
sec = {c.tag: c for c in root}
def node(g, typ, ref, x, y, name, extra=''): return ET.fromstring(f'''<Element><header><guid value="{g}"/><type value="{typ}"/><context_guid value=""/><ref_guid value="{ref}"/><pos><Element value="{x}"/><Element value="{y}"/></pos></header><detail><nodeName value="{name}"/><debugLabel value=""/>{extra}</detail></Element>''')
def link(a, o, b, i): return ET.fromstring(f'<Element><src_node_guid value="{a}"/><src_output_name value="{o}"/><dst_node_guid value="{b}"/><dst_input_name value="{i}"/></Element>')
def v(e, p): return e.find(p).get('value')
CARGS = f'<Target value="0"/><Collection value="items"/><InventoryIndex value="0"/><Name value="{DEC}"/><AllowSkins value="true"/>'
graphs = sec['graphs']; nb = [0, 0]
for sch in sec['schemas']:
    cls = v(sch, 'guid'); pre = cls[:-12]
    new = [pre + '%012x' % (0x80 + k) for k in range(12)]
    for g in new: assert g not in txt, g
    COND, CB, CL, CC, CR, BLK, NCOND, NBLK, B1, B2 = new[:10]
    SM, TR, OFF, ON, NOFF, NON, NOFF2 = (pre + '%012x' % k for k in (0x61, 0x62, 0x63, 0x64, 0x6a, 0x6b, 0x6c))
    tr = [g for g in graphs if v(g, 'header/type') == 'transition' and v(g, 'header/scope_guid') == SM]
    assert len(tr) == 1, (cls, len(tr)); tr = tr[0]
    nodes, links = tr.find('detail/nodes'), tr.find('detail/links')
    by = {}
    for n in nodes: by.setdefault(v(n, 'detail/nodeName'), []).append(v(n, 'header/guid'))
    NOFF, NOFF2 = by['Off']; NON, = by['On']
    # condition locale
    graphs.append(ET.fromstring(f'''<Element><header><guid value="{COND}"/><scope_guid value="{cls}"/><name value="PropHunt_LocalIsHider"/><type value="condition"/><context_guid value=""/></header><detail><pos><Element value="0"/><Element value="0"/></pos><constant value="true"/><inputs/><outputs><Element><name value="Result"/><typeId><domain value="env"/><guid value="{BOOL}"/></typeId><value value="false"/></Element></outputs><nodes/><links/></detail></Element>'''))
    cn, cl = graphs[-1].find('detail/nodes'), graphs[-1].find('detail/links')
    cn.append(node(CB, 'begin', '', 0, 0, 'PropHunt_LocalIsHider'))
    cn.append(node(CL, 'call_function', LOCAL, 200, 0, 'Utils::GetSchematycLocalPlayerEntity', '<functionType value="EnvGlobal"/><functionMode value="imperative"/>'))
    cn.append(node(CC, 'call_function', CONT, 450, 0, 'Utils::InventoryContainsSpecificItem', '<functionType value="EnvGlobal"/><functionMode value="imperative"/>' + CARGS))
    cn.append(node(CR, 'return', '', 750, 0, 'Return', '<Result value="false"/>'))
    for l in ((CB, 'Out', CL, 'In'), (CL, 'Out', CC, 'In'), (CL, 'Entity', CC, 'Target'), (CC, 'Out', CR, 'In'), (CC, 'ContainsSpecificItem', CR, 'Result')): cl.append(link(*l))
    # etat Blocked : Dark Sight actif sans surbrillance
    sec['states'].append(ET.fromstring(f'<state><elementType value="State"/><extensions/><guid value="{BLK}"/><scope_guid value="{SM}"/><name value="Blocked"/><partnerGUID value=""/></state>'))
    nodes.append(node(NCOND, 'call condition', COND, 300, 0, 'PropHunt_LocalIsHider', '<conditionType value="Script"/>'))
    nodes.append(node(NBLK, 'state', BLK, 450, 150, 'Blocked', f'<stateOutputs><Element><name value="DarkVisionActive"/><guid value="{SIG}"/></Element></stateOutputs>'))
    for l in links:
        if v(l, 'dst_node_guid') == NON: l.find('dst_node_guid').set('value', NCOND); l.find('dst_input_name').set('value', 'In'); nb[0] += 1
    for l in ((NCOND, 'True', NON, 'Select'), (NCOND, 'False', NBLK, 'Select'), (NBLK, 'DarkVisionActive', NOFF2, 'Select')): links.append(link(*l))
    # transformation
    rec = [g for g in graphs if v(g, 'header/scope_guid') == cls and v(g, 'header/name') in ('OnTriggerInteractionSucceeded', 'OnHoldInteractionFinished')]
    assert len(rec) == 2
    for g, gid in zip(rec, (B1, B2)):
        n, l = g.find('detail/nodes'), g.find('detail/links')
        beg = [v(x, 'header/guid') for x in n if v(x, 'header/type') == 'begin_signal_receiver'][0]
        e2o = [v(x, 'header/guid') for x in n if v(x, 'header/ref_guid') == E2O][0]
        rel = [v(x, 'header/guid') for x in n if 'ReleaseAllInteractingEntities' in v(x, 'detail/nodeName')][0]
        n.append(node(gid, 'call condition', CONT, 100, 100, 'Utils::InventoryContainsSpecificItem', '<conditionType value="EnvGlobal"/>' + CARGS))
        for x in l:
            if v(x, 'src_node_guid') == beg and v(x, 'src_output_name') == 'Out' and v(x, 'dst_node_guid') == e2o: x.find('dst_node_guid').set('value', gid); nb[1] += 1
        for x in ((beg, 'InteractingEntityId', gid, 'Target'), (gid, 'True', e2o, 'In'), (gid, 'False', rel, 'In')): l.append(link(*x))
tree.write(sys.argv[2], encoding='utf-8', xml_declaration=False)
print('ok', len(sec['schemas']), 'classes ; surbrillance', nb[0], '; interactions', nb[1])
