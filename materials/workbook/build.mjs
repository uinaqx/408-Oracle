/**
 * Recreate the 408 workbook from the repository. Run from the project root:
 *   pwd -P
 *   "$CODEX_PRIMARY_RUNTIME_NODE" materials/workbook/build.mjs
 * All dependencies and rendered previews stay outside the source tree.
 * No external network service is required.
 */
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
import assert from 'node:assert/strict';

const source = await fs.realpath(fileURLToPath(import.meta.url));
const root = path.resolve(path.dirname(source), '../..');
const outputDir = path.join(root, 'outputs', '408-2027');
if (!process.argv.includes('--stage')) {
  const node = process.env.CODEX_PRIMARY_RUNTIME_NODE;
  const deps = process.env.CODEX_PRIMARY_RUNTIME_NODE_MODULES;
  assert(node && deps, 'Run with the Codex primary Node runtime and @oai/artifact-tool.');
  const tmp = await fs.mkdtemp(path.join(os.tmpdir(), '408-oracle-workbook.'));
  await fs.symlink(deps, path.join(tmp, 'node_modules'), 'dir');
  await fs.symlink(source, path.join(tmp, 'build.mjs'), 'file');
  const child = spawnSync(node, ['--preserve-symlinks-main', 'build.mjs', '--stage'],
    {cwd:tmp, stdio:'inherit'});
  if (child.error) throw child.error;
  process.exit(child.status ?? 1);
}
const {Workbook, SpreadsheetFile} = await import('@oai/artifact-tool');
const diag = process.cwd();
console.log('Preview and audit directory', diag);

const subjects = {D:'数据结构', C:'计算机组成原理', O:'操作系统', N:'计算机网络'};
const forms = {S:'单选', L:'综合'};
const history = Array.from({length:18}, (_,i)=>2009+i);
const methods = [
  ['full','全史频率'], ['recent','近五年'], ['decay','四年半衰'], ['conditional','条件重现'],
  ['mix','等权混合'], ['avoid','隔年回避'], ['last','照用上年'], ['uniform','均匀抽题']
];
async function records(name, expectedCount) {
  const raw = (await fs.readFile(path.join(root, 'research', name), 'utf8')).replace(/^\uFEFF/,'');
  // topics.tsv has no quoting rules, embedded line breaks or tabs in fields.
  const data = name.endsWith('.tsv') ? raw.trimEnd().split(/\r?\n/).map(s=>s.split('\t'))
    : (await Workbook.fromCSV(raw, {sheetName:'Data'})).worksheets.getItemAt(0).getUsedRange().values;
  const [header, ...body] = data;
  assert.equal(body.length, expectedCount, name);
  return body.map(r => {
    assert.equal(r.length,header.length);
    return Object.fromEntries(header.map((h,i)=>[h, r[i]??'']));
  });
}
const items = await records('data/items.csv',846);
const tasks = await records('data/tasks.csv',374);
const codes = await records('data/topics.tsv',90);
const forecast = await records('results/paper2027.csv',47);
const disputes = await records('results/decisions.csv',15);
const runs = await records('results/replication.csv',12);
const key = r=>r.year+'.'+r.q;
const n = v=>{assert(v!=='' && v!=null && Number.isFinite(Number(v)),String(v)); return Number(v);};
const total = arr=>arr.reduce((a,b)=>a+b,0);
const byItem = new Map(items.map(r=>[key(r),r]));
const byCode = new Map(codes.map(r=>[r.code,r]));
assert.equal(byItem.size,items.length);
assert.equal(byCode.size,90);
assert.equal(new Set(codes.map(c=>c.code.slice(0,2))).size,24);
assert.equal(new Set(tasks.map(r=>key(r)+'.'+r.part)).size,tasks.length);
assert.equal(new Set(tasks.map(key)).size,125);
assert.equal(new Set(disputes.map(key)).size,15);
assert.equal(items.filter(r=>r.first!==r.second).length,15);
assert.equal(items.filter(r=>!r.points).length,10);
assert.deepEqual(runs.map(r=>n(r.year)),history.slice(6));
assert.equal(total(forecast.map(r=>n(r.points))),150);
assert.deepEqual(forecast.map(r=>n(r.q)),Array.from({length:47},(_,i)=>i+1));
for (const year of history) for (let q=1;q<=47;q++) {
  const r=byItem.get(year+'.'+q);
  assert(r && r.form===(q<=40?'S':'L') && r.subject_zh===subjects[r.subject]);
  assert.equal(r.topic,byCode.get(r.main).topic);
  assert(n(r.end_page)>=n(r.pdf_page));
}
for (const r of forecast) {
  const matches=items.filter(a=>a.main===r.topic && a.form===r.group[1]);
  assert.equal(r.anchors,matches.map(key).join(' '));
  assert.equal(r.definition,byCode.get(r.topic).topic);
  assert.equal(new Set(matches.map(a=>a.year)).size,n(r.years));
  assert.equal(new Set(matches.filter(a=>n(a.year)>=2022).map(a=>a.year)).size,n(r.recent));
}
for (const r of disputes) {
  const a=byItem.get(key(r));
  assert(a && a.first===r.first && a.second===r.second && a.main===r.main && a.first!==a.second);
}
const book=Workbook.create();
const names=['年度回测','2027成卷','主题统计','逐题索引','综合分问','复标分歧'];
const [summary,paper,topics,index,questions,decisions]=names.map(name=>book.worksheets.add(name));
const C={navy:'#153348',ink:'#192F40',slate:'#456074',line:'#AEC2CD',teal:'#006A60',
         blue:'#24567B',pale:'#E6F0F4',mint:'#DEF1EE',amber:'#966019',paper:'#FFFFFF'};
const font='Noto Sans CJK SC';
const baseFont={name:font,size:10,color:C.ink};
const number='#,##0';
const yearNumber='0';
const decimal='0.00';
const percent='0.0%';
const col=i=>String.fromCharCode(65+i); // All current sheets use at most 26 columns.
const range=(s,k)=>s.getRange(k);
function body(s,addr,align='left') {
  range(s,addr).format={font:baseFont,horizontalAlignment:align,verticalAlignment:'center',wrapText:false};
}
function rowHeight(s,r,h){range(s,'A'+r).format.rowHeightPx=h;}
function textAt(s,key,value,style={}) {
  const t=range(s,key);
  t.values=[[value]];
  t.format={font:{...baseFont,...style},horizontalAlignment:'left',verticalAlignment:'center',wrapText:false};
}
function title(s,extent,titleLine,scope,note) {
  s.showGridLines=false;
  const last=col(extent-1);
  rowHeight(s,1,11);
  rowHeight(s,2,38);
  textAt(s,'A2',titleLine,{size:15,bold:true,color:C.navy});
  range(s,'A2:'+last+'2').format.borders={bottom:{style:'thin',color:C.teal}};
  rowHeight(s,3,27);
  textAt(s,'A3',scope,{color:C.slate,italic:true});
  rowHeight(s,4,27);
  textAt(s,'A4',note,{color:C.slate});
}
function header(s,addr) {
  const r=range(s,addr);
  r.format={font:{...baseFont,color:C.paper,bold:true},fill:C.navy,
    horizontalAlignment:'center',verticalAlignment:'center',wrapText:false};
  r.format.borders={insideVertical:{style:'thin',color:C.paper}};
}
function widths(s,ws) {ws.forEach((size,i)=>{range(s,col(i)+'1').format.columnWidthPx=size;});}
function numCol(s,c,start,end,format=number) {
  const r=range(s,c+start+':'+c+end);
  r.setNumberFormat(format);
  r.format.horizontalAlignment='right';
}
function table(s,name,head,rows,ws,nums={},idCols=2) {
  assert.equal(head.length,ws.length);
  assert(rows.every(r=>r.length===head.length),name+' has a row of incorrect length');
  const lastCol=col(head.length-1);
  const end=5+rows.length;
  widths(s,ws);
  range(s,'A5:'+lastCol+end).values=[head,...rows];
  const t=s.tables.add('A5:'+lastCol+end,true,name);
  t.style='TableStyleLight1';
  t.showFilterButton=true;
  t.showTotals=false;
  rowHeight(s,5,32);
  body(s,'A6:'+lastCol+end);
  range(s,'A6:'+lastCol+end).format.rowHeightPx=28;
  header(s,'A5:'+lastCol+'5');
  // Keep a digit's width at the right margin so IDs stay distinct from labels.
  for (const [letter,fmt] of Object.entries(nums)) numCol(s,letter,6,end,fmt+'_0');
  s.freezePanes.freezeRows(5);
  if(idCols) s.freezePanes.freezeColumns(idCols);
  return end;
}
function accent(s,addr,fill=C.pale,ink=C.navy) {
  const z=range(s,addr);z.format.fill=fill;
  z.format.font={...baseFont,color:ink,bold:true};
}
function rule(s,addr) {
  range(s,addr).format.borders={top:{style:'thin',color:C.line}};
}
const formText=r=>forms[r.form];
const yearRange="'逐题索引'!$A$6:$A$851";
const subjectRange="'逐题索引'!$C$6:$C$851";
const typeRange="'逐题索引'!$D$6:$D$851";
const topicRange="'逐题索引'!$E$6:$E$851";

title(index,12,'真题逐题索引　2009 至 2026 年',
  '来源为仓库 all-cs408-questions.pdf 和 items.csv，起页与末页按 PDF 物理页计。汇编注明 2026 年为回忆整理版。',
  '主码参与回测，副码便于查阅。置信度指初次归类的清晰程度。分值缺失留空，2021 年综合题按原卷保留 68 分。');
table(index,'ExamItems',
  ['年份','题号','科目','题型','主码','考查内容','动作','起页','末页','副码一','副码二','主码主题','章节','置信度',
   '分值','分值来源','初标','复标','组内序号','科目码','题型码','卷面页','纵坐标 (pt)'],
  items.map(r=>{
    const extra=r.secondary==='-'?[]:r.secondary.split(',');
    assert(extra.length<=2 && extra.every(k=>byCode.has(k)));
    return [n(r.year),n(r.q),r.subject_zh,formText(r),r.main,r.focus,r.action,n(r.pdf_page),n(r.end_page),
      extra[0]??null,extra[1]??null,r.topic,r.chapter,r.confidence,r.points?n(r.points):null,r.origin,
      r.first,r.second,n(r.position),r.subject,r.form,n(r.printed_page),n(r.y_pt)];
  }),[85,73,148,78,76,492,74,76,76,91,91,307,168,92,76,115,78,78,110,91,91,97,132],
  {A:yearNumber,B:number,H:number,I:number,O:number,S:number,V:number,W:decimal});
accent(index,'E6:E851',C.mint,C.teal);
range(index,'N6:N851').conditionalFormats.add('containsText',{text:'低',format:{fill:'#FCEBDD',font:{color:'#924415',bold:true}}});

title(questions,10,'综合题分问　任务与考法',
  '来源为 tasks.csv，按年份和原题号关联逐题索引。起页和末页对应整道题的 PDF 物理页。',
  '分问序按可读的原题小问或解题任务编排，共涉及 125 道综合题。2009 年第 47 题缺设问，未拆分。');
table(questions,'LongTasks',
  ['年份','题号','分问序','原题科目','主码','分问码','具体任务','分问主题','分问科目','起页','末页','分问章节'],
  tasks.map(r=>{
    const a=byItem.get(key(r)), label=byCode.get(r.tag);
    assert.equal(r.topic,label.topic);
    return [n(r.year),n(r.q),n(r.part),a.subject_zh,a.main,r.tag,r.skill,r.topic,subjects[r.tag[0]],n(a.pdf_page),n(a.end_page),label.chapter_name];
  }),[84,71,92,148,76,92,565,307,148,76,76,168],{A:yearNumber,B:number,C:number,J:number,K:number},3);
accent(questions,'F6:F379',C.mint,C.teal);

title(decisions,9,'主码分歧与裁定依据',
  '来源为 decisions.csv 与逐题索引。初标和复标由同一模型的不同实例分别完成，比较每题的三位主码。',
  '下表仅列两次主码不同的题。每科的一致率按该科两次同码的题数除以该科全部题数计算。');
table(decisions,'Adjudications',
  ['科目','年份','题号','初标','复标','裁定','裁定主题','取舍依据','题型','起页','末页'],
  disputes.map(r=>{
    const a=byItem.get(key(r));
    return [a.subject_zh,n(r.year),n(r.q),r.first,r.second,r.main,a.topic,r.reason,formText(a),n(a.pdf_page),n(a.end_page)];
  }),[148,86,80,90,91,82,307,524,77,76,76],{B:yearNumber,C:number,J:number,K:number});
accent(decisions,'F6:F20',C.mint,C.teal);
range(decisions,'G6:H20').format.wrapText=true;
range(decisions,'A6:K20').format.rowHeightPx=49;
rowHeight(decisions,21,15);rowHeight(decisions,22,30);
textAt(decisions,'A22','分科主码一致率',{size:12,bold:true,color:C.navy});
range(decisions,'A23:E23').values=[['科目','题数','分歧数','相同数','一致率']];
header(decisions,'A23:E23');rowHeight(decisions,23,29);
body(decisions,'A24:E28');
range(decisions,'A24:E28').format.rowHeightPx=28;
range(decisions,'A24:A28').values=[...Object.values(subjects).map(x=>[x]),['合计']];
range(decisions,'B24:D27').formulas=Object.keys(subjects).map((_,i)=>{
  const k=i+24;
  return ['=COUNTIFS('+subjectRange+',$A'+k+')','=COUNTIFS($A$6:$A$20,$A'+k+')','=B'+k+'-C'+k];
});
range(decisions,'B28:D28').formulas=[['=SUM(B24:B27)','=SUM(C24:C27)','=SUM(D24:D27)']];
range(decisions,'E24:E28').formulas=Array.from({length:5},(_,i)=>['=IF(B'+(24+i)+'>0,D'+(24+i)+'/B'+(24+i)+',"无记录")']);
for(const ch of 'BCD') numCol(decisions,ch,24,28);
numCol(decisions,'E',24,28,'0.00%');accent(decisions,'A28:E28',C.pale);rule(decisions,'A28:E28');

title(topics,10,'主题统计　按题型查阅历年分布',
  '根据 topics.tsv 的 90 个细分主题和 24 个章节编制。每个主题按单选、综合分列两行，合计 180 个组合。',
  '年度列为主码出现题数，右移可查 2009 至 2026 年。全期年数和近五年数各按有无出现计年，近五年为 2022 至 2026 年。');
const pairs=codes.flatMap(c=>['S','L'].map(f=>({code:c.code,f,topic:c.topic,chapter:c.chapter_name})));
table(topics,'TopicByYear',
  ['主码','题型','细分主题','科目','章节','历年题数','全期年数','近五年数',...history.map(String)],
  pairs.map(t=>[t.code,forms[t.f],t.topic,subjects[t.code[0]],t.chapter,...Array(21).fill(null)]),
  [82,80,307,148,168,112,110,112,...history.map(()=>80)],{},2);
range(topics,'F6:Z185').format.horizontalAlignment='right';
range(topics,'F6:Z185').setNumberFormat('0');
accent(topics,'A6:A185',C.mint,C.teal);
accent(topics,'F6:H185',C.pale,C.blue);
range(topics,'I6:Z185').conditionalFormats.add('cellIs',{operator:'greaterThan',formula:0,
  format:{fill:'#DDF1EC',font:{bold:true,color:'#075D57'}}});
console.time('Topic matrix');
range(topics,'I6:Z185').formulas=pairs.map((_,i)=>history.map((_,j)=>
  '=COUNTIFS('+yearRange+',VALUE('+col(8+j)+'$5),'+topicRange+',$A'+(i+6)+','+typeRange+',$B'+(i+6)+')'));
range(topics,'F6:H185').formulas=pairs.map((_,i)=>{
  const row=i+6;
  return ['=SUM(I'+row+':Z'+row+')','=COUNTIFS(I'+row+':Z'+row+',">0")','=COUNTIFS(V'+row+':Z'+row+',">0")'];
});
console.timeEnd('Topic matrix');

paper.tabColor=C.teal;
title(paper,9,'2027 成卷　题目与历史依据',
  '来源为 paper2027.csv。成卷包含人工取舍，历史题号按“年份.题号”列出。全期为 2009 至 2026 年，近五年为 2022 至 2026 年。',
  '两种评分均估计同科同题型的主码至少出现一次，取值 0 至 1。收缩评分把历年频率向同组平均值调整，后者权重相当于四年。');
table(paper,'Paper2027',
  ['题号','科目','题型','分值','设问重点','动作','主码','细分主题','全期年数','近五年数','混合评分','收缩评分','历史题号（年份.题号）','组内序号','组别','考试年度'],
  forecast.map(r=>[n(r.q),subjects[r.group[0]],forms[r.group[1]],n(r.points),r.focus,r.task,r.topic,r.definition,
    null,null,n(r.mix),n(r.shrink4),r.anchors,n(r.position),r.group,n(r.year)]),
  [76,148,78,78,296,73,75,307,112,112,112,112,668,112,74,113],
  {A:number,D:number,I:number,J:number,K:'0.000',L:'0.000',N:number,P:yearNumber},1);
range(paper,'M6:M52').format.wrapText=true;
range(paper,'M6:M52').setNumberFormat('@');
range(paper,'M6:M52').format.font={...baseFont,color:C.slate};
// An equal row height keeps the longest reference list readable after sorting.
range(paper,'A6:P52').format.rowHeightPx=70;
accent(paper,'G6:G52',C.mint,C.teal);
accent(paper,'I6:J52',C.pale,C.blue);
range(paper,'I6:J52').formulas=forecast.map((_,i)=>{
  const keys="'主题统计'!$A$6:$A$185,$G"+(i+6)+",'主题统计'!$B$6:$B$185,$C"+(i+6);
  return ['G','H'].map(letter=>"=IF(COUNTIFS("+keys+")=1,SUMIFS('主题统计'!$"+letter+"$6:$"+letter+"$185,"+keys+"),\"核对主码\")");
});

summary.tabColor=C.navy;
widths(summary,[125,104,119,119,119,119,119,119,119,126]);
title(summary,10,'考研 408　历年主题匹配回测',
  '2015 至 2026 年逐年检验，每次只用此前的真题预测当年。2027 成卷含人工选题，其实际表现需另行检验。',
  '同科、同题型且主码相同才匹配。每码取预测与实际题数的较小值后求和，不要求题号一致。匹配比例以试题总数为分母。');
rowHeight(summary,5,9);
range(summary,'A6:J6').values=[['回测年份','试题总数',...methods.map(m=>m[1])]];
header(summary,'A6:J6');rowHeight(summary,6,34);
body(summary,'A7:J21','right');range(summary,'A7:J21').format.rowHeightPx=28;
range(summary,'A7:A18').values=runs.map(r=>[n(r.year)]);
range(summary,'B7:B18').formulas=runs.map((_,i)=>['=COUNTIFS('+yearRange+',$A'+(i+7)+')']);
range(summary,'C7:J18').values=runs.map(r=>methods.map(([k])=>n(r[k])));
for(const row of [8,10,12,14,16,18]) range(summary,'A'+row+':J'+row).format.fill='#F2F6F8';
accent(summary,'C7:C18',C.mint,C.teal);
range(summary,'A7:A18').format.font={...baseFont,bold:true,color:C.navy};
range(summary,'A7:A18').setNumberFormat('0');
range(summary,'B7:I19').setNumberFormat(number);numCol(summary,'J',7,19,decimal);
range(summary,'A19:A21').values=[['总计（题）'],['年均（题）'],['匹配比例']];
range(summary,'A19:A21').format.horizontalAlignment='left';
range(summary,'B19:J20').formulas=['SUM','AVERAGE'].map(fn=>Array.from({length:9},(_,i)=>{
  const c=col(i+1),src=c+'7:'+c+'18';
  return '=IF(COUNT('+src+')=ROWS($A$7:$A$18),'+fn+'('+src+'),"数据不全")';
}));
range(summary,'C21:J21').formulas=[methods.map((_,i)=>{
  const x=col(i+2)+'19';
  return '=IF(AND(ISNUMBER('+x+'),ISNUMBER($B19),$B19>0),'+x+'/$B19,"数据不全")';
})];
range(summary,'B20:J20').setNumberFormat(decimal);
range(summary,'C21:J21').setNumberFormat('0.00%');
accent(summary,'A19:J19',C.pale);
accent(summary,'A20:J20',C.paper,C.navy);
accent(summary,'A21:J21',C.navy,C.paper);
rule(summary,'A19:J19');
rowHeight(summary,21,32);rowHeight(summary,22,11);
for(let i=23;i<=35;i++)rowHeight(summary,i,26);
textAt(summary,'H23','方法口径',{bold:true,size:12,color:C.navy});
range(summary,'H23:J23').format.borders={bottom:{style:'thin',color:C.teal}};
const guide=[
  ['全史频率','按全部往年出现频率选题。'],
  ['近五年','仅用最近五届的试题。'],
  ['四年半衰','往前每四年，权重减半。'],
  ['条件重现','按上年是否出现分组估计。'],
  ['等权混合','全史、半衰、条件三者等权。'],
  ['隔年回避','上年考过的主题权重减半。'],
  ['照用上年','复用上届各主题题数。'],
  ['均匀抽题','有放回均匀抽取的理论期望。']
];
for (const [i,[a,b]] of guide.entries()) {
  textAt(summary,'H'+(24+i),a,{bold:true,color:C.teal});
  textAt(summary,'I'+(24+i),b);
}
textAt(summary,'H33','研究范围',{bold:true,size:12,color:C.navy});
range(summary,'H33:J33').format.borders={bottom:{style:'thin',color:C.teal}};
textAt(summary,'H34','主码按题统计，同一题仅归入一个细分主题。');
textAt(summary,'H35','考法、分问和副码供查阅，不计入匹配数。');
textAt(summary,'A37','逐年匹配数来自 replication.csv，均匀抽题用未取整期望值计算。回测覆盖主题，不评价作答得分或题面复现。',{color:C.slate,italic:true});
rowHeight(summary,37,28);

function close(v,actual,desc) {
  assert(typeof v==='number' && Math.abs(v-actual)<1e-8, desc+': '+String(v)+' vs '+actual);
}
const pairsCounts=pairs.map(t=>history.map(yr=>items.filter(r=>r.year===String(yr) && r.form===t.f && r.main===t.code).length));
const expectedTotals=methods.map(([k])=>total(runs.map(r=>n(r[k]))));
const exact=(s,a)=>range(s,a).values[0][0];
function validate(){
  const yr=range(summary,'B7:B18').values;
  assert(yr.every(r=>r[0]===47),'Each validation year must include 47 questions');
  const stats=range(summary,'C19:J21').values;
  for (const [j,v] of expectedTotals.entries()) {
    close(stats[0][j],v,'method total '+j);
    close(stats[1][j],v/runs.length,'method mean '+j);
    close(stats[2][j],v/(47*runs.length),'method proportion '+j);
  }
  const ts=range(topics,'F6:Z185').values;
  for(let i=0;i<pairs.length;i++) {
    const hist=pairsCounts[i];
    const v=[total(hist),hist.filter(x=>x>0).length,hist.slice(-5).filter(x=>x>0).length,...hist];
    v.forEach((expected,j)=>close(ts[i][j],expected,'topic row '+(i+6)+', column '+col(j+5)));
  }
  const exposure=range(paper,'I6:J52').values;
  for (const [i,r] of forecast.entries()) {
    close(exposure[i][0],n(r.years),'historical years '+r.q);
    close(exposure[i][1],n(r.recent),'recent years '+r.q);
  }
  const grouped=range(decisions,'B24:E28').values;
  for(const [i,k] of [...Object.keys(subjects),''].entries()){
    const a=items.filter(it=>!k||it.subject===k), b=a.filter(r=>r.first!==r.second);
    const expected=[a.length,b.length,a.length-b.length,1-b.length/a.length];
    expected.forEach((v,j)=>close(grouped[i][j],v,'agreement '+i+','+j));
  }
}
console.time('Check and recalculate');
book.recalculate();
validate();
// Mutate and restore inputs using the authoring engine. A genuine zero counts as
// an observation. Missing values must never silently become a lower match rate.
const cell=range(summary,'C7'), orig=exact(summary,'C7');
cell.values=[[0]];book.recalculate();
close(exact(summary,'C19'),expectedTotals[0]-orig,'zero input');
cell.values=[[null]];book.recalculate();
assert.equal(exact(summary,'C21'),'数据不全');
cell.values=[[orig]];
const firstTopic=exact(paper,'G6');
range(paper,'G6').values=[['D99']];
book.recalculate();
assert.equal(exact(paper,'I6'),'核对主码');
range(paper,'G6').values=[[firstTopic]];
const sourceTopic=range(index,'E6');
const oldMain=exact(index,'E6');
assert.equal(oldMain,'D32');
sourceTopic.values=[['D12']];
book.recalculate();
close(exact(paper,'I6'),n(forecast[0].years)+1,'input restores 2009 occurrence');
close(exact(paper,'J6'),n(forecast[0].recent),'2009 outside five years');
sourceTopic.values=[[oldMain]];
book.recalculate();
validate();
console.timeEnd('Check and recalculate');
const plotColumns=['A','C','G','I','J'];
const chart=summary.charts.add('line', plotColumns.map(c=>range(summary,c+'6:'+c+'18')));
chart.setPosition('A23','F35');
chart.title='每年匹配的题数';
chart.titleTextStyle.fontSize=14;
chart.titleTextStyle.typeface=font;
chart.legend={position:'top',textStyle:{typeface:font,fontSize:12}};
chart.xAxis={axisType:'textAxis',textStyle:{typeface:font,fontSize:11}};
chart.yAxis={numberFormatCode:'0',numberFormatSourceLinked:false,textStyle:{typeface:font,fontSize:11}};
assert.equal(chart.series.items.length,4);
const colors=[C.teal,'#BC6431','#37577F','#939DA6'];
for(const [i,s] of chart.series.items.entries()) {
  s.fill=colors[i];
  s.line={fill:colors[i],style:i===3?'dashed':'solid',width:i<2?2.5:1.7};
  assert(s.formula.includes('$'+plotColumns[i+1]+'$7') && s.formula.includes('$18'),s.formula);
  assert(s.categoryFormula.includes('$A$7') && s.categoryFormula.includes('$18'),s.categoryFormula);
}
book.recalculate();
validate();
const areas=[
  [summary,'A1:J37','A17:J21'],
  [paper,'A1:M13','A46:L52'],
  [topics,'A1:O16','A181:Z185'],
  [index,'A1:M16','A847:W851'],
  [questions,'A1:L15','A375:L379'],
  [decisions,'A1:K28','A23:E28']
];
const small=[];
for (const [sheet,area,sample] of areas) {
  const check=await book.inspect({kind:'table',range:sheet.name+'!'+sample,include:'values,formulas',
    maxChars:2600,tableMaxRows:6,tableMaxCols:12,tableMaxCellChars:42});
  small.push(check.ndjson);
  if(!process.env.ONLY_PREVIEWS || process.env.ONLY_PREVIEWS.split(',').includes(sheet.name)){
    const blob=await book.render({sheetName:sheet.name,range:area,scale:1.15,format:'png'});
    await fs.writeFile(path.join(diag,sheet.name+'.png'),new Uint8Array(await blob.arrayBuffer()));
  }
}
const errors=await book.inspect({kind:'match',
  searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',
  options:{useRegex:true,maxResults:200},summary:'final formula error scan'});
await fs.writeFile(path.join(diag,'audit.ndjson'),small.concat(errors.ndjson).join('\n'));
assert(!/#(?:REF!|DIV\/0!|VALUE!|NAME\?|N\/A|NUM!|NULL!|SPILL!|CALC!)/.test(errors.ndjson),errors.ndjson.slice(0,500));
console.log('Checked summary and native references',range(summary,'C19:J21').values,
            chart.series.items.map(s=>[s.formula,s.categoryFormula]));
console.log('Scans',errors.ndjson.slice(0,160));
await fs.mkdir(outputDir,{recursive:true});
const file=path.join(outputDir,'06-dataset.xlsx');
const xlsx=await SpreadsheetFile.exportXlsx(book);
await xlsx.save(file);
// Keep large diagnostic sidecars outside the delivery directory.
try {await fs.rename(file+'.inspect.ndjson',path.join(diag,'export.inspect.ndjson'));}
catch (e) {if (e.code!=='ENOENT') throw e;}
console.log('Exported',file);
