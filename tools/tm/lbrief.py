import sys,subprocess
# qisqa ro'yxat: faqat 1 javobli, to'g'ri eng uzun bo'lganlar: to'g'ri va eng uzun xato
out=subprocess.run([sys.executable,'tools/tm/longest.py',sys.argv[1],sys.argv[2]],capture_output=True,text=True).stdout.split('\n')
want=sys.argv[3] if len(sys.argv)>3 else '1'
i=0
while i<len(out):
    l=out[i]
    if l.startswith('['+want+']'):
        print(l[:90]); j=i+1; cs=[];ws=[]
        while j<len(out) and out[j].startswith('      '):
            s=out[j].strip(); (cs if s[0]=='+' else ws).append(s); j+=1
        for c in cs: print('   ',c)
        ws.sort(key=lambda s:-int(s.split()[1])); print('   ',ws[0]); i=j
    else: i+=1
