"""step13 : le texte du compte a rebours passe par le vrai HUD du jeu (Utils::DisplayServerMessage, envoye par le
serveur au joueur lui-meme), car Utils::Draw2dText s'execute mais ne s'affiche pas en release.
A appliquer sur la sortie de 'step12_hud_countdown.py <entree> <sortie> <periode> nodraw'.
- Variable serveur PropHunt_ShapeName (String, ...3260) ; chaque etat Shape_<nom> de Server_PropShape la remplit
  (constructeur) avec le nom francais de l'objet.
- Minuteur PropHunt_MessageTimer (...32f0, 10 s par defaut) dans Disguised : DisplayServerMessage(type,
  "Taunt dans N s - Objet : <nom>", TargetPlayer = soi), N = TauntLeft arrondi a la dizaine.
Usage : python step13_server_message.py <entree> <sortie> [type=ticker] [periode_message=10]  (ticker, smallBanner, bigBanner, chat, systemMessage)"""
import re, sys
s = open(sys.argv[1], encoding='utf-8').read()
mtype = sys.argv[3] if len(sys.argv) > 3 else 'ticker'
msg_period = sys.argv[4] if len(sys.argv) > 4 else '10'
P = '7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
def G(x): return P + x
ROOT = '53b6db2c-2726-4dec-b5dd-960885e4c2bc'
VAR_LEFT, VAR_NAME = G('3220'), G('3260')
STRING = '02b79308-c51c-4841-99ec-c887577217a7'
F_TOSTR, F_APPEND = '71b9bfa9-8578-42e3-8ad3-18ff4bb74cca', 'f7984665-576c-44cb-8bbb-7401365faa7a'
F_MSG = 'a7f3182c-34f1-4a42-a960-9f1019d27da7'
ENTITY_UTILS, GET_MY_ID = 'a2df336e-b356-4b19-a810-a80226c5ff6f', '0ba6ab65-7d60-4f73-a885-f23e58e9253f'
NAMES = {'barrel': 'Tonneau', 'crate_a': 'Caisse', 'crate_e': 'Grande caisse', 'chair': 'Chaise', 'bucket': 'Seau',
         'workbench': 'Etabli', 'haybox': 'Caisse de foin', 'tree': 'Sapin', 'sack': 'Sacs de grain', 'sacks': 'Pile de sacs',
         'gabion': 'Gabion', 'cannon': 'Canon', 'cannonballs': 'Boulets', 'bush': 'Buisson', 'fence': 'Palissade', 'none': 'aucun'}
assert VAR_LEFT in s and VAR_NAME not in s
ids = iter(G('32%02x' % i) for i in range(0x61, 0xf0))

var = f'''  <variable>
   <elementType value="Variable"/>
   <extensions />
   <guid value="{VAR_NAME}"/>
   <scope_guid value="{ROOT}"/>
   <networkSyncMode value="None"/>
   <name value="PropHunt_ShapeName"/>
   <typeId>
    <domain value="env"/>
    <guid value="{STRING}"/>
   </typeId>
   <value value=""/>
  </variable>
'''
k = s.find('\n </variables>') + 1; s = s[:k] + var + s[k:]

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
def link(a, o, b, i):
    return f'     <Element>\n      <src_node_guid value="{a}"/>\n      <src_output_name value="{o}"/>\n      <dst_node_guid value="{b}"/>\n      <dst_input_name value="{i}"/>\n     </Element>\n'
def fn(guid, x, ref, name, mode, body, y=0, ctx='', ftype='EnvGlobal'):
    return hdr(guid, 'call_function', x, y, ctx, ref) + f'       <nodeName value="{name}"/>\n       <debugLabel value=""/>\n       <functionType value="{ftype}"/>\n       <functionMode value="{mode}"/>\n' + body + END

# 1) nom de l'objet dans chaque etat Shape_<nom>
graphs = ''
for guid, name in re.findall(r'<elementType value="State"/>\s*<extensions />\s*<guid value="(7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d30[0-9a-f]{2})"/>\s*<scope_guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d3001"/>\s*<name value="Shape_([^"]+)"', s):
    g, b, st = next(ids), next(ids), next(ids)
    label = NAMES.get(name, name)
    graphs += f'''
  <Element>
   <header>
    <guid value="{g}"/>
    <scope_guid value="{guid}"/>
    <name value="Constructor"/>
    <type value="constructor"/>
    <context_guid value=""/>
   </header>
   <detail>
    <pos>
     <Element value="0"/>
     <Element value="0"/>
    </pos>
    <nodes>
{hdr(b, 'begin_constructor', 0)}       <nodeName value="Constructor"/>
       <debugLabel value=""/>
{END}{hdr(st, 'set', 200, 0, '', VAR_NAME)}       <nodeName value="Set PropHunt_ShapeName"/>
       <debugLabel value=""/>
       <Value value="{label}"/>
{END}    </nodes>
    <links>
{link(b, 'Out', st, 'In')}    </links>
   </detail>
  </Element>'''
assert graphs.count('Set PropHunt_ShapeName') >= 15, graphs.count('Set PropHunt_ShapeName')
k = s.find('</graphs>'); s = s[:k] + graphs + s[k:]

# 2) message toutes les <msg_period> s : minuteur PropHunt_MessageTimer (...32f0) dans Disguised.
#    Valeur affichee = TauntLeft arrondi a la dizaine (insensible a l'ordre des minuteurs qui tombent ensemble).
F_TOF, F_DIV, F_RND, F_MUL = 'dc514c68-89ea-4c14-8ce3-9b45f950409a', 'fd26901b-dbbe-4f4d-b8c1-6547f55339ae', '756b8571-e168-48da-85d1-55f329ae9d12', 'b04f428a-4408-4c3d-b73b-173a9738c857'
DISGUISED, MSG_TIMER = G('2e31'), G('32f0')
assert MSG_TIMER not in s
timer = f"""  <timer>
   <elementType value="Timer"/>
   <extensions />
   <guid value="{MSG_TIMER}"/>
   <scope_guid value="{DISGUISED}"/>
   <name value="PropHunt_MessageTimer"/>
   <timer>
    <units value="Seconds"/>
    <seconds value="{msg_period}"/>
   </timer>
   <flags>
    <AutoStart value="true"/>
    <Repeat value="true"/>
   </flags>
  </timer>
"""
k = s.find('\n </timers>') + 1; s = s[:k] + timer + s[k:]
gr, bg, gl, gn, me, tf, dv, rd, tf2, mu, rd2, ts, a1, a2, a3, msg = (next(ids) for _ in range(16))
def get(guid, var, name, x): return hdr(guid, 'get', x, 200, '', var) + f'       <nodeName value="Get {name}"/>\n       <debugLabel value=""/>\n' + END
def app(guid, x, a, b): return fn(guid, x, F_APPEND, 'Types::String::Append', 'munctional', f'       <A value="{a}"/>\n       <B value="{b}"/>\n', 200)
nodes = (hdr(bg, 'begin_signal_receiver', 0) + '       <nodeName value="OnPropHunt_MessageTimer"/>\n       <debugLabel value=""/>\n' + END +
         get(gl, VAR_LEFT, 'PropHunt_TauntLeft', 100) + get(gn, VAR_NAME, 'PropHunt_ShapeName', 900) +
         fn(me, 150, GET_MY_ID, 'Entity::EntityUtils::GetMyEntityId', 'imperative', '', 0, ENTITY_UTILS, 'EnvComponent') +
         fn(tf, 300, F_TOF, 'Types::Int32::ToFloat', 'imperative', '       <Value value="0"/>\n') +
         fn(dv, 450, F_DIV, 'Types::Float::Divide', 'imperative', '       <A value="0"/>\n       <B value="10"/>\n') +
         fn(rd, 600, F_RND, 'Types::Float::RoundToInt32', 'munctional', '       <Value value="0"/>\n', 200) +
         fn(tf2, 750, F_TOF, 'Types::Int32::ToFloat', 'imperative', '       <Value value="0"/>\n') +
         fn(mu, 900, F_MUL, 'Types::Float::Multiply', 'imperative', '       <A value="0"/>\n       <B value="10"/>\n') +
         fn(rd2, 1050, F_RND, 'Types::Float::RoundToInt32', 'munctional', '       <Value value="0"/>\n', 200) +
         fn(ts, 1150, F_TOSTR, 'Types::Int32::ToString', 'munctional', '       <Value value="0"/>\n', 200) +
         app(a1, 1250, 'Taunt dans ', '') + app(a2, 1350, '', ' s - Objet : ') + app(a3, 1450, '', '') +
         fn(msg, 1600, F_MSG, 'Utils::DisplayServerMessage', 'imperative',
            f'       <Type value="{mtype}"/>\n       <IconType>\n        <id value="1807976761"/>\n        <cachedName value="ToolResupply"/>\n       </IconType>\n       <Message value=""/>\n       <TargetPlayer value="0"/>\n'))
links = (link(bg, 'Out', me, 'In') + link(me, 'Out', tf, 'In') + link(gl, 'Value', tf, 'Value') +
         link(tf, 'Out', dv, 'In') + link(tf, 'Result', dv, 'A') + link(dv, 'Result', rd, 'Value') +
         link(dv, 'Out', tf2, 'In') + link(rd, 'Result', tf2, 'Value') + link(tf2, 'Out', mu, 'In') + link(tf2, 'Result', mu, 'A') +
         link(mu, 'Result', rd2, 'Value') + link(rd2, 'Result', ts, 'Value') + link(mu, 'Out', msg, 'In') +
         link(me, 'Entity', msg, 'TargetPlayer') + link(ts, 'String', a1, 'B') + link(a1, 'String', a2, 'A') +
         link(a2, 'String', a3, 'A') + link(gn, 'Value', a3, 'B') + link(a3, 'String', msg, 'Message'))
g = f"""
  <Element>
   <header>
    <guid value="{gr}"/>
    <scope_guid value="{DISGUISED}"/>
    <name value="OnPropHunt_MessageTimer"/>
    <type value="signal_receiver"/>
    <context_guid value="{MSG_TIMER}"/>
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
  </Element>"""
k = s.find('</graphs>'); s = s[:k] + g + s[k:]
open(sys.argv[2], 'w', encoding='utf-8', newline='').write(s)
print('ok type', mtype)
