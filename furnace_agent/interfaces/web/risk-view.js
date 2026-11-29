/* The risk layout is selected by the backend intent; other answer renderers remain intact. */
window.RiskView = (() => {
  function render(value, options = {}) {
    const host = $("chat-response"); host.replaceChildren();
    const program = options.version === 'program';
    const saved = value.program_answer;
    host.append(element('h2','',program ? '程序回答（历史记录）' : value.narrative ? '大模型综合回答' : '程序分析结果'));
    const link = (text, id, version, modelId) => {
      const a=element('a','text-button',text);
      const query=new URLSearchParams({task:id,answer:version});
      if(modelId) query.set('model_task',modelId);
      a.href='/?'+query.toString();host.append(a);
    };
    if(!program && saved) link('打开完整程序版页面 ↗',saved.task_id,'program',value.task_id);
    if(program && options.modelTask) link('打开完整大模型版页面 ↗',options.modelTask,'model');
    if(program){
      if(!saved || saved.task_id!==value.task_id){host.append(element('p','','此任务没有保存的程序回答，未用当前程序重算冒充历史版本。'));return;}
      value={...value,narrative:null,conclusion:saved.summary,judgments:[],
        actions:saved.next_actions.map(action=>({reason:'历史程序建议',action})),
        counter_evidence:saved.limitations};
      host.append(element('p','evidence-boundary','以下回答原文与建议来自保存记录；下方完整数据与证据按该历史任务展示。不同版本可能包含不同的对照范围和补充分析。'));
      host.append(element('small','',`来源任务：${saved.task_id} · 结果：${saved.dataset_id}`));
    }
    const scope=value.scope, place=[scope.furnace?`${scope.furnace}号高炉`:null,scope.tuyere?`${scope.tuyere}#风口`:null,scope.elevation_m?`标高${Number(scope.elevation_m).toFixed(3)} m`:null].filter(Boolean).join(" · ");
    host.append(element("div","risk-scope",place));
    if(scope.time_range) host.append(element("p","risk-period",`北京时间：${ResultView.stamp(scope.time_range.start)} 至 ${ResultView.stamp(scope.time_range.end)}（结束时刻不含）`));
    if(scope.requested_time_range && JSON.stringify(scope.requested_time_range)!==JSON.stringify(scope.time_range)) host.append(element("p","risk-period",`原查询范围：${ResultView.stamp(scope.requested_time_range.start)} 至 ${ResultView.stamp(scope.requested_time_range.end)}；上方为实际算法窗口。`));
    value.conclusion.split('\n').filter(Boolean).forEach((line,index)=>host.append(element("p","risk-conclusion",(index===0&&!program?(value.answer_origin==='model'?'判断：':'计算摘要：'):'')+line)));
    const refs=(parent,ids)=>{for(const id of ids||[]){const c=value.cards.find(c=>c.id===id);if(c){const b=element('button','text-button',c.title+' ↗');b.onclick=()=>openEvidence(id);parent.append(b);}}};
    if(value.narrative){
      const head=element('div','risk-head-refs');refs(head,value.narrative.conclusion.evidence_ids);host.append(head);
    }else if(!program){
      host.append(element('p','evidence-boundary','大模型综合回答尚未生成；以下保留已有计算与来源。'));
    }
    if(value.answer_cards?.length){
      const wrap=element('section','risk-answer-cards');
      for(const ac of value.answer_cards){
        const card=element('section','risk-judgment risk-answer-card');
        const main=element('div','risk-answer-main');
        const head=element('div','risk-answer-head');
        head.append(element('span','risk-answer-bar'),element('strong','',ac.conclusion));
        const caret=element('button','risk-answer-caret','▾');caret.type='button';caret.setAttribute('aria-expanded','true');
        caret.setAttribute('aria-label','收起或展开：'+ac.conclusion);
        caret.onclick=()=>{const collapsed=card.classList.toggle('collapsed');caret.setAttribute('aria-expanded',String(!collapsed));};
        head.append(caret);
        const body=element('div','risk-answer-body');
        const evidence=element('p','risk-answer-evidence');
        (ac.metrics||[]).forEach((m,i)=>{
          if(i)evidence.append(element('span','risk-answer-dot','·'));
          evidence.append(document.createTextNode(m.label+' '));
          evidence.append(element('strong','',m.value));
        });
        if(ac.note)evidence.append(document.createTextNode((ac.metrics?.length?'。':'')+ac.note));
        body.append(evidence);
        if(ac.limit)body.append(element('p','evidence-boundary risk-answer-limit','限制：'+ac.limit));
        main.append(head,body);
        const entry=element('button','risk-answer-entry');entry.type='button';
        entry.append(element('b','','查看明细 ↗'),element('small','',ac.entry));
        entry.onclick=()=>openEvidenceSet(ac.refs,ac.conclusion);
        card.append(main,entry);wrap.append(card);
      }
      host.append(wrap);
    }else{
      const judgments=element("section","risk-judgments");
      for(const j of value.judgments||[]){
        if(j.evidence_ids?.length===1 && j.evidence_ids[0]==='decisions') continue;
        const row=element("section","risk-judgment");row.append(element("h3","",j.question),element("strong","",j.answer),element("p","",j.basis),element("small","",j.limit));
        refs(row,j.evidence_ids);judgments.append(row);
      }
      host.append(judgments);
    }
    if(value.narrative?.limitations?.length){
      const limits=element('details','risk-reports');limits.append(element('summary','','本次分析的边界与限制'));
      for(const claim of value.narrative.limitations){const row=element('div','risk-limit-row');row.append(element('p','',claim.text));refs(row,claim.evidence_ids);limits.append(row);}
      host.append(limits);
    }
    if(value.counter_evidence?.length){
      const review=element('section','risk-gaps');review.append(element('h3','','哪些证据不支持或限制这一解释'));
      const points=element('ul');for(const text of value.counter_evidence)points.append(element('li','',text));review.append(points);host.append(review);
    }
    if(value.gaps.length){
      const gaps=element("details","risk-reports");gaps.append(element("summary","",`未完成的具体计算（${value.gaps.length}）`));
      const list=element("ul","risk-gap-list");for(const gap of value.gaps)list.append(element("li","",gap.text));gaps.append(list);host.append(gaps);
    }
    if(value.user_evidence?.length){const reports=element("details","risk-reports");reports.append(element("summary","","已补充的资料与处理状态"));for(const r of value.user_evidence)reports.append(element("p","",r.text),element("small","",r.status));host.append(reports);}
    if(value.knowledge.length){
      const details=element("details","risk-reports");details.open=true;details.append(element("summary","",`K · 参考文献（${value.knowledge.length}）`));
      for(const k of value.knowledge){
        const b=element("button","file-entry",k.title);b.onclick=()=>openEvidence('knowledge',k.evidence_id);details.append(b);
        const menu=element("button","file-entry",k.title);menu.onclick=()=>openEvidence('knowledge',k.evidence_id);$("evidence-list").append(menu);
      }
      host.append(details);
    }
    host.append(element("h3","","待核实与下一步"));
    const rows=value.actions.map(a=>({'为什么做':a.reason,'下一步':a.action,'对判断的影响':a.effect||'补充核验后重新评估对应证据。'}));
    host.append(resultTable(['为什么做','下一步','对判断的影响'],rows).wrap);
    const secondary=element('div','risk-secondary');
    const entry=(text,fn)=>{const b=element('button','text-button',text);b.onclick=fn;secondary.append(b);};
    entry('模型参数与完整计算条件 ↗',()=>openEvidence('conditions'));
    entry('C1–C3 条件判断 ↗',()=>openEvidence('decisions'));
    entry('完整证据目录 ↗',()=>openDirectory(value));
    host.append(secondary);
    for(const card of value.cards){
      if(card.id==='knowledge') continue;
      const menu=element("button","file-entry",card.title);menu.onclick=()=>openEvidence(card.id);$("evidence-list").append(menu);
    }
  }
  function chart(series) {
    const block=element("section","evidence-chart"), ns="http://www.w3.org/2000/svg";
    block.append(element("h3","",series.name+"（"+series.unit+"）"));
    const points=series.points.map(p=>({...p,t:Date.parse(p.time)})).filter(p=>Number.isFinite(p.t)).sort((a,b)=>a.t-b.t);
    const good=points.filter(p=>typeof p.value==='number'&&Number.isFinite(p.value));
    if(!good.length){block.append(element("p","","没有有效数值，未将缺失值画为0。"));return block;}
    const low=Math.min(...good.map(p=>p.value)),high=Math.max(...good.map(p=>p.value)),span=high-low||Math.max(1,Math.abs(low)*.02),min=low-span*.1,max=high+span*.1;
    const start=points[0].t,end=points[points.length-1].t;
    const svg=document.createElementNS(ns,"svg");svg.setAttribute("viewBox","0 0 640 220");svg.setAttribute("role","img");svg.setAttribute("aria-label",series.name+"时间曲线");
    const x=t=>65+(t-start)/(end-start||1)*550,y=v=>170-(v-min)/(max-min)*145;
    const label=(text,x,y)=>{const node=document.createElementNS(ns,'text');node.setAttribute('x',x);node.setAttribute('y',y);node.textContent=text;svg.append(node);};
    for(let i=0;i<3;i++){const val=min+(max-min)*i/2;const line=document.createElementNS(ns,'line');for(const [k,v]of Object.entries({x1:65,x2:615,y1:y(val),y2:y(val),stroke:'#e6e6e6'}))line.setAttribute(k,v);svg.append(line);label(ResultView.number(val),2,y(val)+4);}
    /* Catmull-Rom → cubic Bézier per continuous segment; gaps stay broken. */
    let path='',segment=[],last=null;
    const flush=()=>{
      if(!segment.length)return;
      const P=segment.map(p=>[x(p.t),y(p.value)]);
      if(P.length===1){const dot=document.createElementNS(ns,'circle');dot.setAttribute('cx',P[0][0]);dot.setAttribute('cy',P[0][1]);dot.setAttribute('r','2.5');dot.setAttribute('fill','#3877b9');svg.append(dot);segment=[];return;}
      path+=' M'+P[0][0].toFixed(1)+' '+P[0][1].toFixed(1);
      for(let i=0;i<P.length-1;i++){
        const p0=P[i-1]||P[i],p1=P[i],p2=P[i+1],p3=P[i+2]||p2;
        path+=' C'+(p1[0]+(p2[0]-p0[0])/6).toFixed(1)+' '+(p1[1]+(p2[1]-p0[1])/6).toFixed(1)+' '+(p2[0]-(p3[0]-p1[0])/6).toFixed(1)+' '+(p2[1]-(p3[1]-p1[1])/6).toFixed(1)+' '+p2[0].toFixed(1)+' '+p2[1].toFixed(1);
      }
      segment=[];
    };
    for(const p of points){
      if(!Number.isFinite(p.value)||p.value===null){flush();last=null;continue;}
      if(last&&p.t-last.t>3600000)flush();
      segment.push(p);last=p;
    }
    flush();
    if(path){const line=document.createElementNS(ns,'path');line.setAttribute('d',path);line.setAttribute('fill','none');line.setAttribute('stroke','#3877b9');line.setAttribute('stroke-width','1.8');line.setAttribute('stroke-linecap','round');svg.append(line);}
    if(good.length===1){const dot=document.createElementNS(ns,'circle');dot.setAttribute('cx',x(good[0].t));dot.setAttribute('cy',y(good[0].value));dot.setAttribute('r','3');svg.append(dot);}
    label(ResultView.stamp(points[0].time),65,202);label(ResultView.stamp(points[points.length-1].time),440,202);block.append(svg);return block;
  }
  function renderCardBody(card, host) {
    for(const series of card.series)host.append(chart(series));
    if(card.rows.length){const table=resultTable(card.columns,card.rows.slice(0,200));host.append(table.wrap);let offset=200;if(offset<card.rows.length){const more=element('button','text-button','加载更多数据');more.onclick=()=>{table.appendRows(card.rows.slice(offset,offset+200));offset+=200;more.hidden=offset>=card.rows.length;};host.append(more);}host.append(element('p','source-meta',`完整结果共${card.rows.length}条，图表使用完整序列。`));}
    if(card.source_refs.length)host.append(element('p','source-meta','结果引用：'+card.source_refs.filter(Boolean).join('、')));
  }
  async function openEvidence(id, evidenceId=null) {
    if(!task?.task_id)return;
    const taskId=task.task_id;openDrawer('source-dialog');const request=++sourceRequest;
    $('source-title').textContent='正在加载依据';$('source-meta').textContent='';$('source-content').replaceChildren();$('copy-source').disabled=true;
    try{
      const card=await api(`${taskBase(taskId)}/presentation/evidence/${encodeURIComponent(id)}`);
      if(request!==sourceRequest||!$('source-dialog').open)return;
      if(id==='knowledge' && evidenceId){
        const selected=card.rows.filter(row=>row.evidence_id===evidenceId);
        if(!selected.length)throw new Error('未找到这篇文献的原文。');
        card.rows=selected;card.title=selected[0].title;card.statement='';
      }
      $('source-title').textContent=card.title;$('source-meta').textContent=card.source_type+' · '+card.boundary;
      const host=$('source-content');if(card.statement)host.append(element('p','',card.statement));
      if(id==='knowledge'){
        for(const row of card.rows){
          const section=element('section','risk-evidence');section.dataset.evidenceId=row.evidence_id;
          section.append(element('h3','',row.title),element('small','',row.locator||''),element('p','',row.content||''));
          host.append(section);
          if(evidenceId===row.evidence_id) requestAnimationFrame(()=>section.scrollIntoView({block:'start'}));
        }
        currentSource=JSON.stringify(card,null,2);$('copy-source').disabled=false;return;
      }
      renderCardBody(card,host);
      currentSource=JSON.stringify(card,null,2);$('copy-source').disabled=false;
    }catch(error){if(request===sourceRequest)$('source-content').textContent=error.message;}
  }
  async function openEvidenceSet(ids, title) {
    if(!task?.task_id)return;
    const taskId=task.task_id;openDrawer('source-dialog');const request=++sourceRequest;
    $('source-title').textContent=title||'明细依据';$('source-meta').textContent='';$('source-content').replaceChildren();$('copy-source').disabled=true;
    const collected=[];
    try{
      for(const id of ids){
        const card=await api(`${taskBase(taskId)}/presentation/evidence/${encodeURIComponent(id)}`);
        if(request!==sourceRequest||!$('source-dialog').open)return;
        collected.push(card);
        const section=element('section','risk-evidence');
        section.append(element('h3','',card.title),element('p','evidence-boundary','限制：'+card.boundary));
        if(card.statement)section.append(element('p','',card.statement));
        const host=$('source-content');host.append(section);
        renderCardBody(card,host);
      }
      currentSource=JSON.stringify(collected,null,2);$('copy-source').disabled=false;
    }catch(error){if(request===sourceRequest)$('source-content').append(element('p','',error.message));}
  }
  function openDirectory(value) {
    if(!task?.task_id)return;
    openDrawer('source-dialog');++sourceRequest;
    $('source-title').textContent='完整证据目录';$('source-meta').textContent='本任务全部证据 · 点击任一条目打开对应明细';
    const host=$('source-content');host.replaceChildren();
    for(const card of value.cards){const b=element('button','file-entry',card.title+' ↗');b.onclick=()=>openEvidence(card.id);host.append(b);}
    currentSource=JSON.stringify(value.cards.map(c=>({id:c.id,title:c.title,source_type:c.source_type})),null,2);$('copy-source').disabled=false;
  }
  return {render,openEvidence};
})();