import zipfile, io, os
os.makedirs('seeds', exist_ok=True)
def mk(n, f): b = io.BytesIO(); f(b); open('seeds/'+n,'wb').write(b.getvalue())
def two(m, c=b''):
    def f(b):
        with zipfile.ZipFile(b,'w',m) as z: z.writestr('a.txt','AAAAAAAA'); z.writestr('b.txt','BBBBBBBB'); z.comment=c
    return f
mk('stored.zip', two(0)); mk('deflate.zip', two(8)); mk('comment.zip', two(0,b'hello comment'))
def z64(b):
    with zipfile.ZipFile(b,'w') as z:
        with z.open(zipfile.ZipInfo('a.txt'),'w',force_zip64=True) as f: f.write(b'AAAAAAAA')
mk('zip64field.zip', z64)
class S(io.BytesIO):
    def seekable(self): return False
    def tell(self): raise OSError
    def seek(self,*a): raise OSError
s=S(); two(0)(s); open('seeds/descriptor.zip','wb').write(s.getvalue())
import re,struct
b=io.BytesIO(); two(0)(b); b=b.getvalue(); e=b.rfind(b'PK\5\6'); n,sz,off=struct.unpack('<HII',b[e+10:e+20])
open('seeds/zip64end.zip','wb').write(b[:e]+struct.pack('<4sQ2H2I4Q',b'PK\6\6',44,45,45,0,0,n,n,sz,off)+struct.pack('<4sIQI',b'PK\6\7',0,e,1)+struct.pack('<4s4H2IH',b'PK\5\6',0,0,65535,65535,2**32-1,2**32-1,0))
open('zip.dict','w').write('\n'.join(f'"{x}"' for x in [r'PK\x01\x02',r'PK\x03\x04',r'PK\x05\x06',r'PK\x06\x06',r'PK\x06\x07',r'PK\x07\x08',r'\x01\x00',r'up',r'\xff\xff',r'\xff\xff\xff\xff'])+'\n')
