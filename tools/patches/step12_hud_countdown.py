"""step12 : compte a rebours du taunt en TEXTE dans le HUD, et retrait du compte a rebours Dark Sight (step7/7b).
A appliquer sur un hunters.xml qui contient step6 (taunt ...3200/3201), step7 (...3210-3218) et Local_PropView (...3500,
etats Mine ...3504 / Mine2 ...3508, qui alternent toutes les 0,2 s pour le hunter du joueur local seulement).
- Retire : minuteur ...3210, graphe ...3211, noeuds ...3215/3216 (+liens) du graphe du taunt, actions ...3217/3218.
- Variable PropHunt_TauntLeft (Int32, ...3220), synchronisee depuis le serveur (Sync, autorite serveur).
- Serveur, etat Disguised : constructeur -> TauntLeft = periode ; minuteur 1 s (...3221) -> TauntLeft = TauntLeft - 1 ;
  graphe du taunt -> TauntLeft = periode. Etat Human : constructeur -> TauntLeft = 0.
- Local, etats Mine et Mine2 : constructeur -> si TauntLeft > 0, Draw2dText "Taunt dans N s" pendant 0,25 s
  (redessine a chaque alternance, donc affichage continu).
Usage : python step12_hud_countdown.py <entree> <sortie> [periode=60] [nodraw]"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
period = sys.argv[3] if len(sys.argv) > 3 else '60'
no_draw = len(sys.argv) > 4 and sys.argv[4] == 'nodraw'  # step13 : pas de Draw2dText (invisible en release)
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(x): return P + x
ROOT = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'
HUMAN, DISGUISED, MINE, MINE2 = G('2e30'), G('2e31'), G('3504'), G('3508')
TAUNT_GRAPH, TAUNT_HIT = G('3201'), G('3204')
INT32, STRING = '8bd755fd-ed92-42e8-a488-79e7f1051b1a', '02b79308-c51c-4841-99ec-c887577217a7'
F_SUB, F_TOSTR, F_APPEND = 'cf5e826b-f22d-4fde-8a0c-259ceea75416', '71b9bfa9-8578-42e3-8ad3-18ff4bb74cca', 'f7984665-576c-44cb-8bbb-7401365faa7a'
F_DRAW, C_CMP = '561e8cfa-5fb4-438f-bff4-7615e903bfb7', '938d2cb0-62b3-4612-af76-915bdda8ef80'
for g in (HUMAN, DISGUISED, MINE, MINE2, TAUNT_GRAPH, TAUNT_HIT, F_SUB, F_TOSTR, F_APPEND, F_DRAW, C_CMP):
    assert g in s, g

# periode du taunt lui-meme (minuteur ...3200) = periode du compte a rebours
s, n = re.subn(r'(<guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3200"/>.*?<seconds value=")[^"]*(")', r'\g<1>' + period + r'\g<2>', s, count=1, flags=re.S)
assert n == 1

# ---------- 1) retrait de step7 ----------
def cut_block(s, guid, open_tag, close_tag):
    k = s.find(f'<guid value="{guid}"/>'); assert k > 0, guid
    a = s.rfind(open_tag, 0, k); b = s.find(close_tag, k) + len(close_tag)
    return s[:a] + s[b:]
s = cut_block(s, G('3210'), '  <timer>\n   <elementType value="Timer"/>', '\n  </timer>\n')
s = cut_block(s, G('3217'), '  <action_instance>\n', '  </action_instance>\n')
s = cut_block(s, G('3218'), '  <action_instance>\n', '  </action_instance>\n')
s = cut_block(s, G('3211'), '\n  <Element>\n   <header>', '\n  </Element>')
for n in ('3215', '3216'):
    s = cut_block(s, G(n), '     <Element>\n      <header>\n', '     </Element>\n')
s = re.sub(r'     <Element>\n      <src_node_guid value="[^"]+"/>\n      <src_output_name value="[^"]+"/>\n'
           r'      <dst_node_guid value="[^"]+"/>\n      <dst_input_name value="[^"]+"/>\n     </Element>\n',
           lambda m: '' if (G('3215') in m.group(0) or G('3216') in m.group(0)) else m.group(0), s)
for n in ('3210', '3211', '3212', '3213', '3214', '3215', '3216', '3217', '3218'):
    assert G(n) not in s, n

# ---------- 2) ajouts ----------
VAR, SEC_TIMER = G('3220'), G('3221')
new = [VAR, SEC_TIMER] + [G('32%02x' % i) for i in range(0x22, 0x50)]
for g in new: assert g not in s, g
ids = iter(G('32%02x' % i) for i in range(0x22, 0x50))

var = f'''  <variable>
   <elementType value="Variable"/>
   <extensions />
   <guid value="{VAR}"/>
   <scope_guid value="{ROOT}"/>
   <networkSyncMode value="Sync"/>
   <networkSyncPolicy value="3"/>
   <netAuthority value="server"/>
   <name value="PropHunt_TauntLeft"/>
   <typeId>
    <domain value="env"/>
    <guid value="{INT32}"/>
   </typeId>
   <value value="0"/>
  </variable>
'''
k = s.find('\n </variables>') + 1; s = s[:k] + var + s[k:]

timer = f'''  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{SEC_TIMER}"/>
   <scope_guid value="{DISGUISED}"/>
   <name value="PropHunt_SecondTimer"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="1"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="true"/>
   </flags>
  </timer>
'''
k = s.find('\n </timers>') + 1; s = s[:k] + timer + s[k:]

def hdr(guid, typ, x, y=0, ctx='', ref=''):
    return f'''     <Element>
      <header>
       <guid value="{guid}"/>
       <type value="{typ}"/>
       <context_guid value="{ctx}"/>
       <ref_guid value="{ref}"/>
       <pos>
        <Element value="{x}"/>
        <Element value="{y}"/>
       </pos>
      </header>
      <detail>
'''
END = '      </detail>\n     </Element>\n'
def begin(guid, typ, name): return hdr(guid, typ, 0) + f'       <nodeName value="{name}"/>\n       <debugLabel value=""/>\n' + END
def get(guid, x, y=150): return hdr(guid, 'get', x, y, '', VAR) + '       <nodeName value="Get PropHunt_TauntLeft"/>\n       <debugLabel value=""/>\n' + END
def set_(guid, x, const): return hdr(guid, 'set', x, 0, '', VAR) + f'       <nodeName value="Set PropHunt_TauntLeft"/>\n       <debugLabel value=""/>\n       <Value value="{const}"/>\n' + END
def fn(guid, x, ref, name, mode, body, y=0):
    return hdr(guid, 'call_function', x, y, '', ref) + f'       <nodeName value="{name}"/>\n       <debugLabel value=""/>\n       <functionType value="EnvGlobal"/>\n       <functionMode value="{mode}"/>\n' + body + END
def cmp_(guid, x):
    return hdr(guid, 'call condition', x, 0, '', C_CMP) + '       <nodeName value="Types::Int32::Compare"/>\n       <debugLabel value=""/>\n       <conditionType value="EnvGlobal"/>\n       <A value="0"/>\n       <B value="0"/>\n       <Mode value="GreaterThan"/>\n' + END
def link(a, o, b, i):
    return f'     <Element>\n      <src_node_guid value="{a}"/>\n      <src_output_name value="{o}"/>\n      <dst_node_guid value="{b}"/>\n      <dst_input_name value="{i}"/>\n     </Element>\n'
def graph(guid, scope, name, typ, ctx, nodes, links):
    return f'''
  <Element>
   <header>
    <guid value="{guid}"/>
    <scope_guid value="{scope}"/>
    <name value="{name}"/>
    <type value="{typ}"/>
    <context_guid value="{ctx}"/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{nodes}    </nodes>
    <links>
{links}    </links>
   </detail>
  </Element>'''

graphs = ''
# constructeurs Disguised (= periode) et Human (= 0)
for scope, val in ((DISGUISED, period), (HUMAN, '0')):
    g, b, st = next(ids), next(ids), next(ids)
    graphs += graph(g, scope, 'Constructor', 'constructor', '', begin(b, 'begin_constructor', 'Constructor') + set_(st, 200, val), link(b, 'Out', st, 'In'))
# minuteur 1 s : TauntLeft - 1
g, b, gt, sub, st = next(ids), next(ids), next(ids), next(ids), next(ids)
graphs += graph(g, DISGUISED, 'OnPropHunt_SecondTimer', 'signal_receiver', SEC_TIMER,
    begin(b, 'begin_signal_receiver', 'OnPropHunt_SecondTimer') + get(gt, 100) +
    fn(sub, 250, F_SUB, 'Types::Int32::Subtract', 'imperative', '       <A value="0"/>\n       <B value="1"/>\n') + set_(st, 450, '0'),
    link(b, 'Out', sub, 'In') + link(gt, 'Value', sub, 'A') + link(sub, 'Out', st, 'In') + link(sub, 'Result', st, 'Value'))
# affichage local dans Mine et Mine2
for scope in (() if no_draw else (MINE, MINE2)):
    g, b, gt, c, ts, a1, a2, dr = (next(ids) for _ in range(8))
    draw_body = '''       <ScreenUnits value="ResolutionPercentage"/>
       <Position>
        <Element value="0.5"/>
        <Element value="0.12"/>
       </Position>
       <FontSize value="2"/>
       <Text value=""/>
       <Color>
        <Element value="255"/>
        <Element value="220"/>
        <Element value="120"/>
        <Element value="255"/>
       </Color>
       <Center value="true"/>
       <Duration value="0.25"/>
'''
    graphs += graph(g, scope, 'Constructor', 'constructor', '',
        begin(b, 'begin_constructor', 'Constructor') + get(gt, 100) + cmp_(c, 250) +
        fn(ts, 400, F_TOSTR, 'Types::Int32::ToString', 'munctional', '       <Value value="0"/>\n', 150) +
        fn(a1, 550, F_APPEND, 'Types::String::Append', 'munctional', '       <A value="Taunt dans "/>\n       <B value=""/>\n', 150) +
        fn(a2, 700, F_APPEND, 'Types::String::Append', 'munctional', '       <A value=""/>\n       <B value=" s"/>\n', 150) +
        fn(dr, 850, F_DRAW, 'Utils::Draw2dText', 'imperative', draw_body),
        link(b, 'Out', c, 'In') + link(gt, 'Value', c, 'A') + link(c, 'True', dr, 'In') +
        link(gt, 'Value', ts, 'Value') + link(ts, 'String', a1, 'B') + link(a1, 'String', a2, 'A') + link(a2, 'String', dr, 'Text'))
assert s.count('</Element></graphs>') == 1
k = s.find('</graphs>'); s = s[:k] + graphs + s[k:]

# taunt : TauntLeft = periode apres les sons
st = next(ids)
g0 = s.find(f'<guid value="{TAUNT_GRAPH}"/>')
n_end = s.find('    </nodes>\n', g0); s = s[:n_end] + set_(st, 760, period) + s[n_end:]
l_end = s.find('    </links>\n', g0); s = s[:l_end] + link(TAUNT_HIT, 'Out', st, 'In') + s[l_end:]

open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok periode', period)
