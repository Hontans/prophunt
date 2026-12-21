# step5c: replace the string Switch (never fired) by a chain of Types::String::Compare conditions.
import re,sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
NAMES=['barrel','crate_a','crate_e','chair','bucket','workbench','haybox']
P='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
B=P+'2e72'; SW=P+'30b0'; D=P+'2e73'
CMP=[P+'30c%x'%i for i in range(len(NAMES))]
SEND=[P+'309%x'%i for i in range(len(NAMES))]
def link(a,o,b,i): return '<Element>\n      <src_node_guid value="%s"/>\n      <src_output_name value="%s"/>\n      <dst_node_guid value="%s"/>\n      <dst_input_name value="%s"/>\n     </Element>'%(a,o,b,i)
def node(g,name,x,y): return '''<Element>
      <header>
       <guid value="%s"/>
       <type value="call condition"/>
       <context_guid value=""/>
       <ref_guid value="fd768ad6-4cf0-48f3-bf77-dbbbfdb670ef"/>
       <pos>
        <Element value="%d"/>
        <Element value="%d"/>
       </pos>
      </header>
      <detail>
       <nodeName value="Types::String::Compare"/>
       <debugLabel value=""/>
       <conditionType value="EnvGlobal"/>
       <A value=""/>
       <B value="%s"/>
       <Mode value="Equal"/>
      </detail>
     </Element>'''%(g,x,y,name)
gi=s.find('<guid value="%s2e71"/>'%P)
ns=s.find('<nodes>',gi); ne=s.find('</nodes>',ns)
nodes=s[ns:ne]
# remove switch node
m=re.search(r'<Element>\s*<header>\s*<guid value="%s"/>.*?</detail>\s*</Element>'%SW,nodes,flags=re.S)
assert m
nodes=nodes[:m.start()]+'\n     '.join(node(CMP[i],n,450+200*i,-100) for i,n in enumerate(NAMES))+nodes[m.end():]
s=s[:ns]+nodes+s[ne:]
gi=s.find('<guid value="%s2e71"/>'%P)
ls=s.find('<links>',gi); le=s.find('</links>',ls)
L=[link(B,'Out',D,'In'),link(D,'Out',CMP[0],'In')]
for i in range(len(NAMES)):
    L.append(link(B,'AbilityName',CMP[i],'A'))
    L.append(link(CMP[i],'True',SEND[i],'In'))
    if i+1<len(NAMES): L.append(link(CMP[i],'False',CMP[i+1],'In'))
s=s[:ls]+'<links>\n     '+'\n     '.join(L)+'\n    '+s[le:]
assert SW not in s
open(dst,'w').write(s)
print('ok',len(L),'links')
