from gk2_parse_v2 import *
import sys,struct
# ecma 335 instructions
ops={}
def add(start,names,kind=''):
 for i,n in enumerate(names.split()):
  if n!='_':ops[start+i]=(n,kind)
add(0x00,'nop break ldarg.0 ldarg.1 ldarg.2 ldarg.3 ldloc.0 ldloc.1 ldloc.2 ldloc.3 stloc.0 stloc.1 stloc.2 stloc.3')
add(0x0e,'ldarg.s ldarga.s starg.s ldloc.s ldloca.s stloc.s','B')
add(0x14,'ldnull ldc.i4.m1 ldc.i4.0 ldc.i4.1 ldc.i4.2 ldc.i4.3 ldc.i4.4 ldc.i4.5 ldc.i4.6 ldc.i4.7 ldc.i4.8')
add(0x1f,'ldc.i4.s','b');add(0x20,'ldc.i4','i');add(0x21,'ldc.i8','q');add(0x22,'ldc.r4','f');add(0x23,'ldc.r8','d');add(0x25,'dup pop');add(0x27,'jmp call calli','T');add(0x2a,'ret');add(0x2b,'br.s brfalse.s brtrue.s beq.s bge.s bgt.s ble.s blt.s bne.un.s bge.un.s bgt.un.s ble.un.s blt.un.s','s');add(0x38,'br brfalse brtrue beq bge bgt ble blt bne.un bge.un bgt.un ble.un blt.un','l');add(0x45,'switch','S');add(0x46,'ldind.i1 ldind.u1 ldind.i2 ldind.u2 ldind.i4 ldind.u4 ldind.i8 ldind.i ldind.r4 ldind.r8 ldind.ref stind.ref stind.i1 stind.i2 stind.i4 stind.i8 stind.r4 stind.r8 add sub mul div div.un rem rem.un and or xor shl shr shr.un neg not conv.i1 conv.i2 conv.i4 conv.i8 conv.r4 conv.r8 conv.u4 conv.u8');add(0x6f,'callvirt cpobj ldobj ldstr newobj castclass isinst','T');add(0x76,'conv.r.un');add(0x79,'unbox','T');add(0x7a,'throw');add(0x7b,'ldfld ldflda stfld ldsfld ldsflda stsfld stobj','T');add(0x82,'conv.ovf.i1.un conv.ovf.i2.un conv.ovf.i4.un conv.ovf.i8.un conv.ovf.u1.un conv.ovf.u2.un conv.ovf.u4.un conv.ovf.u8.un conv.ovf.i.un conv.ovf.u.un');add(0x8c,'box newarr','T');add(0x8e,'ldlen');add(0x8f,'ldelema','T');add(0x90,'ldelem.i1 ldelem.u1 ldelem.i2 ldelem.u2 ldelem.i4 ldelem.u4 ldelem.i8 ldelem.i ldelem.r4 ldelem.r8 ldelem.ref stelem.i stelem.i1 stelem.i2 stelem.i4 stelem.i8 stelem.r4 stelem.r8 stelem.ref');add(0xa3,'ldelem stelem unbox.any','T');add(0xb3,'conv.ovf.i1 conv.ovf.u1 conv.ovf.i2 conv.ovf.u2 conv.ovf.i4 conv.ovf.u4 conv.ovf.i8 conv.ovf.u8');add(0xc2,'refanyval','T');add(0xc3,'ckfinite');add(0xc6,'mkrefany','T');add(0xd0,'ldtoken','T');add(0xd1,'conv.u2 conv.u1 conv.i conv.ovf.i conv.ovf.u add.ovf add.ovf.un mul.ovf mul.ovf.un sub.ovf sub.ovf.un endfinally');add(0xdd,'leave','l');add(0xde,'leave.s','s');add(0xdf,'stind.i conv.u');add(0xfe00,'arglist ceq cgt cgt.un clt clt.un');add(0xfe06,'ldftn ldvirtftn','T');add(0xfe09,'ldarg ldarga starg ldloc ldloca stloc','H');add(0xfe0f,'localloc');add(0xfe11,'endfilter');add(0xfe12,'unaligned.','B');add(0xfe13,'volatile. tail.');add(0xfe15,'initobj constrained.','T');add(0xfe17,'cpblk initblk');add(0xfe19,'no.','B');add(0xfe1a,'rethrow');add(0xfe1c,'sizeof','T');add(0xfe1d,'refanytype readonly.')
# precompute owners
mo={};fo={}
for i,t in types.items():
 for col,table,d in [(4,4,fo),(5,6,mo)]:
  for j in range(row(2,i)[col],row(2,i+1)[col] if i<rows[2] else rows[table]+1):d[j]=t

def tn(x):
 tab=x&3;v=x>>2
 return types.get(v,'?') if tab==0 else string(row(1,v)[1]) if tab==1 else f'TypeSpec({v})'
def userstr(i):
 p=st['#US'][0]+i;a=b[p];p+=1
 if a&0x80:
  if a&0x40:a=((a&0x1f)<<24)|(b[p]<<16)|(b[p+1]<<8)|b[p+2];p+=3
  else:a=((a&0x3f)<<8)|b[p];p+=1
 return b[p:p+a-1].decode('utf-16le','replace')
def token(x):
 a=x>>24;j=x&0xffffff
 try:
  if a==6:return mo[j]+'::'+methods[j]
  if a==4:return fo[j]+'::'+fields[j]
  if a==10:
   c,n,sig=row(10,j);tag=c&7;k=c>>3
   own=types[k] if tag==0 else string(row(1,k)[1]) if tag==1 else 'TypeSpec' if tag==4 else str(c)
   return own+'::'+string(n)
  if a==1:return string(row(1,j)[1])
  if a==2:return types[j]
  if a==0x70:return repr(userstr(j))
 except:pass
 return ''
def dis(code):
 p=0
 while p<len(code):
  off=p; op=code[p];p+=1
  if op==0xfe:op=(op<<8)|code[p];p+=1
  if op not in ops:raise ValueError((hex(op),p-1))
  n,k=ops[op];v=None;display=''
  if k=='S':
   count=struct.unpack_from('<I',code,p)[0];p+=4;v=struct.unpack_from('<'+'i'*count,code,p);p+=4*count;display=str([hex(p+x) for x in v])
  elif k:
   f={'T':'I','s':'b','l':'i'}.get(k,k);v=struct.unpack_from('<'+f,code,p)[0];p+=struct.calcsize(f);display= (f'{v:08x} {token(v)}' if k=='T' else f'{p+v:04x}' if k in ('s','l') else str(v))
  yield off,n,k,v,display

def show(j):
 off,h,sz,code=methodbody(j);print(f'\n{j+0x6000000:08x} {mo[j]}::{methods[j]} sig={blob(row(6,j)[4]).hex()} file={off:x} len={sz} hdr={b[off:off+h].hex()}')
 for o,n,k,v,d in dis(code):print(f'{o:04x}: {n:16} {d}')
if __name__=='__main__':
 for arg in sys.argv[1:]:show(int(arg,16)&0xffffff)
