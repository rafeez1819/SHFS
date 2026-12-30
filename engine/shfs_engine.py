"""SHFS staging engine v0.1 - user-space proof, NOT kernel authority.
Implements capsules: 1MB cubes, 16 hidden non-sequential vertex values
(engine-only), hash+timestamp+tag identity, freeze/quarantine, shuffle,
DNA vault evidence, task routing names. Owner never blocked in design;
this staging build only operates on its own vault directory.
"""
import hashlib, json, os, secrets, time, platform

CUBE = 1024*1024
class SHFSEngine:
    def __init__(self, vault):
        self.vault=vault; os.makedirs(vault,exist_ok=True)
        self.meta_path=os.path.join(vault,"engine-meta.json")
        self.meta=json.load(open(self.meta_path)) if os.path.exists(self.meta_path) else {"files":{},"epoch":0,"seed":secrets.token_hex(32)}
        self._save()
    def _save(self): json.dump(self.meta,open(self.meta_path,"w"),indent=1)
    def _vertex(self,cube_id):
        # deterministic from engine seed+epoch, non-sequential, engine-only
        out=[]
        for i in range(16):
            h=hashlib.sha256(f"{self.meta['seed']}:{self.meta['epoch']}:{cube_id}:{i}".encode()).hexdigest()
            out.append(int(h[:8],16)%100000)
        return out
    def admit(self,path,approved=True,cert=None):
        t0=time.time(); data=open(path,"rb").read()
        fh=hashlib.sha256(data).hexdigest(); name=os.path.basename(path)
        if not approved or not cert:
            q=os.path.join(self.vault,"quarantine"); os.makedirs(q,exist_ok=True)
            open(os.path.join(q,name+".frozen"),"wb").write(data)
            return {"ok":False,"state":"FREEZE_QUARANTINE","file":name,"hash":fh}
        cubes=[]
        for i in range(0,max(len(data),1),CUBE):
            chunk=data[i:i+CUBE]; cid=f"{fh[:12]}-{i//CUBE}"
            open(os.path.join(self.vault,cid+".cube"),"wb").write(chunk)
            cubes.append({"cube":cid,"size":len(chunk),"vertex":self._vertex(cid),
                          "hash":hashlib.sha256(chunk).hexdigest()})
        rec={"hash":fh,"timestamp":time.strftime("%Y-%m-%dT%H:%M:%S"),
             "tag":cert,"size":len(data),"cubes":cubes}
        self.meta["files"][name]=rec; self._save()
        return {"ok":True,"file":name,"cubes":len(cubes),"hash":fh,
                "time_sec":round(time.time()-t0,4),"cpu_sec":round(time.process_time(),4),
                "confidence":0.9,"processor":platform.processor() or platform.machine()}
    def join(self,name):
        rec=self.meta["files"].get(name)
        if not rec: return {"ok":False,"state":"FREEZE","reason":"unknown file"}
        parts=[]
        for c in rec["cubes"]:
            if c["vertex"]!=self._vertex(c["cube"]):
                return {"ok":False,"state":"FREEZE","reason":"vertex mismatch after shuffle"}
            data=open(os.path.join(self.vault,c["cube"]+".cube"),"rb").read()
            if hashlib.sha256(data).hexdigest()!=c["hash"]:
                return {"ok":False,"state":"FREEZE","reason":"cube hash mismatch"}
            parts.append(data)
        data=b"".join(parts)
        return {"ok":hashlib.sha256(data).hexdigest()==rec["hash"],"size":len(data),"data":data}
    def shuffle(self):
        self.meta["epoch"]+=1
        for rec in self.meta["files"].values():
            for c in rec["cubes"]: c["vertex"]=self._vertex(c["cube"])
        self._save(); return {"ok":True,"epoch":self.meta["epoch"]}
    def dna_vault(self):
        ev={"time":time.strftime("%Y-%m-%dT%H:%M:%S"),"epoch":self.meta["epoch"],
            "files":{k:v["hash"] for k,v in self.meta["files"].items()}}
        ev["evidence_hash"]=hashlib.sha256(json.dumps(ev,sort_keys=True).encode()).hexdigest()
        json.dump(ev,open(os.path.join(self.vault,"dna-vault-evidence.json"),"w"),indent=1)
        return ev

CUBE_SIZE=1024*1024; SUBCUBE_COUNT=16; SUBCUBE_SIZE=64*1024
assert SUBCUBE_COUNT*SUBCUBE_SIZE==CUBE_SIZE
def allocation(size, unknown=False):
    if unknown: return {"cubes":1,"slots":16,"sharing":False}
    if size<=CUBE_SIZE:
        slots=max(1,(size+SUBCUBE_SIZE-1)//SUBCUBE_SIZE)
        return {"cubes":1,"slots":slots,"sharing":True}
    return {"cubes":(size+CUBE_SIZE-1)//CUBE_SIZE,"slots":16,"sharing":False}
