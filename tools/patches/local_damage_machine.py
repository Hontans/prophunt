"""Les regles de degats doivent tourner sur TOUTES les machines (le tireur calcule le coup chez lui).
Cree une machine d'etats locale Local_PropHunt (un seul etat Active, toujours actif)
et y deplace les actions donnees (par guid).
Usage : python local_damage_machine.py <source> <sortie> <groupe parent> <guid action>...
"""
import sys
src, dst, group = sys.argv[1:4]
acts = sys.argv[4:]
SM, GR, ST, NB, NA = ('7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e6' + c for c in '01234')
x = open(src, encoding='utf-8').read()
assert SM not in x, 'deja applique'
def ins(tag, block):
    global x
    t = '\n' + tag + '\n'
    assert x.count(t) == 1, tag
    x = x.replace(t, '\n' + block.rstrip('\n') + t)
ins(' </state_machines>', f'''  <state_machine>
   <elementType value="StateMachine"/>
   <extensions />
   <guid value="{SM}"/>
   <scope_guid value="{group}"/>
   <name value="Local_PropHunt"/>
   <lifetime value="persistent"/>
   <contextGUID value=""/>
   <transition_graph_guid value="{GR}"/>
   <netType value="local"/>
   <partnerGUID value=""/>
  </state_machine>''')
ins(' </states>', f'''  <state>
   <elementType value="State"/>
   <extensions />
   <guid value="{ST}"/>
   <scope_guid value="{SM}"/>
   <name value="Active"/>
   <partnerGUID value=""/>
  </state>''')
graph = f'''  <Element>
   <header>
    <guid value="{GR}"/>
    <scope_guid value="{SM}"/>
    <name value="Transitions"/>
    <type value="transition"/>
    <context_guid value=""/>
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
       <type value="begin_state"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Local_PropHunt"/>
       <debugLabel value=""/>
      </detail>
     </Element>
     <Element>
      <header>
       <guid value="{NA}"/>
       <type value="state"/>
       <context_guid value=""/>
       <ref_guid value="{ST}"/>
       <pos>
        <Element value="200"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Active"/>
       <debugLabel value=""/>
       <stateOutputs />
      </detail>
     </Element>
    </nodes>
    <links>
     <Element>
      <src_node_guid value="{NB}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{NA}"/>
      <dst_input_name value="Select"/>
     </Element>
    </links>
   </detail>
  </Element>'''
i = x.rindex('</Element></graphs>')
x = x[:i] + '</Element>\n' + graph + '</graphs>' + x[i + len('</Element></graphs>'):]
for a in acts:
    k = x.index(f'<guid value="{a}"/>\n   <scope_guid value="')
    s = k + len(f'<guid value="{a}"/>\n   <scope_guid value="')
    x = x[:s] + ST + x[s + 36:]
open(dst, 'w', encoding='utf-8', newline='').write(x)
print('ok', dst)
