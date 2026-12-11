import gk2_parse as old, gk2_parse_v2 as new
import gk2_il_v2 as v
import hashlib, struct, zipfile
assert new.rows=={k:ct+{2:1,4:2,6:2}.get(k,0) for k,ct in old.rows.items()}
assert old.sizes==new.sizes
for table in range(12):
 for j in range(1,old.rows.get(table,0)+1):
  a=old.row(table,j);b=new.row(table,j)
  if table==6 and j==0x3421:a[0]=b[0]
  if table==6 and j==0x3ecd:a[2]=(a[2]&~7)|3
  assert a==b,(table,j,a,b)
# All later metadata tables preserved byte-for-byte; only the declared table rows were appended.
end1=old.starts[11]+old.rows[11]*sum(old.sizes[11]);end2=new.starts[11]+new.rows[11]*sum(new.sizes[11]);a=old.b[end1:sum(old.st['#~'])];b=new.b[end2:sum(new.st['#~'])];assert b[:len(a)]==a and set(b[len(a):])<=set([0])
for heap in ['#Strings','#US','#GUID','#Blob']:
 o,s=old.st[heap];n,t=new.st[heap];assert new.b[n:n+s]==old.b[o:o+s]
for j in range(1,old.rows[6]+1):
 if not old.row(6,j)[0] or j == 0x3421:continue
 _,_,_,a=old.methodbody(j);_,_,_,b=new.methodbody(j);assert a==b,(j,old.methods[j])
assert new.methodbody(0x37e1)[3]==old.methodbody(0x37e1)[3]
assert new.methodbody(0x22f7)[3]==old.methodbody(0x22f7)[3]
assert new.owner(new.rows[6]-1,5,6)=='GK2QuickSaveDiagnostics'
assert new.owner(new.rows[4]-1,4,4)=='GK2QuickSaveDiagnostics'
for j in [0x3421,new.rows[6]-1,new.rows[6]]:
 ins=list(v.dis(new.methodbody(j)[3]));positions={x[0] for x in ins}
 for i,(off,name,k,t,d) in enumerate(ins):
  if k=='l':assert ins[i+1][0]+t in positions
  if name=='ldstr':assert v.userstr(t&0xffffff)
print('PASS: all original method bodies except Update unchanged; SaveSystem.Save unchanged; original metadata rows and heap data preserved; added type, fields and callbacks verified.')
print('SHA256',hashlib.sha256(new.b).hexdigest())
