import struct as s
from pathlib import Path
b=Path(__import__('os').environ['GK2_ORIGINAL_DLL']).read_bytes()
u16=lambda p:s.unpack_from('<H',b,p)[0]
u32=lambda p:s.unpack_from('<I',b,p)[0]
u64=lambda p:s.unpack_from('<Q',b,p)[0]
pe=u32(0x3c); opt=pe+24; n=u16(pe+6); sh=opt+u16(pe+20)
sec=[(u32(sh+i*40+12),u32(sh+i*40+8),u32(sh+i*40+20),u32(sh+i*40+16)) for i in range(n)]
def rva(x):
 for va,vs,raw,rs in sec:
  if va<=x<va+max(vs,rs):return x-va+raw
 raise ValueError(x)
cli=rva(u32(opt+96+14*8)); md=rva(u32(cli+8)); p=md+16+u32(md+12); p=(p+3)&~3; streams=u16(p+2); p+=4
st={}
for i in range(streams):
 off,size=u32(p),u32(p+4); end=b.index(0,p+8); name=b[p+8:end].decode();st[name]=(md+off,size);p=(end+4)&~3
print('streams',st,'cli flags',hex(u32(cli+16)))
t=st['#~'][0]; hs=b[t+6]; valid=u64(t+8);p=t+24
rows={}
for i in range(64):
 if valid>>i&1:rows[i]=u32(p);p+=4
print('rows',rows)
ss=4 if hs&1 else 2;gs=4 if hs&2 else 2;bs=4 if hs&4 else 2
ix=lambda i:4 if rows.get(i,0)>=65536 else 2
ci=lambda bits,*ts:4 if max(rows.get(i,0) for i in ts)>=1<<(16-bits) else 2
sizes={0:[2,ss,gs,gs,gs],1:[ci(2,0,26,35,1),ss,ss],2:[4,ss,ss,ci(2,2,1,27),ix(4),ix(6)],3:[ix(4)],4:[2,ss,bs],5:[ix(6)],6:[4,2,2,ss,bs,ix(8)],7:[ix(8)],8:[2,2,ss],9:[ix(2),ci(2,2,1,27)],10:[ci(3,2,1,26,6,27),ss,bs],11:[2,ci(2,4,8,23),bs]}
starts={}
for i in range(12):
 starts[i]=p;p+=rows.get(i,0)*sum(sizes[i])
def row(i,j):
 p=starts[i]+(j-1)*sum(sizes[i]);out=[]
 for sz in sizes[i]:out.append(int.from_bytes(b[p:p+sz],'little'));p+=sz
 return out
def string(i):
 p=st['#Strings'][0]+i;return b[p:b.index(0,p)].decode('utf-8','replace')
def blob(i):
 p=st['#Blob'][0]+i; a=b[p];p+=1
 if a&0x80:
  if a&0x40:a=((a&0x1f)<<24)|(b[p]<<16)|(b[p+1]<<8)|b[p+2];p+=3
  else:a=((a&0x3f)<<8)|b[p];p+=1
 return b[p:p+a]
types={j:string(row(2,j)[1]) for j in range(1,rows[2]+1)}
methods={j:string(row(6,j)[3]) for j in range(1,rows[6]+1)}
fields={j:string(row(4,j)[1]) for j in range(1,rows[4]+1)}
def owner(j,col,table):
 for i in types:
  first=row(2,i)[col];end=row(2,i+1)[col] if i<rows[2] else rows[table]+1
  if first<=j<end:return types[i]
def methodbody(j):
 v=row(6,j);off=rva(v[0]);f=b[off];
 if f&3==2: hdr=1;sz=f>>2
 elif f&3==3:hdr=(u16(off)>>12)*4;sz=u32(off+4)
 else:raise ValueError((j,off,f))
 return off,hdr,sz,b[off+hdr:off+hdr+sz]
if __name__=='__main__':
 for i,n in types.items():
  if n in ['PlatformFeatures','PlatformWaterTier','PlatformSpecificMultiMaterial','MaterialProvider','GraphicsTierConfig']:
   rr=row(2,i); print('TYPE',i,n,rr)
   for j in range(rr[4],row(2,i+1)[4] if i<rows[2] else rows[4]+1):print(' FIELD',hex(0x04000000+j),fields[j],blob(row(4,j)[2]).hex())
   for j in range(rr[5],row(2,i+1)[5] if i<rows[2] else rows[6]+1):
    if n=='PlatformFeatures' or any(x in methods[j].lower() for x in ['water','resolve','material']):
     print(' METHOD',hex(0x06000000+j),methods[j],row(6,j),blob(row(6,j)[4]).hex(),methodbody(j)[:3],methodbody(j)[3].hex(' '))
 for j in range(1,rows.get(11,0)+1):
  ty,par,val=row(11,j)
  if par&3==0 and owner(par>>2,4,4) in ('PlatformWaterTier','PlatformSpecificMultiMaterial','PlatformFeatures'):
   print('CONST',fields[par>>2],ty,blob(val).hex())
