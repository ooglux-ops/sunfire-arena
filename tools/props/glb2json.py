import sys,json,struct,base64
b=open(sys.argv[1],'rb').read();o=12;J=None;B=None
while o<len(b):
  l,t=struct.unpack('<II',b[o:o+8]);c=b[o+8:o+8+l];o+=8+l
  if t==0x4E4F534A:J=json.loads(c)
  else:B=c
J['buffers'][0]['uri']='data:application/octet-stream;base64,'+base64.b64encode(B).decode()
J['buffers'][0]['byteLength']=len(B)
open(sys.argv[2],'w').write(json.dumps(J,separators=(',',':')))
