from __future__ import annotations
import glob, json, math, os
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field, asdict
from collections import defaultdict

@dataclass
class TestStat:
    name: str
    runs: int = 0
    passes: int = 0
    failures: int = 0
    errors: int = 0
    skipped: int = 0
    flips: int = 0
    total_time: float = 0.0
    last_status: str = ""
    messages: list = field(default_factory=list)
    @property
    def fail_rate(self): return (self.failures+self.errors)/self.runs if self.runs else 0
    @property
    def flaky(self): return self.passes>0 and (self.failures+self.errors)>0
    @property
    def score(self):
        if not self.flaky: return 0.0
        # entropy-like: worst at 50% fail, scaled by flips and volume
        p=self.fail_rate; ent=-(p*math.log2(p)+(1-p)*math.log2(1-p)) if 0<p<1 else 0
        return round(ent*min(1,self.flips/3)*math.log2(self.runs+1),3)

def parse_junit(path):
    """Yield (test_id, status, duration, message) from one JUnit XML file."""
    tree=ET.parse(path); root=tree.getroot()
    for tc in root.iter("testcase"):
        name=f"{tc.get('classname','')}::{tc.get('name','')}".strip(":")
        dur=float(tc.get("time") or 0)
        status,msg="pass",""
        for child in tc:
            tag=child.tag.rsplit('}',1)[-1]
            if tag=="failure": status,msg="fail",(child.get("message") or child.text or "")[:300]
            elif tag=="error": status,msg="error",(child.get("message") or child.text or "")[:300]
            elif tag=="skipped": status="skip"
        yield name,status,dur,msg

def analyze(paths):
    stats={}
    files=[]
    for p in paths:
        matched=sorted(glob.glob(p,recursive=True)) if any(c in p for c in "*?[") else ([p] if os.path.isfile(p) else [])
        matched=[f for f in matched if os.path.isfile(f)]
        if not matched:
            raise FileNotFoundError(f"no report files matched: {p!r}")
        files.extend(matched)
    if not files:
        raise FileNotFoundError("no report files matched")
    for f in files:
        for name,status,dur,msg in parse_junit(f):
            s=stats.setdefault(name,TestStat(name))
            if s.last_status and status!="skip" and s.last_status!="skip" and status!=s.last_status:
                s.flips+=1
            s.last_status=status; s.runs+=1; s.total_time+=dur
            if status=="pass": s.passes+=1
            elif status=="fail": s.failures+=1
            elif status=="error": s.errors+=1
            else: s.skipped+=1
            if msg and msg not in s.messages and len(s.messages)<3: s.messages.append(msg)
    ranked=sorted(stats.values(),key=lambda s:(s.score,s.fail_rate),reverse=True)
    return files,ranked

def report(paths, ci_cost_per_min=0.08, engineer_per_hour=75, investigate_min=19):
    files,ranked=analyze(paths)
    flaky=[s for s in ranked if s.flaky]
    false_alarms=sum(s.failures+s.errors for s in flaky)
    rerun_min=sum(s.total_time for s in flaky)/60
    cost=round(rerun_min*ci_cost_per_min + false_alarms*investigate_min/60*engineer_per_hour,2)
    return {"files":len(files),"tests":len(ranked),"flaky":len(flaky),
      "false_alarms":false_alarms,"estimated_waste_usd":cost,
      "quarantine":[s.name for s in flaky if s.score>=0.5],
      "tests_detail":[{**asdict(s),"fail_rate":round(s.fail_rate,3),"flaky":s.flaky,"score":s.score} for s in ranked]}

def render_text(r):
    lines=[f"FlakeScope: {r['flaky']} flaky / {r['tests']} tests across {r['files']} run files",
           f"False alarms: {r['false_alarms']}  Estimated waste: ${r['estimated_waste_usd']:.2f}",""]
    for t in r["tests_detail"]:
        if t["flaky"]:
            lines.append(f"[{t['score']:.2f}] {t['name']}  pass={t['passes']} fail={t['failures']+t['errors']} flips={t['flips']} fail_rate={t['fail_rate']:.0%}")
            for m in t["messages"][:1]: lines.append(f"       {m[:120]}")
    if r["quarantine"]:
        lines+=["","Quarantine candidates (score>=0.50):"]+[f"  {q}" for q in r["quarantine"]]
    return "\n".join(lines)
