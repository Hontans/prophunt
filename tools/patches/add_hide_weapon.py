"""Ajoute une action SetWeaponMaterial (arme invisible, materiau collision_proxy_players)
dans un etat de HunterBasic.
Usage : python add_hide_weapon.py <source> <sortie> <guid de l'etat> <guid de l'action>
"""
import sys
src, dst, state, act = sys.argv[1:5]
x = open(src, encoding='utf-8').read()
assert act not in x, 'deja present'
assert f'<guid value="{state}"/>' in x, 'etat introuvable'
block = f'''  <action_instance>
   <guid value="{act}"/>
   <scope_guid value="{state}"/>
   <name value="PropHunt_InvisibleWeapon"/>
   <action_guid value="c17b53a5-450d-454f-b27a-bd9d5365039a"/>
   <component_instance_guid value="f2815426-d8d5-4dcc-96bd-c04f30b0d0ff"/>
   <properties>
    <material value="objects/default/collision/collision_proxy_players.mtl"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>'''
tag = '\n </action_instances>\n'
assert x.count(tag) == 1
x = x.replace(tag, '\n' + block + tag)
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
