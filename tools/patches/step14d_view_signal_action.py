"""step14d (sur step14c) : les constructeurs d'etat ne tournent pas sur les clients. On ajoute dans l'etat
Server_PropHunt::Disguised l'action du jeu Entity::SendSignalAction (repliquee vers les clients, sendLocallyToo) :
  au debut -> PropHunt_ViewOn, a la fin -> PropHunt_ViewOff. Local_PropView (netType none) les recoit sur chaque client.
Usage : python step14d_view_signal_action.py <entree = step14c> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
DISGUISED, ON, OFF, ACT = G(0x2e31), G(0x3560), G(0x3561), G(0x3564)
assert ACT not in s and ON in s and OFF in s
a = f'''  <action_instance>
   <guid value="{ACT}"/>
   <scope_guid value="{DISGUISED}"/>
   <name value="PropHunt_SendViewSignals"/>
   <action_guid value="f5f319ea-7c93-420e-8231-934067ee3201"/>
   <component_instance_guid value=""/>
   <properties>
    <onStartSignal>
     <enabled value="true"/>
     <value>
      <name value="PropHunt_ViewOn"/>
      <guid value="{ON}"/>
     </value>
    </onStartSignal>
    <onStopSignal>
     <enabled value="true"/>
     <value>
      <name value="PropHunt_ViewOff"/>
      <guid value="{OFF}"/>
     </value>
    </onStopSignal>
    <sendLocallyToo value="true"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
k = s.find(' </action_instances>'); assert k > 0 and s.count(' </action_instances>') == 1
s = s[:k] + a + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
