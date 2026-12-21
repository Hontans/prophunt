"""Etape 4 : HunterBasic repond a AbilityCaster::SetSelectedAbility (appele par un PropHunt_Prop
quand on interagit avec lui) en s'envoyant PropHunt_Disguise.
A appliquer apres step3_per_player.py (+ deplacement de l'arme invisible dans Disguised).
Usage : python step4_ability_caster.py <source> <sortie>
"""
import sys
src, dst = sys.argv[1:3]
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e'
IMPL, GR, NB, NS = P + '70', P + '71', P + '72', P + '73'
SCHEMA = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'
SIG_ON = P + '10'
x = open(src, encoding='utf-8').read()
assert IMPL not in x and SIG_ON in x
t = '\n </abstract_interface_implementations>\n'
assert x.count(t) == 1
x = x.replace(t, f'''
  <abstract_interface_implementation>
   <elementType value="AbstractInterfaceImplementation"/>
   <extensions />
   <guid value="{IMPL}"/>
   <scope_guid value="{SCHEMA}"/>
   <name value="AbilityCaster"/>
   <origin value="env"/>
   <abstract_interface_guid value="45696766-bebc-4575-874c-2015c6b66fe6"/>
   <netAuthority value="server"/>
  </abstract_interface_implementation>''' + t)
graph = f'''  <Element>
   <header>
    <guid value="{GR}"/>
    <scope_guid value="{IMPL}"/>
    <name value="SetSelectedAbility"/>
    <type value="abstract_interface_function"/>
    <context_guid value="398c1350-af81-4632-8f54-eb2eb4452bb3"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
     <Element>
      <header>
       <guid value="{NB}"/>
       <type value="begin"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="SetSelectedAbility"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{NS}"/>
       <type value="send_signal"/>
       <context_guid value=""/>
       <ref_guid value="{SIG_ON}"/>
       <pos>
        <Element value="250"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Send Signal: PropHunt_Disguise"/>
       <debugLabel value=""/>
       <target value="self"/>
      </detail>
     </Element>
    </nodes>
    <links>
     <Element>
      <src_node_guid value="{NB}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{NS}"/>
      <dst_input_name value="In"/>
     </Element>
    </links>
   </detail>
  </Element>'''
i = x.rindex('</Element></graphs>')
x = x[:i] + '</Element>\n' + graph + '</graphs>' + x[i + len('</Element></graphs>'):]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
