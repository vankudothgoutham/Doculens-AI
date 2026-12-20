"""Summarize the recorded evaluation without making API requests."""
import csv
import json
import math
from pathlib import Path
from statistics import mean, median

root=Path(__file__).resolve().parents[1]
with (root/"evaluation/live_evaluation.csv").open(encoding="utf-8",newline="") as f:
    rows=list(csv.DictReader(f))
# Token counts transcribed from the successful request logs for this run.
usage={
1:(4355,87),2:(4354,81),3:(4355,89),4:(4354,82),5:(4355,79),6:(4356,79),
7:(4356,93),8:(4356,86),9:(4355,213),10:(4355,347),11:(4354,98),12:(4354,171),
13:(4358,259),14:(4355,160),15:(4354,90),16:(4357,144),17:(4355,84),
19:(4355,83),20:(4353,75),22:(4355,89),23:(4360,230),24:(4355,57),25:(4355,45)}
with (root/"evaluation/usage_snapshot.csv").open("w",encoding="utf-8",newline="") as f:
    w=csv.writer(f);w.writerow(["Test ID","Input tokens","Candidate output tokens"])
    for n,(i,o) in usage.items(): w.writerow([n,i,o])
inputs=sum(v[0] for v in usage.values())
outputs=sum(v[1] for v in usage.values())
times=sorted(float(r["Latency"]) for r in rows if r["Actual answer"])
visual=[]
for r in rows:
    evidence=json.loads(r["Supporting evidence"] or "[]")
    if any(e.get("evidence_type") in ("chart","image","diagram") for e in evidence):
        visual.append(r["Test ID"])
print("Input tokens",inputs,"candidate output tokens",outputs)
print("Mean ms",round(mean(times),1),"median ms",median(times),"p95 ms",times[math.ceil(.95*len(times))-1])
print("Illustrative standard paid-tier subtotal USD",round((inputs*.30+outputs*2.50)/1e6,6))
print("Visual evidence labels on IDs",",".join(visual))
