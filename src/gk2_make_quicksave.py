import sys,struct,zipfile,hashlib
from pathlib import Path
from gk2_il import *
# Use the original game library; do not modify water.
base=b
wateroff,wh,wsz,watercode=methodbody(0x37e1)
assert wsz==11 and watercode==bytes.fromhex('28 d0 37 00 06 6f cd 37 00 06 2a')
assert base[wateroff+wh:wateroff+wh+wsz]==bytes.fromhex('28 d0 37 00 06 6f cd 37 00 06 2a')
assert base[:wateroff+wh]==b[:wateroff+wh] and base[wateroff+wh+wsz:]==b[wateroff+wh+wsz:]
# In MainGame.Update: preserve both original ticks, then check F5.
# Directly invoke the same SaveSystem.Save arguments as EnergySystem.StopSleeping.
c=bytearray()
def emit(*v):c.extend(v)
def tok(op,t):emit(op);c.extend(struct.pack('<I',t))
def call(t):tok(0x28,t)
def cv(t):tok(0x6f,t)
def fld(t):tok(0x7b,t)
fail_at={}
def check(op=0x2d,stack=0):
 # Reuse preceding failure blocks if a signed short branch can reach them.
 if stack in fail_at and -128<=fail_at[stack]-(len(c)+2)<=127:
  inverse={0x2d:0x2c,0x2c:0x2d,0x2e:0x33}[op]
  emit(inverse,(fail_at[stack]-(len(c)+2))&255)
 else:
  emit(op,1+stack)
  fail_at[stack]=len(c)
  if stack:emit(0x26)
  emit(0x2a)
oldoff,oldh,oldsz,oldcode=methodbody(0x3421)
assert oldcode==bytes.fromhex('28 79 5a 00 06 28 57 38 00 06 2a')
c.extend(oldcode[:-1])
# F5 = Unity KeyCode.F5 = 286; same legacy Input API already used in game ticks.
emit(0x20);c.extend(struct.pack('<i',286));call(0x0a000bfd);check()
# Game in progress, not paused, no shutdown.
emit(0x02);call(0x06003402);emit(0x17);check(0x2e)
call(0x0600340e);check(0x2c)
call(0x060033d3);check(0x2c)
# Valid save and active slot.
emit(0x02);fld(0x0400283c);check()
emit(0x02);fld(0x04002857);check()
# Player is alive (Unity object not null), controls enabled, and scene active.
emit(0x02);fld(0x04002843);emit(0x25,0x14);call(0x0a000013);check(stack=1)
emit(0x25);cv(0x06001a30);check(stack=1)
emit(0x25);cv(0x06001a43);emit(0x14);call(0x0a000013);check(stack=1)
# Normal free-player state (not attack, ladder, scripted action etc.).
cv(0x06001a3e);emit(0x25);check(stack=1);cv(0x06001bbc);tok(0x75,0x02000000+984);check()
# Guard against sleep/rest/transition as well as missing player data.
call(0x0600340c);emit(0x25);check(stack=1);fld(0x04002313);emit(0x25);check(stack=1)
emit(0x25);cv(0x0600233b);check(0x2c,1)
emit(0x25);cv(0x0600233d);check(0x2c,1)
cv(0x0600233f);check(0x2c)
# Save to the current slot, original callbacks=null, show normal save events=true.
emit(0x02);fld(0x04002857);emit(0x02);fld(0x0400283c);emit(0x14,0x14,0x17,0x14);call(0x060022f7);emit(0x2a)
print('IL size',len(c),'method body',len(c)+12)
for o,n,k,v,d in dis(c): print(f'{o:04x}: {n:16} {d}')
# fat header, maxstack 6 for original six-argument Save(), no locals or EH
body=struct.pack('<HHII',0x3003,6,len(c),0)+c
print('slack',sec[0][3]-sec[0][1])
assert len(body)<=sec[0][3]-sec[0][1]
# Use unused zero-filled padding at the end of existing .text section. No PE relocation.
va,vs,raw,rs=sec[0];dest=raw+vs;newrva=va+vs
assert dest%4==0 and base[dest:dest+len(body)]==bytes(len(body))
out=bytearray(base);out[dest:dest+len(body)]=body
# Update section virtual size and MethodDef RVA. Raw size and image size unchanged.
struct.pack_into('<I',out,sh+8,vs+len(body)); mdrow=starts[6]+(0x3421-1)*sum(sizes[6]); assert struct.unpack_from('<I',out,mdrow)[0]==row(6,0x3421)[0]
struct.pack_into('<I',out,mdrow,newrva)
# Verify offsets, header, and the unchanged original water method.
assert out[dest:dest+12]==struct.pack('<HHII',0x3003,6,len(c),0)
assert out[wateroff+wh:wateroff+wh+wsz]==base[wateroff+wh:wateroff+wh+wsz]
assert out[oldoff:oldoff+oldh+oldsz]==base[oldoff:oldoff+oldh+oldsz]
assert len(out)==len(base)
print('new method raw/rva',hex(dest),hex(newrva),'MethodDef',hex(mdrow),'sha256',hashlib.sha256(out).hexdigest())
Path(__import__('os').environ['GK2_PATCHED_DLL']).write_bytes(out)
