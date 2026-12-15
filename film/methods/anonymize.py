"""Export metrics-only rows. All content/subject names are excluded from the video package."""
from evidence import *
from pathlib import Path
import shutil

def export():
    keys=[q['code'] for q in csv.DictReader((ROOT/'research/data/topics.tsv').open(encoding='utf-8-sig'), delimiter='\t')]
    tags={t:f'T{i:02}' for i,t in enumerate(sorted(keys),1)}
    chap={t:f'C{i:02}' for i,t in enumerate(sorted(set(k[:2] for k in keys)),1)}
    actions={t:f'A{i:02}' for i,t in enumerate(sorted(set(q['action'] for q in ROWS)),1)}
    groups={g:f'G{i:02}' for i,g in enumerate(['DS','CS','OS','NS','DL','CL','OL','NL'],1)}
    def code(t):return tags[t]
    tab('08-observations.csv',['year','item','stratum','first','second','topic','action'],[
        [q['year'],q['q'],groups[q['subject']+q['form']],code(q['first']),code(q['second']),code(q['main']),actions[q['action']]] for q in ROWS])
    tab('09-codes.csv',['topic','chapter','stratum_one','stratum_two'],[
        [code(t),chap[t[:2]],groups[t[0]+'S'],groups[t[0]+'L']] for t in sorted(keys)])
    tab('10-calibration-events.csv',['year','stratum','topic','occurred','history','mix','shrink','ridge'],[
        [row['year'],groups[row['group']],code(row['topic']),int(int(row['actual'])>0),row['full'],row['mix'],lookup[(row['year'],row['group'],row['topic'],'shrink4')],lookup[(row['year'],row['group'],row['topic'],'ridge')]]
        for lookup in [{(r['year'],r['group'],r['topic'],r['method']):r['score'] for r in source('extra_events') if r['repeat']=='1'}]
        for row in source('events')])
    shutil.copyfile(ROOT/'film/methods/templates/recompute.py',OUT/'evidence/recompute.py')
    print('Sequence A',groups[g],code(example),len(actions))
if __name__=='__main__':export()
