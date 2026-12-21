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
    s = s.replace('<AbilityName value="barrel"/>', f'<AbilityName value="{short}"/>')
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
ET.ElementTree(root).write(sys.argv[1], encoding='utf-8', xml_declaration=False)
print('ok', sys.argv[1], len(PROPS), 'classes')
