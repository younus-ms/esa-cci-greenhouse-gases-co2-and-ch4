import json
import os
import anat

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

facts = json.load(open(os.path.join(DATA, "facts.json")))
anat.GLOB = facts["global"]
anat.REGIONS = facts["regions"]
anat.REL = facts["rel"]
anat.QUAL = facts["quality"]
anat.MONTHS = facts["meta"]["months"]

import sec_egypt
import sec_arab
import sec_global
import sec_world
import sec_quality

b = anat.Builder()
sec_egypt.build(b)
sec_arab.build(b)
sec_global.build(b)
sec_world.build(b)
sec_quality.build(b)

out = os.path.join(DATA, "analyses.json")
json.dump(b.items, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
secs = {}
for it in b.items:
    secs.setdefault((it["sec"], it["sec_en"]), 0)
    secs[(it["sec"], it["sec_en"])] += 1
print("total analyses:", len(b.items))
for k, v in secs.items():
    print(" ", k, v)
print("bytes:", os.path.getsize(out))
