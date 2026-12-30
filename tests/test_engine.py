import os,sys,tempfile
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","engine"))
from shfs_engine import SHFSEngine
d=tempfile.mkdtemp(); e=SHFSEngine(os.path.join(d,"vault"))
small=os.path.join(d,"a.txt"); open(small,"wb").write(b"hello shfs"*100)
big=os.path.join(d,"b.bin"); open(big,"wb").write(os.urandom(2*1024*1024+5))
assert e.admit(small,approved=False)["state"]=="FREEZE_QUARANTINE"
assert e.admit(small,approved=True,cert="owner")["ok"]
r=e.join("a.txt"); assert r["ok"] and r["data"]==b"hello shfs"*100
assert e.admit(big,approved=True,cert="owner")["cubes"]==3
assert e.join("b.bin")["ok"]
e.shuffle(); assert e.join("a.txt")["ok"]
assert e.join("unknown.exe")["state"]=="FREEZE"
ev=e.dna_vault(); assert ev["evidence_hash"]
print("PASS 7/7 staging engine")
from routing import WORKERS, route
assert sum(len(v) for v in WORKERS.values())==81
assert route("admit file")["workers_total"]==81
print("PASS routing 81 workers")
from dna import encode, decode
assert decode(encode(b"SHERIN evidence"))==b"SHERIN evidence"
print("PASS dna encode/decode, no cartridge")
from shfs_engine import allocation
assert allocation(1024)["slots"]==1
assert allocation(100*1024)["slots"]==2
assert allocation(1024,unknown=True)=={"cubes":1,"slots":16,"sharing":False}
assert allocation(2*1024*1024)["cubes"]==2
print("PASS sub-cube allocation v2.2")
from journal import Journal
j=Journal(os.path.join(d,"vault"))
assert j.log(None,"F-1001",None,"hashA","create","user")["ok"]
assert j.log("F-1001","F-1002","hashA","hashB","edit","user")["ok"]
assert not j.log("F-1002","F-1001","hashB","hashA","edit","trojan")["ok"]
assert j.verify()["match"]
print("PASS file ID history + internal air-gap log")
