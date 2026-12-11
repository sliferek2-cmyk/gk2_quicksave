import sys,struct,hashlib,zipfile
from pathlib import Path
from gk2_il import *
patched=Path(__import__('os').environ['GK2_PATCHED_DLL']).read_bytes()
base=b
methodrow=starts[6]+(0x3421-1)*sum(sizes[6]); r=struct.unpack_from('<I',patched,methodrow)[0]
new_vs=struct.unpack_from('<I',patched,sh+8)[0]
assert sec[0][0]<=r<sec[0][0]+new_vs<=sec[1][0]
pos=rva(r);hdr,ms,size,local=struct.unpack_from('<HHII',patched,pos)
assert (hdr,ms,local)==(0x3003,6,0)
code=patched[pos+12:pos+12+size];assert pos+12+size<=sec[0][2]+sec[0][3]
# Compare baseline, limiting differences to two headers and injected method body.
allowed=[(sh+8,sh+12),(methodrow,methodrow+4),(pos,pos+12+size)]
assert all(x==y or any(a<=i<e for a,e in allowed) for i,(x,y) in enumerate(zip(base,patched)))
# Verify every reachable instruction, branch target, stack height and return.
ins=list(dis(code)); idx={x[0]:i for i,x in enumerate(ins)}; visited={}; todo=[(0,0)];maxstack=0
call_pop_push={0x06005a79:(0,0),0x06003857:(0,0),0x0a000bfd:(1,1),0x06003402:(1,1),0x0600340e:(0,1),0x060033d3:(0,1),0x0a000013:(2,1),0x06001a30:(1,1),0x06001a43:(1,1),0x06001a3e:(1,1),0x06001bbc:(1,1),0x0600340c:(0,1),0x0600233b:(1,1),0x0600233d:(1,1),0x0600233f:(1,1),0x060022f7:(6,0)}
while todo:
 off,h=todo.pop()
 if off in visited:assert visited[off]==h;continue
 visited[off]=h;i=idx[off];_,n,k,v,d=ins[i];nxt=ins[i+1][0] if i+1<len(ins) else None
 if n in ('call','callvirt'):pop,push=call_pop_push[v]
 elif n in ('ldarg.0','ldnull','ldc.i4.1','ldc.i4'):pop,push=0,1
 elif n in ('ldfld','isinst'):pop,push=1,1
 elif n=='dup':pop,push=1,2
 elif n=='pop':pop,push=1,0
 elif n in ('brtrue.s','brfalse.s'):pop,push=1,0
 elif n=='bne.un.s':pop,push=2,0
 elif n=='ret':assert h==0;continue
 else:raise ValueError(n)
 assert h>=pop;h=h-pop+push;maxstack=max(maxstack,h);assert nxt is not None
 todo.append((nxt,h))
 if k=='s':assert nxt+v in idx;todo.append((nxt+v,h))
assert len(visited)==len(ins) and maxstack==6
assert sum(1 for _,n,_,v,_ in ins if n=='call' and v==0x060022f7)==1
assert len(patched)==len(base)
print('Verified',len(ins),'instructions; max stack',maxstack,'body',size,'bytes; SHA256',hashlib.sha256(patched).hexdigest())
