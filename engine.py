"""Groww SIP discovery engine. Rules only, no AI call per item.
Run: python3 engine.py [data/master.xlsx]
Writes: site/data.json and outputs/engine_labels.csv (ids and labels only, no review text)."""
import sys,re,json,os,pandas as pd
LABELS={"A":"Payment failed or rejected","B":"Skip, pause, reduce or cancel","C":"Money is tight","D":"Scared by losses","E":"Moving money elsewhere","G":"Does not understand how it works","S":"Support did not help","O":"About SIPs, no stop-or-continue issue","N":"Not about SIPs"}
NOISE=r'alcohol|beer|whisk|drink|drunk|vodka|coffee|\btea\b|recipe|charger|loading screen|\bgame\b|cocktail|soda|sip club|sips of|sip of|sipping|asterisk|voip|sip trunk|freepbx|softphone|\bpbx\b|opensips'
FIN=r'mutual fund|invest|\bnav\b|groww|zerodha|mandate|auto ?pay|xirr|\bfund|demat|folio|\bamc\b|bank|instal|\bmf\b|debit|payment|\bapp\b|ticket|skip|pause|cancel|return|scared|portfolio|redeem|market'
def relevant(t):
    return (bool(re.search(r'\bsips?\b',t,re.I)) or bool(re.search(r'(groww|grow\b).*(auto ?pay|mutual fund|mandate)|(auto ?pay|mutual fund|mandate).*(groww|grow\b)',t,re.I|re.S))) and bool(re.search(FIN,t,re.I)) and not re.search(NOISE,t,re.I)
R=[("A",r'fail|bounce|insufficient|declin|reject|multiple.*debit|debit.*multiple|deduct|penalt|295|not (getting )?(activat|added)'),
("S",r'no (response|reply|support)|not respond|ticket|customer (care|service|support)|(not|n.t) working|raised a'),
("B",r'skip|pause|reduce|cancel|stop|discontinu|band kar'),
("C",r'\bemi\b|job loss|lost (my )?job|salary|emergency|jarurat|tight'),
("D",r'\bloss|crash|scared|afraid|panic|negative return|market (fall|down)|minimal returns|not doing (so )?good'),
("G",r'how (to|do|can)|\?|\bkya\b|\bya ni\b|confus|not understand|where (is|can)|unclear|will (my )?sip|what happens|demat|folio|soa'),
("E",r'redeem|withdraw|switch|transfer|move (my )?money|new bank'),
("O",r'best|good|nice|easy|great|excellent|please add|add .* option|feature|better|love|simple')]

STAGES=[("Exit or aftermath",r'redeem|withdraw|refund|cancelled|closed|exited|\bexit'),
("Setup or first instalment",r'mandate|auto ?pay|registered|first instal|first sip|activat|set ?up|\bsoa\b|nach'),
("Wobble moment",r'skip|pause|stop|cancel|\bloss|emergency|\bemi\b|crash|\bfall|scared|panic|job'),
("Before starting",r'how to start|should i start|which fund|beginner|new investor|want to start|just turned|start (a )?sip'),
("Running for months",r'continu|since 20|\bmonths?\b|\byears?\b|running|every month|monthly|xirr')]
def stage(t):
    for n,p in STAGES:
        if re.search(p,t,re.I): return n
    return "Unclear"
CUES={"Income or job stability":r'\bjob|salary|income|stipend|unemploy|\bemi\b|laid off',
"Age or life stage":r"student|college|fresher|\b(i am|i'm|im|at|age) ?(1[89]|2\d|3\d)\b|just turned|retire|parents|marriage|baby",
"Who influenced them":r'youtube|video|friend|advisor|agent|\bca\b|reddit|influencer|colleague|father|uncle|relative|bank (rm|manager)',
"Source of money":r'allowance|bonus|savings|lump ?sum|stipend|pocket money|salary',
"Checks the app or returns":r'xirr|\bnav\b|check|daily|portfolio|returns?|statement|dashboard',
"Why they started":r'to learn|goal|long term|retirement|wealth|beginner|start (a )?sip|started',
"Outside the app when unsure":r'reddit|youtube|google|advisor|friend|ask|forum|\bca\b|customer care|email|amc'}
SEV={"A":5,"B":4,"C":4,"D":3,"E":2,"G":3,"S":4}
FIT={"A":5,"B":5,"C":4,"D":3,"E":2,"G":4,"S":4}

def label(t):
    if not relevant(t): return "N"
    for c,p in R:
        if re.search(p,t,re.I):
            if re.search(r'cancel|stop|skip|pause',t,re.I) and re.search(r'penalt|charge|what happens|kategi',t,re.I) and re.search(r'\?|\bya ni\b|kya',t,re.I): return "G"
            return c
    return "O"
if __name__=="__main__":
    SRC=sys.argv[1] if len(sys.argv)>1 else "data/master.xlsx"
    os.makedirs("outputs",exist_ok=True);os.makedirs("site",exist_ok=True)
    M=pd.read_excel(SRC,sheet_name="Master");M['text']=M.text.fillna("").astype(str)
    M=M[(M.dup_text.isna())&(M.chars>=40)].copy()
    M['label']=M.text.apply(label)
    M.loc[:,['master_id','platform','label']].to_csv("outputs/engine_labels.csv",index=False)
    S=M[M.label!="N"]
    summ={"n_master":int(len(pd.read_excel(SRC,sheet_name="Master"))),"n_after_dedupe":int(len(M)),"n_sip_related":int(len(S)),
     "by_label":{k:int((S.label==k).sum()) for k in LABELS if k!="N"},
     "by_platform":{p:{k:int(((S.platform==p)&(S.label==k)).sum()) for k in LABELS if k!="N"} for p in S.platform.unique()},
     "groww_n":int(S.text.str.contains(r'groww|grow\b',case=False).sum()),
     "groww_by_label":{k:int(((S.label==k)&S.text.str.contains(r'groww|grow\b',case=False)).sum()) for k in LABELS if k!="N"},
     "platform_n":{p:int((S.platform==p).sum()) for p in S.platform.unique()},"labels":LABELS}
    S=S.copy();S['stage']=S.text.apply(stage)
    summ["stages"]={k:int((S.stage==k).sum()) for k in [n for n,_ in STAGES]+["Unclear"]}
    summ["stage_groww"]={k:int(((S.stage==k)&S.text.str.contains(r'groww|grow\\b',case=False)).sum()) for k in [n for n,_ in STAGES]+["Unclear"]}
    summ["by_stage_label"]={k:{l:int(((S.stage==k)&(S.label==l)).sum()) for l in "ABCDEGSO"} for k in [n for n,_ in STAGES]}
    summ["cues"]={k:int(S.text.str.contains(p,case=False,regex=True).sum()) for k,p in CUES.items()}
    summ["cues_groww"]={k:int((S.text.str.contains(p,case=False,regex=True)&S.text.str.contains(r'groww|grow\\b',case=False)).sum()) for k,p in CUES.items()}
    prob=[k for k in "ABCDEGS"];mx=max(summ["by_label"][k] for k in prob) or 1
    summ["opps"]=sorted([{"k":k,"name":LABELS[k],"reach":summ["by_label"][k],"reach_groww":summ["groww_by_label"][k],"sev":SEV[k],"fit":FIT[k],"score":round(100*(0.4*summ["by_label"][k]/mx+0.35*SEV[k]/5+0.25*FIT[k]/5),1)} for k in prob],key=lambda x:-x["score"])
    summ["formula"]="score = 100 x (0.40 x reach / largest reach + 0.35 x severity / 5 + 0.25 x fit / 5)"
    json.dump(summ,open("site/data.json","w"),indent=1);print(json.dumps(summ["by_label"]),summ["n_sip_related"])
