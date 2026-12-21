"""Degats "tonneau" : un tir dans les jambes / le bassin (zone du tonneau) tue d'un coup (x100),
un tir sur le reste du corps (au-dessus du tonneau) ne fait rien (x0).
Usage : python add_barrel_damage.py <source> <sortie> <guid de l'etat> <guid de l'action>
"""
import sys
src, dst, state, act = sys.argv[1:5]
x = open(src, encoding='utf-8').read()
assert act not in x, 'deja present'
assert f'<guid value="{state}"/>' in x, 'etat introuvable'
LOW = [('2204', 'leg_left'), ('2205', 'leg_right'), ('2260', 'legs'), ('1807976696', 'pelvis')]
def body(i, n):
    return f'''<Element>
<type value="BodySectionTypeCondition"/>
<data>
<bodySectionType>
<id value="{i}"/>
<cachedName value="{n}"/>
</bodySectionType>
</data>
</Element>
'''
low_or = '<type value="orCondition"/>\n<data>\n<conditions>\n' + ''.join(body(i, n) for i, n in LOW) + '</conditions>\n</data>\n'
block = f'''  <action_instance>
   <guid value="{act}"/>
   <scope_guid value="{state}"/>
   <name value="PropHunt_BarrelDamage"/>
   <action_guid value="328298f7-943c-43f1-bbbe-0185dd8c9007"/>
   <component_instance_guid value="10d54431-049a-41be-a886-623d2ecb305d"/>
   <properties>
    <modifierProperties>
     <Element>
      <multiplier>
       <optionalCondition>
        <enabled value="true"/>
        <value>
{low_or}        </value>
       </optionalCondition>
       <multiplier value="100"/>
      </multiplier>
     </Element>
     <Element>
      <multiplier>
       <optionalCondition>
        <enabled value="true"/>
        <value>
<type value="notCondition"/>
<data>
<condition>
{low_or}</condition>
</data>
        </value>
       </optionalCondition>
       <multiplier value="0"/>
      </multiplier>
     </Element>
    </modifierProperties>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>'''
tag = '\n </action_instances>\n'
assert x.count(tag) == 1
x = x.replace(tag, '\n' + block + tag)
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
