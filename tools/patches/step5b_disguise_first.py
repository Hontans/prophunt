# step5b: in the SetSelectedAbility AIF graph, send PropHunt_Disguise first (as in step4, which worked),
# then go to the shape switch. Shape sends no longer chain to Disguise.
import re,sys
src,dst=sys.argv[1],sys.argv[2]
s=open(src).read()
B='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e72'; SW='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d30b0'; D='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e73'
def link(a,o,b,i): return '<Element>\n      <src_node_guid value="%s"/>\n      <src_output_name value="%s"/>\n      <dst_node_guid value="%s"/>\n      <dst_input_name value="%s"/>\n     </Element>'%(a,o,b,i)
i=s.find('<guid value="7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d2e71"/>'); ls=s.find('<links>',i); le=s.find('</links>',ls)
seg=s[ls:le]
els=re.findall(r'<Element>.*?</Element>',seg,flags=re.S)
keep=[]
for e in els:
    src_=re.search(r'src_node_guid value="([^"]+)"',e).group(1); out=re.search(r'src_output_name value="([^"]+)"',e).group(1)
    dst_=re.search(r'dst_node_guid value="([^"]+)"',e).group(1)
    if src_==B and out=='Out': continue
    if dst_==D: continue
    keep.append(e)
keep=[link(B,'Out',D,'In'),link(D,'Out',SW,'In')]+keep
new='<links>\n     '+'\n     '.join(keep)+'\n    '
s=s[:ls]+new+s[le:]
open(dst,'w').write(s)
print(len(els),'->',len(keep))
