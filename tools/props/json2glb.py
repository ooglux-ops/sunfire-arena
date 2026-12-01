import sys,json,struct,base64
j=json.load(open(sys.argv[1]));u=j['buffers'][0]['uri'];B=base64.b64decode(u[u.index(',')+1:]);del j['buffers'][0]['uri']
J=json.dumps(j,separators=(',',':')).encode();J+=b' '*((4-len(J)%4)%4);B+=b'\0'*((4-len(B)%4)%4)
out=struct.pack('<III',0x46546C67,2,12+8+len(J)+8+len(B))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x004E4942)+B
open(sys.argv[2],'wb').write(out)
