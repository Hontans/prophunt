"""step7 : compte a rebours du taunt dans les ronds du Dark Sight Boost (stat 1052, max 5).
A appliquer sur un hunters.xml qui contient deja step6 (PropHunt_TauntTimer ...3200 et son graphe ...3201).
- Etats Human et Disguised : StatModifier 'once' qui remet la stat a 0 en entrant.
- Disguised : minuteur PropHunt_CountdownTimer (periode = 60/ronds, Repeat), place AVANT le minuteur du taunt
  pour qu'au meme instant il remplisse le dernier rond avant la remise a zero.
  Graphe : GetMyEntityId -> ApplyStatModificationEntity(1052, +pas).
- Graphe du taunt : apres les sons, GetMyEntityId -> ApplyStatModificationEntity(1052, -100).
Usage : python step7_taunt_countdown.py <entree> <sortie> <pas> <periode_s>"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
step, period = sys.argv[3], sys.argv[4]
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d32'
TIMER, GRAPH, BEGIN, MYID, ADD, RMYID, RESET, AH, AD = (P + x for x in ('10', '11', '12', '13', '14', '15', '16', '17', '18'))
TAUNT_TIMER, TAUNT_GRAPH, TAUNT_HIT = P + '00', P + '01', P + '04'
HUMAN, DISGUISED = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e30', '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e31'
ENTITY_UTILS, GET_MY_ID = 'a2df336e-b356-4b19-a810-a80226c5ff6f', '0ba6ab65-7d60-4f73-a885-f23e58e9253f'
APPLY_STAT = '572f12f4-97e4-49ef-9c5d-64315feaa635'
STATS_COMP, STAT_MOD_ACTION = 'fce54c7b-4f6a-4c96-9c8b-713ee02ddcc7', '0d64e628-78c2-429e-9680-f376b201e6ab'
for g in (TIMER, GRAPH, BEGIN, MYID, ADD, RMYID, RESET, AH, AD):
    assert g not in s, g
for g in (TAUNT_TIMER, TAUNT_GRAPH, TAUNT_HIT, HUMAN, DISGUISED, ENTITY_UTILS, GET_MY_ID, APPLY_STAT, STATS_COMP, STAT_MOD_ACTION):
    assert g in s, g

def node(guid, x, body, ctx='', ref=''):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="call_function"/>
       <context_guid value="{ctx}"/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
{body}      </detail>
     </Element>
'''

def my_id(guid, x):
    return node(guid, x, '''       <nodeName value="Entity::EntityUtils::GetMyEntityId"/>
       <debugLabel value=""/>
       <functionType value="EnvComponent"/>
       <functionMode value="imperative"/>
''', ENTITY_UTILS, GET_MY_ID)

def apply_stat(guid, x, amount, label):
    return node(guid, x, f'''       <nodeName value="Utils::ApplyStatModificationEntity"/>
       <debugLabel value="{label}"/>
       <functionType value="EnvGlobal"/>
       <functionMode value="imperative"/>
       <EntityId value="0"/>
       <Stat>
        <id value="1052"/>
        <cachedName value="DarkSightBoost"/>
       </Stat>
       <Amount value="{amount}"/>
       <ModificationTarget value="current"/>
       <Validation value="always"/>
       <ModificationRange value="total"/>
''', '', APPLY_STAT)

def link(a, out, b, inp):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{out}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{inp}"/>
     </Element>
'''

def chain(idn, statn):
    return link(idn, 'Out', statn, 'In') + link(idn, 'Entity', statn, 'EntityId')

# 1) minuteur, insere juste avant celui du taunt
timer = f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{TIMER}"/>
   <scope_guid value="{DISGUISED}"/>
   <name value="PropHunt_CountdownTimer"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="{period}"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="true"/>
   </flags>
  </timer>
'''
k = s.find(f'<guid value="{TAUNT_TIMER}"/>')
k = s.rfind('  <timer>\n', 0, k)
s = s[:k] + timer + s[k:]

# 2) graphe du compte a rebours
graph = f'''
  <Element>
   <header>
    <guid value="{GRAPH}"/>
    <scope_guid value="{DISGUISED}"/>
    <name value="OnPropHunt_CountdownTimer"/>
    <type value="signal_receiver"/>
    <context_guid value="{TIMER}"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
     <Element>
      <header>
       <guid value="{BEGIN}"/>
       <type value="begin_signal_receiver"/>
       <context_guid value=""/>
       <ref_guid value=""/>
       <pos>
        <Element value="0"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="OnPropHunt_CountdownTimer"/>
       <debugLabel value=""/>
      </detail>
     </Element>
{my_id(MYID, 200)}{apply_stat(ADD, 450, step, 'PropHunt countdown +1')}    </nodes>
    <links>
{link(BEGIN, 'Out', MYID, 'In')}{chain(MYID, ADD)}    </links>
   </detail>
  </Element>'''
assert s.count('</Element></graphs>') == 1
k = s.find('</graphs>')
s = s[:k] + graph + s[k:]

# 3) remise a zero a la fin du graphe du taunt
g0 = s.find(f'<guid value="{TAUNT_GRAPH}"/>')
n_end = s.find('    </nodes>\n', g0)
s = s[:n_end] + my_id(RMYID, 760) + apply_stat(RESET, 1010, '-100', 'PropHunt countdown reset') + s[n_end:]
l_end = s.find('    </links>\n', g0)
s = s[:l_end] + link(TAUNT_HIT, 'Out', RMYID, 'In') + chain(RMYID, RESET) + s[l_end:]

# 4) remise a zero en entrant dans Human et Disguised
def reset_action(guid, scope, name):
    return f'''  <action_instance>
   <guid value="{guid}"/>
   <scope_guid value="{scope}"/>
   <name value="{name}"/>
   <action_guid value="{STAT_MOD_ACTION}"/>
   <component_instance_guid value="{STATS_COMP}"/>
   <properties>
    <modifierProperties>
     <Element>
      <modifierType value="once"/>
      <modification>
       <gameStatType>
        <id value="1052"/>
        <cachedName value="DarkSightBoost"/>
       </gameStatType>
       <amount value="100"/>
       <mode value="decrease"/>
       <target value="current"/>
       <validation value="always"/>
       <currentValueRange value="total"/>
      </modification>
      <bRevertOnStop value="false"/>
     </Element>
    </modifierProperties>
   </properties>
   <elementType value="ActionInstance"/>
   <extensions />
  </action_instance>
'''
assert s.count(' </action_instances>') == 1
k = s.find(' </action_instances>')
s = s[:k] + reset_action(AH, HUMAN, 'PropHunt_ResetCountdown_Human') + reset_action(AD, DISGUISED, 'PropHunt_ResetCountdown_Disguised') + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok pas', step, 'periode', period)
