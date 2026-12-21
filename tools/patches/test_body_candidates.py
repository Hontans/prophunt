"""ESSAI (pas pour le jeu) : un moyen de cacher le tissu par forme (Shape_i), objets caches.
usage : test_body_candidates.py <step14f> <sortie>"""
import sys,re
a,b=sys.argv[1:3]
P='7c0e5a31-5d2f-4b8e-9f41-0a6b3c1d'
s=open(a,encoding='utf-8',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'
E='%ENGINE%/EngineAssets/Materials/'
M={2:E+'lens_optics',3:E+'Fog/WaterFogVolumeInto',4:E+'Fog/OceanInto',5:'Materials/Decals/Default',6:'Materials/Ocean/water_wave',
7:'objects/default/collision/collision_proxy.mtl',8:'objects/default/collision/collision_proxy_nodraw.mtl',9:'materials/nodraw.mtl',10:'materials/material_nodraw.mtl',
11:'objects/default/nodraw.mtl',12:'Materials/material_layers_default',13:E+'PhysProxyTooBig',14:'zzz/none.mtl'}
def act(i,name,guid,props):
    return nl.join([' <action_instance>','  <guid value="%s%04x"/>'%(P,0x3900+i),'  <scope_guid value="%s%04x"/>'%(P,0x3030+i),
    '  <name value="%s"/>'%name,'  <action_guid value="%s"/>'%guid,'  <component_instance_guid value="f50125a9-be77-4b32-bced-cb8145b8091c"/>',
    '  <properties>']+props+['  </properties>','  <elementType value="ActionInstance"/>','  <extensions />',' </action_instance>',''])
def par(n): return ['   <dummySlotType value="Character"/>','   <skinBundleSelector>','    <enabled value="false"/>','   </skinBundleSelector>','   <subMaterialId value="0"/>',
 '   <optionalBlendTime>','    <enabled value="false"/>','   </optionalBlendTime>','   <revertOnStop value="true"/>','   <name value="%s"/>'%n,'   <type value="Float"/>','   <targetValue value="0"/>']
o=act(0,'T_opacity','f79f41a0-c15f-48d1-baf9-b54e80ca791b',par('opacity'))+act(1,'T_alpha','f79f41a0-c15f-48d1-baf9-b54e80ca791b',par('alpha'))
for i,m in M.items(): o+=act(i,'T_mtl_%d'%i,'2d0eafff-d631-408e-8801-e5ae6e93559e',['   <materialFileName value="%s"/>'%m])
o=nl.join((' '+l if l else l) for l in o.split(nl))
k=s.index('<name value="PropHunt_InvisibleBody"/>'); k=s.rfind('  <action_instance>',0,k); k=s.rfind(nl,0,k)+len(nl)
s=s[:k]+o+s[k:]
n=0
for i in range(15):
    j=s.index('<guid value="%s%04x"/>'%(P,0x31a0+i)); q=s.index('<show value="true"/>',j); assert q-j<700
    s=s[:q]+'<show value="false"/>'+s[q+len('<show value="true"/>'):]; n+=1
import xml.dom.minidom,xml.etree.ElementTree as ET
ET.fromstring(s.encode('utf-8')); open(b,'w',encoding='utf-8',newline='').write(s); print('xml ok',n)
