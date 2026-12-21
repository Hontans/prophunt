# step5d: the AIF can't read AbilityName (data link from its begin node never carries a value),
# so it only sends PropHunt_Disguise; each prop sends its own PropHunt_Shape_<name> signal to the hunter.
import re,sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
P='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
gi=s.find('<guid value="%s2e71"/>'%P)
ns=s.find('<nodes>',gi); ne=s.find('</nodes>',ns)
nodes=s[ns:ne]
nodes,n=re.subn(r'<Element>\s*<header>\s*<guid value="%s30c[0-9a-f]"/>.*?</detail>\s*</Element>\s*'%P,'',nodes,flags=re.S)
assert n==7,n
s=s[:ns]+nodes+s[ne:]
gi=s.find('<guid value="%s2e71"/>'%P); ls=s.find('<links>',gi); le=s.find('</links>',ls)
s=s[:ls]+'<links>\n     <Element>\n      <src_node_guid value="%s2e72"/>\n      <src_output_name value="Out"/>\n      <dst_node_guid value="%s2e73"/>\n      <dst_input_name value="In"/>\n     </Element>\n    '%(P,P)+s[le:]
assert '%s30c0'%P not in s
open(dst,'w').write(s); print('ok')
