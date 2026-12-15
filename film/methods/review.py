from story import HERE, OUT, KIT
from pathlib import Path
import json

def make():
    data=json.loads((KIT/'408-timeline.json').read_text())
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    html=(HERE/'review.html').read_text().replace('__DATA__',raw)
    (OUT/'index.html').write_text(html)
if __name__=='__main__':make()
