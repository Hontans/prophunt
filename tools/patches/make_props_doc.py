"""Genere prophunt_prop.xml avec une classe par objet de props_list.PROPS
(chacune = copie de la classe faite par make_prop_doc.py, avec son modele et son nom court).
Usage : python make_props_doc.py <sortie.xml>
"""
import os, sys, subprocess, tempfile
import xml.etree.ElementTree as ET
from props_list import PROPS
HERE = os.path.dirname(os.path.abspath(__file__))
base_src = open(os.path.join(HERE, 'make_prop_doc.py'), encoding='utf-8').read()
OLD_MODEL = "MODEL = 'objects/props/furniture/wooden_barrel_salt_filled/wooden_barrel_salt_filled_b.cgf'"
OLD_P = "P = '5e1f0a22-7b3c-4d9e-8a10-00000000'"
assert OLD_MODEL in base_src and OLD_P in base_src
root = None
for i, (short, cls, model) in enumerate(PROPS):
    s = base_src.replace(OLD_MODEL, f"MODEL = '{model}'")
    s = s.replace(OLD_P, "P = '5e1f0a22-7b3c-4d9e-8a%02x-00000000'" % (0x10 + i))
    s = s.replace("BECOME = '5e1f0a22-7b3c-4d9e-8b00-000000000010'", "BECOME = '5e1f0a22-7b3c-4d9e-8b00-%012x'" % (0x10 + i))
    # un nom de point d'interaction different par objet (avec le meme nom partout, seul le premier objet pose repondait)
    assert s.count('<name value="PropHunt_Disguise"/>') == 1
    s = s.replace('<name value="PropHunt_Disguise"/>', f'<name value="PropHunt_{short}"/>')
    s = s.replace("BECOME_NAME = 'PropHuntShape::Become_barrel'", f"BECOME_NAME = 'PropHuntShape::Become_{short}'")
    assert s.count('<name value="PropHunt_Prop"/>') == 1
    s = s.replace('<name value="PropHunt_Prop"/>', f'<name value="{cls}"/>')
    with tempfile.TemporaryDirectory() as d:
        gen, out = os.path.join(d, 'gen.py'), os.path.join(d, 'out.xml')
        open(gen, 'w', encoding='utf-8').write(s)
        subprocess.run([sys.executable, gen, out], check=True, capture_output=True)
        r = ET.parse(out).getroot()
    if root is None:
        root = r
        continue
    for sec in r:
        tgt = root.find(sec.tag)
        for ch in list(sec):
            tgt.append(ch)
# Les objets appellent PropHuntShape (prophunt_interface.xml) : on inclut ce document.
inc = root.find('includes')
e = ET.SubElement(inc, 'include')
for tag, val in (('elementType', 'Include'), ('extensions', None), ('guid', '5e1f0a22-7b3c-4d9e-8aff-000000000002'),
                 ('scope_guid', ''), ('fileName', 'libs/schematyc/docs/entities/schemas/prophunt/prophunt_interface.xml'),
                 ('refGUID', '5e1f0a22-7b3c-4d9e-8b00-000000000001')):
    c = ET.SubElement(e, tag)
    if val is not None:
        c.set('value', val)
ET.ElementTree(root).write(sys.argv[1], encoding='utf-8', xml_declaration=False)
print('ok', sys.argv[1], len(PROPS), 'classes')
