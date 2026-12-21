"""step14f (sur step14e) : corps rouge vu par les autres (materiau collision_proxy_players de PropHunt_InvisibleBody).
Sur le client qui REGARDE un autre joueur deguise, on cache son personnage avec ShowGameCharacter show=false.
Local_PropView : IsLocalHunter False -> Utils::IsClient ? OthersClient (cache le corps) : Others (serveur, rien).
Pas sur le serveur ni sur le joueur lui-meme (sinon camera figee, vu le 20/12).
Usage : python step14f_hide_body_others.py <entree = step14e> <sortie>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
SM, TR, NIDLE, NOTH, C1 = G(0x3500), G(0x3501), G(0x3551), G(0x3507), G(0x3552)
OTH = G(0x3505)
OC, NOC, CI, ACT = G(0x3580), G(0x3581), G(0x3582), G(0x3583)
UND, OFF = G(0x2e11), G(0x3561)
for g in (OC, NOC, CI, ACT): assert g not in s, g
i = s.find(f'<guid value="{OTH}"/>'); k = s.find('</state>\n', i) + len('</state>\n')
s = s[:k] + f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{OC}"/>
   <scope_guid value="{SM}"/>
   <name value="OthersClient"/>
   <partnerGUID value=""/>
  </state>
''' + s[k:]
k = s.find(' </action_instances>')
s = s[:k] + f'''  <action_instance>
   <guid value="{ACT}"/>
   <scope_guid value="{OC}"/>
   <name value="PropHunt_HideOtherBody"/>
   <action_guid value="2d79e9d4-2bbc-419a-8578-6ca1b95c4ac8"/>
   <component_instance_guid value="f50125a9-be77-4b32-bced-cb8145b8091c"/>
   <properties>
    <show value="false"/>
    <showGameCharacterDelay value="Immediate"/>
    <hideGameCharacterDelay value="Immediate"/>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
''' + s[k:]
gi = s.find(f'<guid value="{TR}"/>')
old = f'''      <src_node_guid value="{C1}"/>
      <src_output_name value="False"/>
      <dst_node_guid value="{NOTH}"/>'''
j = s.find(old, gi); assert j > 0
s = s[:j] + old.replace(NOTH, CI) + s[j + len(old):]
k = s.find('    </nodes>', gi)
s = s[:k] + f'''     <Element>
      <header>
       <guid value="{CI}"/>
       <type value="call condition"/>
       <context_guid value=""/>
       <ref_guid value="8dc309c6-c8a3-4372-b3cb-be270e5af751"/>
       <pos>
        <Element value="650"/>
        <Element value="250"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Utils::IsClient"/>
       <debugLabel value=""/>
       <conditionType value="EnvGlobal"/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{NOC}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{OC}"/>
       <pos>
        <Element value="900"/>
        <Element value="250"/>
       </pos>
      </header>
      <detail>
       <nodeName value="OthersClient"/>
       <debugLabel value=""/>
       <stateOutputs>
        <Element>
         <name value="PropHunt_Undisguise"/>
         <guid value="{UND}"/>
        </Element>
        <Element>
         <name value="PropHunt_ViewOff"/>
         <guid value="{OFF}"/>
        </Element>
       </stateOutputs>
      </detail>
     </Element>
''' + s[k:]
def link(a, out, b, inp):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''
k = s.find('    </links>', gi)
s = s[:k] + link(CI, 'True', NOC, 'Select') + link(CI, 'False', NOTH, 'Select') + link(NOC, 'PropHunt_Undisguise', NIDLE, 'Select') + link(NOC, 'PropHunt_ViewOff', NIDLE, 'Select') + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok')
