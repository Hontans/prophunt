"""Test hitbox : ajoute une sphere de collision (additionalPrimitives) au composant Physics de HunterBasic,
et remplace la regle PropHunt_BarrelDamage : x0 sur le haut du corps humain, x100 sur tout le reste
(jambes, bassin, et la sphere si le jeu la compte comme une zone touchable).
Usage : python hitbox_primitive_test.py <source> <sortie> [rayon] [hauteur du centre]
"""
import sys, re
src, dst = sys.argv[1], sys.argv[2]
radius = sys.argv[3] if len(sys.argv) > 3 else '0.4'
z = sys.argv[4] if len(sys.argv) > 4 else '0.5'
x = open(src, encoding='utf-8').read()

# 1) sphere sur le composant Physics du chasseur (guid bff03979...)
i = x.index('<guid value="bff03979-39b3-41b7-8420-a3d517e7e838"/>')
j = x.index('<additionalPrimitives />', i)
assert j - i < 2000
prim = f'''<additionalPrimitives>
     <Element>
      <name value="prophunt_prop"/>
      <shape value="sphere"/>
      <origin>
       <Element value="0"/>
       <Element value="0"/>
       <Element value="{z}"/>
      </origin>
      <radius value="{radius}"/>
     </Element>
    </additionalPrimitives>'''
x = x[:j] + prim + x[j + len('<additionalPrimitives />'):]

# 2) nouvelle regle de degats
UPPER = [('2199', 'head'), ('2200', 'torso_upper'), ('2250', 'torso'), ('2201', 'arm_left'), ('2202', 'arm_right'),
         ('1807976697', 'hand_left'), ('1807976698', 'hand_right'), ('1807976700', 'upperarm_left'),
         ('1807976701', 'upperarm_right'), ('1807976706', 'clavicle_and_neck')]
def body(i, n):
    return f'<Element>\n<type value="BodySectionTypeCondition"/>\n<data>\n<bodySectionType>\n<id value="{i}"/>\n<cachedName value="{n}"/>\n</bodySectionType>\n</data>\n</Element>\n'
up_or = '<type value="orCondition"/>\n<data>\n<conditions>\n' + ''.join(body(i, n) for i, n in UPPER) + '</conditions>\n</data>\n'
props = f'''<properties>
    <modifierProperties>
     <Element>
      <multiplier>
       <optionalCondition>
        <enabled value="true"/>
        <value>
{up_or}        </value>
       </optionalCondition>
       <multiplier value="0"/>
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
{up_or}</condition>
</data>
        </value>
       </optionalCondition>
       <multiplier value="100"/>
      </multiplier>
     </Element>
    </modifierProperties>
   </properties>'''
k = x.index('<guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e43"/>')
a = x.index('<properties>', k); b = x.index('</properties>', a) + len('</properties>')
x = x[:a] + props + x[b:]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
