import csv,glob,os,sys
done=[];todo=[];found=0;rows=0
for p in sorted(glob.glob('/home/user/new/leads/run/parts/part_*.tsv')):
    k=os.path.basename(p); o='/home/user/new/leads/run/web/'+k
    n=sum(1 for _ in open(p))-1
    ok=False
    if os.path.exists(o):
        r=list(csv.DictReader(open(o),delimiter='\t'))
        ok=len(r)>=n-1 and not any('NOT SEARCHED' in (x.get('note') or '').upper() or 'budget' in (x.get('note') or '').lower() or 'not searched' in (x.get('note') or '').lower() for x in r)
        if ok: found+=sum(1 for x in r if (x.get('website') or '').strip()); rows+=len(r)
    (done if ok else todo).append(k[5:8])
print('done',len(done),'todo',len(todo),'| shops',rows,'found',found)
print('next:',' '.join(todo[:int(sys.argv[1]) if len(sys.argv)>1 else 4]))
