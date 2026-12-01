import sys,json,subprocess,os,glob
# args: cat/asset:target[:tex] ...
for spec in sys.argv[1:]:
  p=spec.split(':');ca,a=p[0].split('/');tgt=int(p[1]);ts=p[2] if len(p)>2 else '512'
  d=f'/home/claude/phm/{ca}';subprocess.run(['git','-C',d,'checkout','-q','HEAD','--',f'{a}/1k'])
  g=glob.glob(f'{d}/{a}/1k/*.gltf')[0];j=json.load(open(g))
  t=0
  for m in j['meshes']:
    for pr in m['primitives']:
      t+=j['accessors'][pr['indices']]['count']//3 if 'indices' in pr else j['accessors'][pr['attributes']['POSITION']]['count']//3
  r=min(1,tgt/t)
  subprocess.run(['/home/claude/tools/conv.sh',ca,a,f'{r:.4f}',ts])
  print(a,'orig',t,'ratio',round(r,4),flush=True)
