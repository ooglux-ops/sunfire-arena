# give alpha-mode materials a real alpha channel derived from the black background of their JPG colour map
import json,sys,os
from PIL import Image
g=sys.argv[1];j=json.load(open(g));base=os.path.dirname(g);done={}
for mt in j['materials']:
  if mt.get('alphaMode') not in('MASK','BLEND'):continue
  ti=mt['pbrMetallicRoughness']['baseColorTexture']['index'];si=j['textures'][ti]['source'];im=j['images'][si]
  if si not in done:
    p=os.path.join(base,im['uri']);I=Image.open(p).convert('RGB');
    L=I.convert('L').point(lambda v:0 if v<10 else 255 if v>28 else int((v-10)/18*255))
    I.putalpha(L);np=p.rsplit('.',1)[0]+'_a.png';I.save(np);im['uri']=im['uri'].rsplit('.',1)[0]+'_a.png';im['mimeType']='image/png';done[si]=1
  mt['alphaMode']='MASK';mt['alphaCutoff']=.5;mt['doubleSided']=True
json.dump(j,open(g,'w'))
print('alphafix',len(done))
