"""SHFS task routing capsule in code: CORE-1 -> Safety/Planner/Executer,
9 Layer-3 nodes, 81 named workers. Same routing everywhere."""
WORKERS={
 "S1":["Port Guard","Certificate Checker","Timestamp Checker","Hash Verifier","User Approval Checker","Unknown File Detector","Quarantine Router","Freeze Controller","Inbound Logger"],
 "S2":["Exit Port Guard","Permission Checker","Data Leak Detector","Destination Checker","Cube Release Guard","Export Hasher","Air-Gap Router","Block Controller","Outbound Logger"],
 "S3":["Tamper Detector","Active Protection Trigger","Vertex Shuffle Guard","DNA Vault Guard","Inter-Node Router","Worker Watcher","Policy Enforcer","Alert Sender","Safety Auditor"],
 "P1":["File Hasher","Cube Hasher","Vertex Planner","DNA Link Planner","Timestamp Planner","Tag Planner","Merkle Planner","Shuffle Planner","Hash Auditor"],
 "P2":["Storage Scanner","Layer Planner","Cube Finder","Non-Sequential Allocator","File Split Planner","Join Order Planner","Load Balancer","Recovery Planner","Allocation Auditor"],
 "P3":["Task Splitter","Priority Planner","Dependency Planner","Worker Assigner","Route Planner","Deadline Planner","Conflict Solver","Re-Plan Controller","Plan Auditor"],
 "E1":["Cube Allocator","Cube Writer","Cube Reader","Cube Locker","Cube Unlocker","Vertex Applier","Cube Mover","Cube Eraser","Cube Auditor"],
 "E2":["Cube Joiner","DNA Linker","File Assembler","Execute Controller","Process Watcher","Split Controller","Freeze Executer","Shuffle Executer","Execution Auditor"],
 "E3":["DNA Vault Builder","Core Sealer","Evidence Writer","Evidence Signer","Journal Writer","Air-Gap Sender","Recovery Executer","Brick Controller","Final Auditor"]}
def route(task):
    return {"core":"CORE-1","task":task,
      "path":["S1 Inbound Router","P3 Task Planner","P1 Hash Planner","P2 Allocation Planner",
              "E1 Cube Executer","E2 Join/Execute","S2 Outbound Router"],
      "workers_total":sum(len(v) for v in WORKERS.values())}
