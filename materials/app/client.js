'use strict';
const $=x=>document.getElementById(x), D=JSON.parse($('source').textContent),
m=$('main'), qlist=D.questions, letters="ABCD", KEY='cs408.self.v1.f9a6995a';
const subjects={D:"数据结构",C:"计算机组成原理",O:"操作系统",N:"计算机网络"};
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function fresh(){return {phase:'new',current:1,choices:{},text:{},notes:{},flags:{},scores:{},start:0,stop:0,end:0,saved:{}}}
let s=fresh(),storage=true,view='test',pdf='',sourceName='',lastNav=0;
try{const r=JSON.parse(localStorage.getItem(KEY));if(r&&['new','active','done'].includes(r.phase)&&r.current>=1&&r.current<=47)s={...s,...r}}catch{storage=false}
function persist(){
 try{localStorage.setItem(KEY,JSON.stringify(s));storage=true}catch{storage=false}
 $('local').textContent=storage?'此浏览器自动保存　·　数据仅留在本机':'当前环境不允许本地保存　·　关闭前请导出记录';
}
function ask(title,p,label,cb){
 const d=$('confirm');if(d.open)d.close();
 $('confirmTitle').textContent=title;$('confirmText').textContent=p;$('ok').textContent=label;
 $('ok').onclick=()=>{d.close();cb()};$('cancel').onclick=()=>d.close();d.showModal();
}
function formatTime(n){const a=Math.ceil(Math.max(n,0)/1000);return [Math.floor(a/3600),Math.floor(a%3600/60),a%60].map(x=>String(x).padStart(2,'0')).join(':')}
function tick(){
 const clock=$('clock'),now=Date.now();
 if(s.phase==='active'&&s.stop&&now>=s.stop){
  if($('confirm').open)$('confirm').close();finish(true);return
 }
 clock.className='clock';
 if(s.phase==='active'){
  clock.classList.add('running');
  if(s.stop&&s.stop-now<=600000)clock.classList.add('alarm');
  clock.textContent=formatTime(s.stop?s.stop-now:now-s.start);
  clock.title=s.stop?'距交卷':'练习用时'
 }else{clock.textContent=s.phase==='done'?'已交卷':'离线自测';clock.title=''}
}
function start(timed){
 const now=Date.now(),keep=s.saved;s=fresh();s.saved=keep;
 s.phase='active';s.start=now;s.stop=timed?now+10800000:0;view='test';render();
}
function finish(auto=false){
 s.phase='done';s.end=auto?s.stop:Date.now();s.auto=auto;s.current=1;view='test';render();
}
function reset(){ask('重新练习这套试卷？','清除本次作答、评分及标记，保留真题收藏。可先导出记录。','清除本次作答',()=>{const keep=s.saved;s=fresh();s.saved=keep;view='test';render()})}
function wordAnswer(n){return Object.entries(s.text).some(([k,t])=>k.startsWith(n+'-')&&t.trim())}
function filled(n){return n<=40?!!s.choices[n]:wordAnswer(n)}
function counted(a,b,fn=filled){let c=0;for(let i=a;i<=b;i++)c+=Number(fn(i));return c}
function ok(n){return s.choices[n]===qlist[n-1].ans}
function next(n){s.current=Math.max(1,Math.min(47,n));view='test';render();if(s.phase==='done'&&innerWidth<725)document.querySelector('.qpane')?.scrollIntoView()}
function submit(){
 let mc=counted(1,40),large=counted(41,47)
 ask('确认交卷并查看解析？','单选已答 '+mc+'/40，大题已填写 '+large+'/7。纸上作答的大题可交卷后对照评分。提交后将锁定本次作答。','确认交卷',()=>finish(false));
}
function hasScores(q){return q.parts.every((v,i)=>s.scores[q.n+'-'+i]!=null)}
function scoreOf(q){return q.n<=40?(ok(q.n)?2:0):q.parts.reduce((a,b,i)=>a+(s.scores[q.n+'-'+i]??0),0)}
function summary(key=''){
 const selected=qlist.filter(q=>!key||q.tag[0]===key);
 const small=selected.filter(q=>q.n<=40),big=selected.filter(q=>q.n>40);
 const sum=a=>a.reduce((x,y)=>x+scoreOf(y),0);
 return {mc:sum(small),lg:sum(big),total:sum(selected),max:selected.reduce((x,q)=>x+(q.pts||2),0),
         reviewed:big.filter(hasScores).length,complete:big.every(hasScores)}
}
function report(){
 let score=summary();
 return '<div class="between"><div><div class="title-k">'+(s.auto?'限时结束自动交卷':'本次复盘')+'　用时 '+formatTime(s.end-s.start)+'</div>'+
 '<h2>单选 '+score.mc+' / 80　<span class="emph">'+(score.complete?'总分 '+score.total+' / 150':'大题已自评 '+score.reviewed+' / 7')+'</span></h2></div>'+
 '<div class="row"><button onclick="exportLog()">导出复盘</button><button onclick="reset()">重新练习</button></div></div>'+
 '<div class="statrow">'+Object.keys(subjects).map(k=>{let z=summary(k);return '<div><div class="small">'+subjects[k]+'</div><h3>'+(z.complete?z.total+' / '+z.max:'单选 '+z.mc+' 分')+'</h3></div>'}).join('')+'</div>'+
 '<div class="row">'+(score.mc<80?'<button onclick="wrongNext()">下一道错题</button><button onclick="jumpMistakes()">按错题查真题</button>':'')+
 (!score.complete?'<button class="primary" onclick="jumpLong()">自评下一道大题</button>':'<span class="emph">评分已完成</span>')+'</div>'+
 (!score.complete?'<div class="small topspace">大题逐问按 0.5 分为单位填写得分。未评完时不显示总分，纸上作答也可以自评。</div>':'')
}
function jumpLong(){let r=qlist.find(q=>q.n>40&&!hasScores(q));if(r)next(r.n)}
function wrongNext(){
 const a=qlist.slice(0,40).filter(q=>!ok(q.n));if(a.length)next((a.find(q=>q.n>s.current)||a[0]).n);
}
function setScore(n,i,t){
 const key=n+'-'+i;if(t==='')delete s.scores[key];else s.scores[key]=Number(t);
 persist();$('report').innerHTML=report();$('map').innerHTML=navCard();
}
function makeChoice(letter){
 if(s.phase!=='active'||s.current>40)return;
 if(s.choices[s.current]===letter)delete s.choices[s.current];else s.choices[s.current]=letter;
 persist();$('opts').innerHTML=options(qlist[s.current-1]);$('map').innerHTML=navCard()
}
function toggleFlag(){
 s.flags[s.current]=!s.flags[s.current];persist();$('flag').textContent=s.flags[s.current]?'取消标记':'标记此题';$('map').innerHTML=navCard();
}
function navCard(){
 const n=s.current,done=s.phase==='done';let a='';
 for(let i=1;i<=47;i++){
  if(i===1||i===41)a+='<div class="navlabel"><span>'+(i===1?'单项选择题':'综合应用题')+'</span><span>'+(i===1?counted(1,40)+' / 40':counted(41,47)+' / 7')+'</span></div><div class="qgrid">';
  let mark=done?(i<=40?(ok(i)?'filled':'wrong'):hasScores(qlist[i-1])?'filled':''):filled(i)?'filled':'';
  a+='<button data-n="'+i+'" aria-label="第 '+i+' 题'+(s.flags[i]?' 已标记':'')+'" aria-current="'+(n===i)+'" class="'+mark+(n===i?' cur':'')+(s.flags[i]?' flg':'')+'" onclick="next('+i+')">'+i+'</button>';
  if(i===40||i===47)a+='</div>'
 }
 return '<div class="between"><h3>答题卡</h3><button class="lite" onclick="window.scrollTo(0,0)">回页首</button></div>'+a+
 '<div class="small topspace">'+(done?'青色为答对或已自评，橙色为错答或未答。':'青色为已作答，圆点为已标记。大题可另用纸笔作答。')+'</div>'+
 (done?'<button class="primary" onclick="exportLog()">导出复盘</button>':'<button class="primary" id="submit" onclick="submit()">交卷并评分</button><div class="row end"><button class="lite" onclick="exportLog()">导出作答</button></div>');
}
function options(q){
 const marked=s.choices[q.n],done=s.phase==='done';
 return q.opts.map((text,i)=>{
  const z=letters[i],correct=done&&q.ans===z,wrong=done&&marked===z&&!correct;
  return '<button class="choice '+(correct||(!done&&marked===z)?'selected':'')+(wrong?' false':'')+'" aria-pressed="'+(marked===z)+'" '+(done?'disabled':'')+' onclick="makeChoice(\''+z+'\')"><b>'+z+'</b><span>'+text+'</span>'+(correct?'<span class="mark">正确</span>':wrong?'<span class="mark">误选</span>':'')+'</button>';
 }).join('')
}
function wrapTables(x){return x.replaceAll('<table','<div class="hscroll"><table').replaceAll('</table>','</table></div>')}
function remember(k,v){s.text[k]=v;persist();$('map').innerHTML=navCard()}
function longPart(q,done){
 return q.parts.map(([value,t],i)=>{
   const k=q.n+'-'+i,ans=s.text[k]||'';
   let score='<select aria-label="第 '+(i+1)+' 问得分" onchange="setScore('+q.n+','+i+',this.value)"><option value="">未自评</option>';
   for(let v=0;v<=value;v+=.5)score+='<option value="'+v+'"'+(s.scores[k]===v?' selected':'')+'>'+v+' 分</option>';
   score+='</select>';
   return '<div class="part"><div class="qtext"><b>（'+(i+1)+'）</b>'+wrapTables(t)+' <span class="small">（'+value+' 分）</span></div>'+
     (done?'<div class="response">'+(ans.trim()?esc(ans):'未填写电子答案，可对照纸上作答。')+'</div><div class="answerText"><h3>参考解答</h3>'+wrapTables(q.solutions[i])+'<div class="rubric"><b>评分依据　</b>'+q.rubrics[i]+'</div><div class="between topspace">本问得分 '+score+'</div></div>':
     '<textarea rows="'+(value>=6?10:3)+'" spellcheck="false" aria-label="第 '+(i+1)+' 问作答" placeholder="在此输入，或另用纸笔作答" oninput="remember(\''+k+'\',this.value)">'+esc(ans)+'</textarea>')+'</div>'
 }).join('');
}
function front(){
 const h=Object.keys(subjects).map((k,i)=>'<div class="between"><b>'+subjects[k]+'</b><span>'+[45,45,35,25][i]+' 分</span></div><div class="meter"><div style="width:'+([45,45,35,25][i]/45*100)+'%"></div></div>').join('');
 return '<section class="hero"><div class="left"><div class="title-k">2027 考研　／　原创预测卷</div><h1>计算机学科专业基础综合</h1><p>40 道单选，7 道综合应用题。交卷后自动批改单选，大题按小问对照自评。作答前请备好草稿纸。</p><div class="numbers"><div><b>180</b><span>分钟</span></div><div><b>150</b><span>总分</span></div><div><b>47</b><span>道题</span></div></div><div class="row"><button class="primary" id="timed" onclick="start(true)">开始限时模考</button><button id="free" onclick="start(false)">不限时练习</button></div><div class="small topspace">限时模式到时自动交卷，离开页面不暂停计时。不限时模式只记录用时。</div></div><div class="right"><h3>试卷分值</h3>'+h+'</div></section>'+
 '<section class="duo topspace"><div class="card intro"><h3>按错题追溯原卷</h3><p>查找 2009—2026 年 846 道题，按年份、科目、题型和章节筛选。可连接本机汇编，按 PDF 页码查看原图。</p><button class="lite topspace" onclick="go(\'bank\')">打开真题索引 →</button></div><div class="card intro"><h3>回测能说明什么？</h3><p>比较 12 次逐年预测，观察放宽到章或严格到具体操作时结果如何变化。这里只评主题覆盖，不能推算考生得分。</p><button class="lite topspace" onclick="go(\'stats\')">查看历史结果 →</button></div></section>'
}
function test(){
 if(s.phase==='new'){m.innerHTML=front();return}
 let n=s.current,q=qlist[n-1],done=s.phase==='done',point=q.pts||2;
 m.innerHTML=(done?'<div class="card" id="report" style="margin-bottom:20px">'+report()+'</div>':'')+
 '<div class="contain"><section class="card qpane"><div class="between qhead"><div class="row"><h2>第 '+n+' 题</h2><span class="pill gray">'+(n<=40?'单选':'综合')+'　'+point+' 分</span></div><div class="row"><button class="lite quiznav-mobile" onclick="$(\'map\').scrollIntoView()">答题卡</button><button id="flag" onclick="toggleFlag()">'+(s.flags[n]?'取消标记':'标记此题')+'</button></div></div>'+
 (done?'<div class="title-k">'+q.title+'</div>':'')+
 (n===44?'<details class="notice" style="margin-bottom:18px"><summary>查看第 43 题的共用程序与机器条件</summary><div class="qtext">'+wrapTables(qlist[42].stem)+'</div></details>':'')+
 '<div class="qtext">'+wrapTables(q.stem)+'</div>'+
 (n<=40?'<div class="choices" id="opts">'+options(q)+'</div>'+(done?'<div class="answerText"><h3>正确选项 '+q.ans+'　你的答案 '+(s.choices[n]||'未答')+'</h3>'+q.why+'</div>':''):longPart(q,done))+
 (done&&q.tip?'<div class="note">'+q.tip+'</div>':'')+
 (done?'<div class="between topspace"><span class="small">'+esc(D.topics[q.tag])+'</span><button class="lite" onclick="jumpBank(\''+q.tag+'\')">查看同主题真题</button></div>':'')+
 '<div class="qfoot between"><button onclick="next('+(n-1)+')" '+(n===1?'disabled':'')+'>上一题</button><span class="small">'+n+' / 47</span>'+(n<47?'<button class="primary" id="next" onclick="next('+(n+1)+')">下一题</button>':done?'<button class="primary" onclick="window.scrollTo(0,0)">查看成绩</button>':'<button class="primary" onclick="submit()">交卷</button>')+'</div></section><aside class="card navcard" id="map">'+navCard()+'</aside></div>';
}
const pageSize=18;
function defaultFilters(){return {term:'',year:'',subject:'',form:'',chapter:'',only:false,tag:'',wrong:false,page:0}}
let f=defaultFilters();
const fillOpts=(obj,v)=>Object.entries(obj).map(([a,b])=>'<option value="'+esc(a)+'" '+(v==a?'selected':'')+'>'+esc(b)+'</option>').join('');
function jumpBank(t){f=defaultFilters();f.tag=t;go('bank')}
function jumpMistakes(){f=defaultFilters();f.wrong=true;go('bank')}
function saveRef(id){s.saved[id]=!s.saved[id];persist();listBank()}
function filter(k,v){f[k]=v;f.page=0;if(k==='subject')f.chapter='';if(k==='subject'||k==='only')bank();else listBank()}
function resetFilter(){f=defaultFilters();bank()}
function openSource(file){
 if(!file)return;
 if(file.type!=='application/pdf'&&!file.name.toLowerCase().endsWith('.pdf')){$('pdflabel').textContent='请选择 PDF 文件。';return}
 if(pdf)URL.revokeObjectURL(pdf);pdf=URL.createObjectURL(file);sourceName=file.name;bank()
}
function unlink(){if(pdf)URL.revokeObjectURL(pdf);pdf='';sourceName='';bank()}
function bank(){
 const years=Array.from({length:18},(_,i)=>2026-i).map(y=>'<option value="'+y+'" '+(f.year==y?'selected':'')+'>'+y+'</option>').join('');
 let ch=Object.fromEntries(Object.entries(D.chapters).filter(([k])=>!f.subject||k[0]===f.subject));
 m.innerHTML='<div class="between"><div><div class="title-k">2009—2026　／　历年汇编</div><h2>真题索引</h2></div><div class="row">'+(s.phase==='done'?'<button onclick="jumpMistakes()">本卷错题相关</button>':'')+'<button class="'+(f.only?'primary':'')+'" onclick="filter(\'only\',!f.only)">'+(f.only?'查看全部':'只看收藏')+'</button></div></div>'+
 '<div class="card topspace"><div class="search"><label>关键词或题号<input id="term" value="'+esc(f.term)+'" placeholder="如 快表、2023-43、C33" oninput="filter(\'term\',this.value)"></label><label>招生年<select id="year" onchange="filter(\'year\',this.value)"><option value="">全部</option>'+years+'</select></label><label>科目<select id="subject" onchange="filter(\'subject\',this.value)"><option value="">全部</option>'+fillOpts(subjects,f.subject)+'</select></label><label>题型<select id="form" onchange="filter(\'form\',this.value)"><option value="">全部</option>'+fillOpts({S:'单项选择',L:'综合应用'},f.form)+'</select></label><label>主章<select id="chapter" onchange="filter(\'chapter\',this.value)"><option value="">全部</option>'+fillOpts(ch,f.chapter)+'</select></label></div>'+
 '<div class="between topspace"><div class="row">'+(f.tag?'<span class="pill">'+esc(f.tag+' '+D.topics[f.tag])+'</span>':'')+(f.wrong?'<span class="pill orange">错题与失分大题的主主题</span>':'')+'<button class="lite" onclick="resetFilter()">清除筛选</button></div><div class="row"><span class="small" id="pdflabel">'+(pdf?esc(sourceName):'可选择本机 204 页原汇编，文件不上传')+'</span><label class="btn" for="choosepdf">'+(pdf?'更换 PDF':'选择原 PDF')+'</label><input type="file" id="choosepdf" hidden accept="application/pdf" onchange="openSource(this.files[0])">'+(pdf?'<button class="lite" onclick="unlink()">断开</button>':'')+'</div></div></div>'+
 '<div class="small topspace">共 846 道题、374 个可辨的综合题分问或任务。按原汇编 PDF 从 1 起算页码。关键词搜索也会匹配副标签和分问。页码跳转取决于浏览器的 PDF 阅读器。</div><section id="records" aria-live="polite"></section>';
 listBank()
}
function listBank(){
 const missed=new Set(qlist.filter(q=>q.n<=40?!ok(q.n):(hasScores(q)&&scoreOf(q)<q.pts)).map(q=>q.tag));
 const terms=f.term.toLowerCase().trim().split(/\s+/).filter(Boolean);
 const a=D.items.filter(r=>(!f.year||r.year==f.year)&&(!f.subject||r.subject==f.subject)&&(!f.form||r.form==f.form)&&
  (!f.chapter||r.main.slice(0,2)===f.chapter)&&(!f.only||s.saved[r.id])&&(!f.tag||r.main===f.tag)&&(!f.wrong||missed.has(r.main))&&terms.every(t=>r.find.includes(t)));
 const count=Math.ceil(a.length/pageSize);
 f.page=Math.min(f.page,Math.max(0,count-1));
 const pager=()=>count>1?'<div class="pager"><button onclick="movePage(-1)" '+(f.page===0?'disabled':'')+'>上一页</button><span class="small">'+(f.page+1)+' / '+count+'</span><button onclick="movePage(1)" '+(f.page===count-1?'disabled':'')+'>下一页</button></div>':'';
 const cards=a.slice(f.page*pageSize,f.page*pageSize+pageSize).map(r=>{
  const url=pdf+'#page='+r.pdf_page;
  const pages=r.pdf_page+(r.end_page!=r.pdf_page?'～'+r.end_page:'');
  const desc=(r.tasks.length?'<ol>'+r.tasks.map(([k,w])=>'<li>'+esc(w)+' <span class="mini">'+k+'</span></li>').join('')+'</ol>':'')+
             '<div class="small">印刷页 '+r.printed_page+'　第一轮 '+r.first+'　第二轮 '+r.second+'　归类把握 '+r.confidence+'<br>'+
             '副主题　'+esc(r.secondary==='-'?'无':r.secondary.split(',').map(t=>t+' '+D.topics[t]).join('、'))+'</div>'+
             (r.reason?'<p class="small">裁定依据　'+esc(r.reason)+'</p>':'')+(r.issue?'<div class="note">'+esc(r.issue)+'</div>':'');
  return '<article class="entry"><div class="between"><div class="row"><b>'+r.year+' 年 · 第 '+r.q+' 题</b><span class="pill gray">'+subjects[r.subject]+'</span><span class="pill">'+(r.form==='S'?'单选':'综合')+'</span></div><button class="lite ref" onclick="saveRef(\''+r.id+'\')">'+(s.saved[r.id]?'取消收藏':'收藏')+'</button></div>'+
   '<h3>'+esc(r.focus)+'</h3><div class="between"><div class="meta">'+esc(r.main+'　'+D.topics[r.main]+'　／　'+r.action)+'</div>'+(pdf?'<a class="btn lite" target="_blank" rel="noopener noreferrer" href="'+esc(url)+'">打开 PDF 第 '+pages+' 页</a>':'<span class="small">PDF 第 '+pages+' 页</span>')+'</div><details><summary>'+(r.tasks.length?'查看 '+r.tasks.length+' 项任务及标注':'查看标注')+(r.issue?'　·　原卷备注':'')+'</summary>'+desc+'</details></article>'
 }).join('');
 $('records').innerHTML='<div class="between"><h3 id="nmatch">'+a.length+' 道匹配</h3><div class="small">按年份从新到旧</div></div>'+pager()+(a.length?'<div class="list">'+cards+'</div>':'<div class="empty">没有符合条件的题目。<button class="lite" onclick="resetFilter()">清除筛选</button></div>')+pager()
}
function movePage(n){f.page+=n;listBank();$('records').scrollIntoView({block:'start'});window.scrollBy(0,-86)}
D.items.forEach(r=>{
 r.id=r.year+'-'+r.q;
 r.find=[r.id,r.year+'-'+String(r.q).padStart(2,'0'),r.year+'年'+r.q+'题',r.focus,r.main,r.action,r.chapter,r.topic,
 r.secondary,...r.secondary.split(',').map(x=>D.topics[x]||''),...r.tasks.flat()].join(' ').toLowerCase()
});
let metric='fine';
const metricNames={fine:'同细主题',chapter:'同章',action:'同主题且同任务',L:'综合题同细主题',S:'单选同细主题'};
function stats(){
 m.innerHTML='<div class="between"><div><div class="title-k">2015—2026　／　逐年检验</div><h2>同一套预测，换个标准能差多少？</h2></div><label class="small">匹配口径　<select id="metric" onchange="metric=this.value;drawStats()">'+fillOpts(metricNames,metric)+'</select></label></div>'+
 '<p class="grey topspace">每次只用往年卷子。同科、同题型内按数量一对一抵扣，一题最多计一次。这里评价历史算法，不代表今年模拟题的实际成绩。</p><div id="analysis" class="stack topspace"></div>'+
 '<section class="card topspace"><h3>研究边界</h3><p class="small topspace">2009—2026 年共 18 卷，前 6 卷用于起步。2026 年为汇编注明的回忆整理版。两轮同源模型复标后，15 处分歧经逐题复核。码表利用了全期题面和所附大纲，因此这是回顾性检验。完整算法、原卷疑点、概率校准、专门的失败案例与分科建议见配套论文。</p></section>';
 drawStats()
}
function drawStats(){
 const max=metric==='L'?7:metric==='S'?40:47,ys=Array.from({length:12},(_,i)=>2015+i);
 const names={full:'全史频率',mix:'等权混合',last:'照用上年',decay:'四年半衰',recent:'近五年',conditional:'条件重现',avoid:'隔年回避',uniform:'均匀抽题'};
 const vs=Object.keys(names).map(k=>{const values=D.folds.filter(r=>r.method===k).map(r=>Number(r[metric])),avg=values.reduce((a,b)=>a+b,0)/values.length;return {key:k,name:names[k],values,avg}});
 let svg='<svg class="reportSvg" role="img" aria-label="逐年覆盖题数" viewBox="0 0 826 304"><title>各年覆盖题数</title>';
 const X=i=>47+67*i,Y=y=>254-207*y/max;
 for(const v of (max===7?[0,1,2,3,4,5,6,7]:max===40?[0,10,20,30,40]:[0,10,20,30,40,47])){
  const y=Y(v);
  svg+='<path d="M40 '+y+' H795" stroke="#d5e0e4"/><text fill="#476273" x="31" y="'+(y+5)+'" text-anchor="end" font-size="13">'+v+'</text>';
 }
 for(let i=0;i<12;i++)svg+='<text fill="#476273" x="'+X(i)+'" y="281" text-anchor="middle" font-size="13">'+ys[i]+'</text>';
 ['#163653','#008173','#ac4c20'].forEach((color,j)=>{
   let g=vs[j];svg+='<text font-weight="600" fill="'+color+'" x="'+(108+j*232)+'" y="20" font-size="14">'+g.name+'　'+g.avg.toFixed(2)+' 题</text>';
   svg+='<path d="'+g.values.map((v,i)=>(i?'L':'M')+X(i)+' '+Y(v)).join(' ')+'" fill="none" stroke="'+color+'" stroke-width="3" '+(j===2?'stroke-dasharray="6 4"':'')+'/>';
   g.values.forEach((v,i)=>svg+='<circle cx="'+X(i)+'" cy="'+Y(v)+'" r="'+(5-j)+'" stroke="white" fill="'+color+'"><title>'+ys[i]+' 年 '+g.name+' '+v+' 题</title></circle>')
 });
 const over='<div class="hscroll"><table class="gridTbl"><thead><tr><th>方法</th><th>均值</th><th>覆盖率</th>'+ys.map(y=>'<th>'+y+'</th>').join('')+'</tr></thead><tbody>'+vs.map(r=>'<tr><td>'+r.name+'</td><td><b>'+r.avg.toFixed(2)+'</b></td><td>'+(100*r.avg/max).toFixed(1)+'%</td>'+r.values.map(v=>'<td>'+(r.key==='uniform'?v.toFixed(2):v)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
 $('analysis').innerHTML='<div class="card"><h3>'+metricNames[metric]+'　每卷 '+max+' 个名额</h3><div class="hscroll topspace">'+svg+'</svg></div><p class="small">悬停查看各年数据。小屏可左右滑动，具体数值见表。</p></div><div class="card"><h3>八种方法逐年比较</h3>'+over+'<div class="small">均匀抽题使用层内有放回抽样的数学期望，可以是小数。其余方法统计实际匹配题数。</div></div>'
}
function exportLog(){
 const a=['2027 考研 408 复盘记录','用时 '+formatTime((s.end||Date.now())-s.start),''];
 const done=s.phase==='done',p=summary();
 if(done)a.push('单选 '+p.mc+'/80',p.complete?'总分 '+p.total+'/150':'大题已自评 '+p.reviewed+'/7','');
 for(const q of qlist){
   a.push('第 '+q.n+' 题'+(s.flags[q.n]?'　标记':'')+(done?'　'+q.title:''));
   if(q.n<=40)a.push('作答 '+(s.choices[q.n]||'未答')+(done?'　答案 '+q.ans+'　得分 '+scoreOf(q):''));
   else q.parts.forEach(([pt,t],i)=>{const k=q.n+'-'+i;a.push('第 '+(i+1)+' 问'+(done?'　'+(s.scores[k]??'未评')+'/'+pt:''),s.text[k]||'未填')});
   if(done)a.push('同主题参考　'+D.items.filter(r=>r.main===q.tag).slice(0,3).map(r=>r.id+' (PDF '+r.pdf_page+' 页)').join('、'));
   a.push('')
 }
 a.push('收藏的原题');for(const r of D.items)if(s.saved[r.id])a.push(r.id+' '+r.focus+' PDF '+r.pdf_page+' 页');
 const url=URL.createObjectURL(new Blob(['\ufeff'+a.join('\n')],{type:'text/plain;charset=utf-8'})),link=document.createElement('a');
 link.href=url;link.download='408-2027-'+(done?'复盘':'作答')+'.txt';document.body.appendChild(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);
}
function go(where){view=where;render()}
function render(){
 document.querySelectorAll('[data-nav]').forEach(b=>b.setAttribute('aria-current',String(b.dataset.nav===view)));
 if(view==='test')test();else if(view==='bank')bank();else stats();
 persist();window.scrollTo(0,0);tick()
}
document.querySelectorAll('[data-nav]').forEach(b=>b.onclick=()=>go(b.dataset.nav));
document.addEventListener('keydown',e=>{
 if(e.metaKey||e.ctrlKey||e.altKey||e.repeat||view!=='test'||s.phase==='new'||$('confirm').open||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;
 if(/^[a-dA-D]$/.test(e.key))makeChoice(e.key.toUpperCase());
 if(e.key==='ArrowRight'&&s.current<47)next(s.current+1);
 if(e.key==='ArrowLeft'&&s.current>1)next(s.current-1);
});
document.addEventListener('visibilitychange',tick);window.addEventListener('pageshow',tick);
render();setInterval(tick,1000)
