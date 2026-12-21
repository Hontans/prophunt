"""step6 : taunt automatique des props. Dans l'etat Disguised de Server_PropHunt (...2e31), un minuteur
qui se repete (60 s par defaut, AutoStart, donc relance a chaque transformation et arrete en redevenant humain)
joue sur le joueur transforme le cri de douleur (PainHeavy, proxy voice) puis le bruit d'impact que le jeu
utilise pour les coups recus (OnPlayHitSound, proxy mfx). Audio::ExecuteTriggerReliable appele depuis une
machine serveur, comme OnPlayHitSound dans Audio_Damage_Server : entendu par tout le monde.
Usage : python step6_taunt_timer.py <hunters.xml en service> <sortie> [secondes]"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
period = sys.argv[3] if len(sys.argv) > 3 else '60'
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d32'
TIMER, GRAPH, BEGIN, SHOUT, HIT = (P + x for x in ('00', '01', '02', '03', '04'))
DISGUISED = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e31'
AUDIO_COMP = 'd514a805-c0ea-497a-a93e-78d84c576345'
EXEC_TRIGGER = 'd3eff494-3afb-41a3-b27d-c3df2394917b'
for g in (TIMER, GRAPH, BEGIN, SHOUT, HIT):
    assert g not in s, g
assert DISGUISED in s and AUDIO_COMP in s and EXEC_TRIGGER in s

timer = f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{TIMER}"/>
   <scope_guid value="{DISGUISED}"/>
   <name value="PropHunt_TauntTimer"/>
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

def call(guid, x, proxy, trigger):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="call_function"/>
       <context_guid value="{AUDIO_COMP}"/>
       <ref_guid value="{EXEC_TRIGGER}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Audio::ExecuteTriggerReliable"/>
       <debugLabel value=""/>
       <functionType value="EnvComponent"/>
       <functionMode value="imperative"/>
       <AuxProxyName value="{proxy}"/>
       <Trigger value="{trigger}"/>
       <StopTrigger value=""/>
      </detail>
     </Element>
'''

def link(a, b):
    return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="Out"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="In"/>
     </Element>
'''

graph = f'''
  <Element>
   <header>
    <guid value="{GRAPH}"/>
    <scope_guid value="{DISGUISED}"/>
    <name value="OnPropHunt_TauntTimer"/>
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
       <nodeName value="OnPropHunt_TauntTimer"/>
       <debugLabel value=""/>
      </detail>
     </Element>
{call(SHOUT, 200, 'voice', 'audio/controls/triggers/character/c_player/c_player_voc/Health Feedback/Play_c_player_voc_shout_painheavy.atrigger')}{call(HIT, 480, 'mfx', 'audio/controls/triggers/character/c_assassin/Play_c_assassin_fbk_attack_melee_hit.atrigger')}    </nodes>
    <links>
{link(BEGIN, SHOUT)}{link(SHOUT, HIT)}    </links>
   </detail>
  </Element>'''

assert s.count('\n </timers>') == 1 and s.count('</Element></graphs>') == 1
k = s.find('\n </timers>') + 1
s = s[:k] + timer + s[k:]
k = s.find('</graphs>')
s = s[:k] + graph + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok', period, 's')
