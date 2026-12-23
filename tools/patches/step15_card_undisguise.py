"""step15 (sur step14g) : mecanique 1. Deguise + carte de tarot utilisee -> redevient humain.
Recepteur OnItemEvent dans l'etat serveur Server_PropHunt::Disguised -> Switch sur l'evenement -> Send PropHunt_Undisguise.
Usage : python step15_card_undisguise.py <entree> <sortie> [evenement...]"""
import sys
import xml.etree.ElementTree as ET
s = open(sys.argv[1], encoding='utf-8').read()
EV = sys.argv[3:] or ['TarotCardUsed', 'TarotCardUsedServer', 'TarotCardUsedClient']
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(n): return P + '%04x' % n
GR, BEG, SW, SEND = (G(0x3900 + i) for i in range(4))
for g in (GR, BEG, SW, SEND): assert g not in s, g
def el(g, typ, ref, x, name, extra): return f'''     <Element>
      <header>
       <guid value="{g}"/>
       <type value="{typ}"/>
       <context_guid value=""/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="0"/>
       </pos>
      </header>
      <detail>
       <nodeName value="{name}"/>
       <debugLabel value=""/>
{extra}      </detail>
     </Element>
'''
def link(a, o, b, i): return f'''     <Element>
      <src_node_guid value="{a}"/>
      <src_output_name value="{o}"/>
      <dst_node_guid value="{b}"/>
      <dst_input_name value="{i}"/>
     </Element>
'''
cases = ''.join(f'''        <Element>
         <value value="{e}"/>
         <label value="{e}"/>
        </Element>
''' for e in EV)
sw = f'''       <typeId>
        <domain value="env"/>
        <guid value="02b79308-c51c-4841-99ec-c887577217a7"/>
       </typeId>
       <cases>
{cases}       </cases>
'''
graph = f'''
  <Element>
   <header>
    <guid value="{GR}"/>
    <scope_guid value="{G(0x2e31)}"/>
    <name value="OnItemEvent"/>
    <type value="signal_receiver"/>
    <context_guid value="3f27b768-8ff9-4242-a29b-fb3d1e9ae198"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{el(BEG, 'begin_signal_receiver', '', 0, 'OnItemEvent', '')}{el(SW, 'switch', '', 170, 'Switch', sw)}{el(SEND, 'send_signal', G(0x2e11), 420, 'Send Signal: PropHunt_Undisguise', '       <target value="self"/>' + chr(10))}    </nodes>
    <links>
{link(BEG, 'Out', SW, 'In')}{link(BEG, 'Event', SW, 'Value')}{''.join(link(SW, e, SEND, 'In') for e in EV)}    </links>
   </detail>
  </Element>'''
assert s.count('</Element></graphs>') == 1
k = s.index('</graphs>'); s = s[:k] + graph + s[k:]
ET.fromstring(s.encode('utf-8'))
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('xml ok')
