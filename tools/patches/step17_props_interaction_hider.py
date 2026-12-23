"""step17 : seuls les joueurs qui ont des Decoys (role objet) peuvent viser un objet de prop-hunt.
Pour les autres : pas de message F, pas de contour blanc du jeu en Dark Sight.
Usage : python3 step17_props_interaction_hider.py <prophunt_prop.xml> <sortie>"""
import sys
import xml.etree.ElementTree as ET
tree = ET.parse(sys.argv[1])
COND = '''<optionalCondition><enabled value="true"/><value><type value="interactionSelector"/><data>
<condition><type value="equipmentCondition"/><data><ignoreOnServer value="false"/><neededItem><className><guid value=""/><name value="2tToolDistractionWT0006Decoys"/></className></neededItem></data></condition>
<ignoreOnServer value="false"/>
<trueAction><enabled value="false"/></trueAction>
<falseAction><enabled value="true"/><value><type value="hardFailAction"/><data/></value></falseAction>
</data></value></optionalCondition>'''
n = 0
for pts in tree.getroot().iter('interactionPoints'):
    for e in pts.findall('Element'):
        old = e.find('optionalCondition')
        assert old.find('enabled').get('value') == 'false'
        i = list(e).index(old); e.remove(old); e.insert(i, ET.fromstring(COND)); n += 1
assert n == 15, n
tree.write(sys.argv[2], encoding='utf-8', xml_declaration=False)
print('points', n)
