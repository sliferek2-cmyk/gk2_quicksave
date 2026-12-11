import struct as S, zipfile, hashlib, pathlib
from gk2_il import *
base=b
assert len(base)==len(b)
wo,wh,wsz,wc=methodbody(0x37e1)
assert base[wo+wh:wo+wh+wsz]==bytes.fromhex('28 d0 37 00 06 6f cd 37 00 06 2a')
assert base[:wo+wh]==b[:wo+wh] and base[wo+wh+wsz:]==b[wo+wh+wsz:]
align=lambda x,a:(x+a-1)&~(a-1)
p32=lambda x:S.pack('<I',x)
p16=lambda x:S.pack('<H',x)
def set32(buf,off,x):S.pack_into('<I',buf,off,x)
def packrow(table,values):
 assert len(values)==len(sizes[table]);return b''.join(x.to_bytes(sz,'little') for x,sz in zip(values,sizes[table]))
# All old metadata indices and native RVAs remain stable. New public helper type owns two static flags and callbacks.
strings=bytearray(b[st['#Strings'][0]:sum(st['#Strings'])]);us=bytearray(b[st['#US'][0]:sum(st['#US'])]);
def addstr(v):
 i=len(strings);strings.extend(v.encode('utf-8')+b'\0');return i
def addus(v):
 i=len(us);raw=v.encode('utf-16le');n=len(raw)+1
 assert n<0x4000
 us.extend(bytes([n]) if n<128 else bytes([0x80|(n>>8),n&255]));us.extend(raw);us.append(int(any((ord(c)>255 or ord(c) in list(range(1,9))+list(range(14,32))+[39,45,127]) for c in v)));return 0x70000000|i
T=rows[2]+1;F=rows[4]+1;M=rows[6]+1
loaded=0x04000000|F;saved=0x04000000|(F+1);ok=0x06000000|M;fail=0x06000000|(M+1)
messages={}
def msg(v):
 if v not in messages:messages[v]=addus(v)
 return messages[v]
class IL:
 def __init__(self):self.c=bytearray();self.labels={};self.br=[]
 def emit(self,*op):self.c.extend(op)
 def tok(self,op,t):self.emit(op);self.c.extend(p32(t))
 def call(self,t):self.tok(0x28,t)
 def cv(self,t):self.tok(0x6f,t)
 def field(self,op,t):self.tok(op,t)
 def lit(self,s):self.tok(0x72,msg(s))
 def log(self,s,level='info'):self.lit(s);self.call({'info':0x0a000148,'warn':0x0a000053,'error':0x0a000004}[level])
 def label(self,n):assert n not in self.labels;self.labels[n]=len(self.c)
 def branch(self,op,label):self.emit(op);self.br.append((len(self.c),label));self.c.extend(b'\0'*4)
 def finish(self):
  for p,l in self.br:S.pack_into('<i',self.c,p,self.labels[l]-(p+4))
  return bytes(self.c)
 def check(self,op,reason,stack=0):
  # branch on condition satisfied; otherwise log precise reason and run original update ticks.
  good='pass'+str(len(self.c));self.branch(op,good)
  if stack:self.emit(*([0x26]*stack))
  self.log('[GK2 QuickSave v2] BLOCKED: '+reason,'warn');self.branch(0x38,'ticks');self.label(good)
 def i4(self,v):self.emit(0x20);self.c.extend(S.pack('<i',v))
 def action(self,method):self.emit(0x14,0xfe,0x06);self.c.extend(p32(method));self.tok(0x73,0x0a0000d8)
# A one-shot activation log and a key detection log BEFORE original workshop ticks.
a=IL();a.field(0x7e,loaded);a.branch(0x3a,'input');a.emit(0x17);a.field(0x80,loaded);a.log('[GK2 QuickSave v2] ACTIVE - F5 ready');a.label('input')
a.i4(286);a.call(0x0a000bfd);a.branch(0x39,'ticks');a.log('[GK2 QuickSave v2] F5 detected')
# Keep critical protections. Use individually logged, independent checks instead of a silent shared return.
a.emit(0x02);a.call(0x06003402);a.emit(0x17);a.check(0x3b,'not in game')
a.call(0x0600340e);a.check(0x39,'game paused')
a.call(0x060033d3);a.check(0x39,'shutdown requested')
a.emit(0x02);a.field(0x7b,0x0400283c);a.check(0x3a,'no GameSave')
a.emit(0x02);a.field(0x7b,0x04002857);a.check(0x3a,'no active save slot')
a.emit(0x02);a.field(0x7b,0x04002843);a.emit(0x25,0x14);a.call(0x0a000013);a.check(0x3a,'no player controller',1)
a.emit(0x25);a.cv(0x06001a30);a.check(0x3a,'player controls disabled',1)
a.emit(0x25);a.cv(0x06001a43);a.emit(0x14);a.call(0x0a000013);a.check(0x3a,'no active scene',1)
# Retain a guard on the player's state but permit ordinary work state as well as free state.
a.cv(0x06001a3e);a.emit(0x25);a.check(0x3a,'no player state machine',1);a.cv(0x06001bbc);a.emit(0x25);a.check(0x3a,'no current player state',1)
a.emit(0x25);a.tok(0x75,0x02000000+984);a.branch(0x3a,'free');a.tok(0x75,0x02000000+989);a.check(0x3a,'player busy (not free or working)');a.branch(0x38,'energy');a.label('free');a.emit(0x26);a.label('energy')
a.call(0x0600340c);a.emit(0x25);a.check(0x3a,'no player data',1);a.field(0x7b,0x04002313);a.emit(0x25);a.check(0x3a,'no energy system',1)
a.emit(0x25);a.cv(0x0600233b);a.check(0x39,'sleeping',1);a.emit(0x25);a.cv(0x0600233d);a.check(0x39,'resting',1);a.cv(0x0600233f);a.check(0x39,'sleep transition')
a.emit(0x16);a.field(0x80,saved);a.log('[GK2 QuickSave v2] START - calling SaveSystem.Save')
a.emit(0x02);a.field(0x7b,0x04002857);a.emit(0x02);a.field(0x7b,0x0400283c);a.action(ok);a.action(fail);a.emit(0x17,0x14);a.call(0x060022f7)
# UI notification is AFTER synchronous Save has returned, not inside success callback (UI cannot invalidate save result).
a.field(0x7e,saved);a.branch(0x39,'ticks');a.call(0x0a0004b3);a.emit(0x25,0x14);a.call(0x0a000013);a.branch(0x39,'no_ui');a.lit('GK2_QUICKSAVE_SUCCESS');a.lit('Gra zapisana pomy\u015blnie');a.cv(0x06003ecd);a.branch(0x38,'ticks');a.label('no_ui');a.emit(0x26);a.log('[GK2 QuickSave v2] SUCCESS but notification UI unavailable','warn')
a.label('ticks');a.call(0x06005a79);a.call(0x06003857);a.emit(0x2a);update=a.finish()
suc=IL();suc.emit(0x17);suc.field(0x80,saved);suc.log('[GK2 QuickSave v2] SUCCESS - game and slot data written');suc.emit(0x2a)
err=IL();err.log('[GK2 QuickSave v2] FAILED - game reported save failure','error');err.emit(0x2a)
# New read+execute section after existing sections; all old RVA addresses are unchanged.
newva=align(max(va+max(vs,rs) for va,vs,raw,rs in sec),u32(opt+32));newsec=bytearray();locs=[]
for code in [update,suc.finish(),err.finish()]:
 newsec.extend(b'\0'*(align(len(newsec),4)-len(newsec)));locs.append(newva+len(newsec));newsec.extend(S.pack('<HHII',0x3003,8,len(code),0)+code)
# Construct new CLR metadata root: preserve table rows and indices, append new type/field/method rows.
mt=st['#~'][0];oldtables=bytearray(b[mt:mt+st['#~'][1]])
newtype=packrow(2,[0x00100181,addstr('GK2QuickSaveDiagnostics'),0,(1<<2)|1,F,M])
newfields=b''.join(packrow(4,[0x0016,addstr(n),583]) for n in ['Loaded','SaveSucceeded'])
newmethods=b''.join(packrow(6,[r,0,0x0096,addstr(n),row(6,0x3857)[4],rows[8]+1]) for r,n in zip(locs[1:],['OnSuccess','OnFailure']))
# Change private raw text notification overload to internal so MainGame can invoke it without translation.
notrow=starts[6]-mt+(0x3ecd-1)*sum(sizes[6]);oldflags=S.unpack_from('<H',oldtables,notrow+6)[0];assert oldflags&7==1;S.pack_into('<H',oldtables,notrow+6,(oldflags&~7)|3)
uprow=starts[6]-mt+(0x3421-1)*sum(sizes[6]);set32(oldtables,uprow,locs[0])
# Append at the end of each original table, backwards so offsets stay valid.
for tb,extra,count in [(6,newmethods,2),(4,newfields,2),(2,newtype,1)]:
 end=starts[tb]-mt+rows[tb]*sum(sizes[tb]);oldtables[end:end]=extra
 countoff=24+4*list(sorted(rows)).index(tb);set32(oldtables,countoff,rows[tb]+count)
# no heap width changes (original #Strings and #Blob already 4 bytes, #GUID 2 bytes).
assert all(len(heap)<0x1000000 for heap in [strings,us])
streams={'#~':bytes(oldtables),'#Strings':bytes(strings),'#US':bytes(us),'#GUID':b[st['#GUID'][0]:sum(st['#GUID'])],'#Blob':b[st['#Blob'][0]:sum(st['#Blob'])]}
header=bytearray(b[md:st['#~'][0]]);p=align(16+u32(md+12),4)+4;metadata=bytearray(header)
for name,heap in streams.items():
 assert header[p+8:header.index(0,p+8)].decode()==name
 metadata.extend(b'\0'*(align(len(metadata),4)-len(metadata)));start=len(metadata);metadata.extend(heap);metadata.extend(b'\0'*(align(len(metadata),4)-len(metadata)))
 set32(metadata,p,start);set32(metadata,p+4,align(len(heap),4));p=align(header.index(0,p+8)+1,4)
newsec.extend(b'\0'*(align(len(newsec),4)-len(newsec)));newmdrva=newva+len(newsec);newsec.extend(metadata)
# Expand PE headers by one FileAlignment unit for a fourth section header. Adjust existing raw pointers, not RVAs.
fa=u32(opt+36);sa=u32(opt+32);oldhdr=u32(opt+60);newhdr=align(sh+(n+1)*40,fa);shift=newhdr-oldhdr;assert shift==fa
out=bytearray(base[:oldhdr]+b'\0'*shift+base[oldhdr:]);rawnew=align(len(out),fa);rawsize=align(len(newsec),fa)
assert rawnew==len(out)
for i in range(n):
 ss0=sh+i*40;set32(out,ss0+20,u32(ss0+20)+shift)
 for o in [24,28]:
  if u32(ss0+o):set32(out,ss0+o,u32(ss0+o)+shift)
if u32(pe+12):set32(out,pe+12,u32(pe+12)+shift)
S.pack_into('<H',out,pe+6,n+1);set32(out,opt+60,newhdr);set32(out,opt+4,u32(opt+4)+rawsize);set32(out,opt+56,align(newva+len(newsec),sa))
# debug directory PointerToRawData (including zero-size REPRO entry if nonzero)
for i in range(0,u32(opt+100+6*8),28):
 o=rva(u32(opt+96+6*8))+i;ptr=u32(o+24)
 if ptr:set32(out,o+shift+24,ptr+shift)
newsh=sh+n*40;out[newsh:newsh+40]=S.pack('<8sIIIIIIHHI',b'.gk2mod',len(newsec),newva,rawsize,rawnew,0,0,0,0,0x60000020)
set32(out,cli+shift+8,newmdrva);set32(out,cli+shift+12,len(metadata));out.extend(newsec);out.extend(b'\0'*(rawsize-len(newsec)))
# static invariants
assert out[wo+shift+wh:wo+shift+wh+wsz]==base[wo+wh:wo+wh+wsz]
assert out[rawnew+newmdrva-newva:rawnew+newmdrva-newva+4]==b'BSJB'
assert len(out)==rawnew+rawsize
pout=pathlib.Path(__import__('os').environ['GK2_PATCHED_DLL']);pout.write_bytes(out)
print('NEW',len(out),'sha256',hashlib.sha256(out).hexdigest(),'metadata',hex(newmdrva),'method RVAs',list(map(hex,locs)),'type',T,'fields',F,'methods',M,'IL len',len(update))
# check branch targets and stack shape for all emitted methods.
for code,desc in [(update,'Update'),(suc.finish(),'OnSuccess'),(err.finish(),'OnFailure')]:
 ins=list(dis(code)); idx={x[0]:i for i,x in enumerate(ins)}; seen={}; todo=[(0,0)];maximum=0
 calls={0x06005a79:(0,0),0x06003857:(0,0),0x0a000bfd:(1,1),0x06003402:(1,1),0x0600340e:(0,1),0x060033d3:(0,1),0x0a000013:(2,1),0x06001a30:(1,1),0x06001a43:(1,1),0x06001a3e:(1,1),0x06001bbc:(1,1),0x0600340c:(0,1),0x0600233b:(1,1),0x0600233d:(1,1),0x0600233f:(1,1),0x060022f7:(6,0),0x0a000148:(1,0),0x0a000053:(1,0),0x0a000004:(1,0),0x0a0004b3:(0,1),0x06003ecd:(3,0)}
 while todo:
  o,h=todo.pop()
  if o in seen:assert seen[o]==h,(desc,o,seen[o],h);continue
  seen[o]=h;i=idx[o];_,op,k,v,d=ins[i];nxt=ins[i+1][0] if i+1<len(ins) else None
  if op in ['call','callvirt']:pop,push=calls[v]
  elif op in ['ldarg.0','ldnull','ldstr','ldc.i4','ldc.i4.0','ldc.i4.1','ldsfld','ldftn']:pop,push=0,1
  elif op in ['ldfld','isinst']:pop,push=1,1
  elif op=='stsfld':pop,push=1,0
  elif op=='newobj':assert v==0x0a0000d8;pop,push=2,1
  elif op=='dup':pop,push=1,2
  elif op=='pop':pop,push=1,0
  elif op in ['brtrue','brfalse']:pop,push=1,0
  elif op=='beq':pop,push=2,0
  elif op=='br':pop,push=0,0
  elif op=='ret':assert h==0;continue
  else:raise ValueError(op)
  assert h>=pop,(desc,o,op,h);h=h-pop+push;maximum=max(maximum,h)
  assert nxt is not None
  if op!='br':todo.append((nxt,h))
  if k=='l':assert nxt+v in idx;todo.append((nxt+v,h))
 assert len(seen)==len(ins) and maximum<=8,(desc,len(seen),len(ins),maximum)
 print('verified',desc,len(ins),'instructions, max stack',maximum)
