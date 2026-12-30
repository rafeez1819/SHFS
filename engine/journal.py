"""File ID history + internal logical air-gap log vault (staging)."""
import hashlib, json, os, time
class Journal:
    def __init__(self,vault):
        self.main=os.path.join(vault,"journal.jsonl")
        self.airgap=os.path.join(vault,"airgap-log-vault.jsonl")
        self.used_ids=set()
        if os.path.exists(self.main):
            for line in open(self.main):
                e=json.loads(line); self.used_ids.add(e["new_id"])
    def log(self,old_id,new_id,old_hash,new_hash,action,actor):
        if new_id in self.used_ids: return {"ok":False,"reason":"ID reuse blocked"}
        e={"old_id":old_id,"new_id":new_id,"old_hash":old_hash,"new_hash":new_hash,
           "timestamp":time.strftime("%Y-%m-%dT%H:%M:%S"),"action":action,"actor":actor}
        e["signature"]=hashlib.sha256(json.dumps(e,sort_keys=True).encode()).hexdigest()
        line=json.dumps(e)+"\n"
        open(self.main,"a").write(line); open(self.airgap,"a").write(line)
        self.used_ids.add(new_id); return {"ok":True,"entry":e}
    def verify(self):
        a=open(self.main).read() if os.path.exists(self.main) else ""
        b=open(self.airgap).read() if os.path.exists(self.airgap) else ""
        return {"match":a==b,"tamper_proven":a!=b}
