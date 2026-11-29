/* Presentation only: source values and calculation records remain unchanged. */
(function(root) {
  const finite = v => typeof v === "number" && Number.isFinite(v);
  const number = v => finite(v) ? v.toLocaleString("zh-CN", {maximumFractionDigits: 2}) : "缺测";
  const labels = {time:"时间（北京时间）", date:"日期（北京时间）", sensor_id:"测点", value:"温度（℃）",
    T1_c:"浅电偶（℃）", T2_c:"深电偶（℃）", wall_temperature_c:"壁温（℃）", gradient_c_per_m:"温度梯度（℃/m）",
    D4_trial:"D4试算值", input_valid:"输入有效", input_complete:"三路温度齐全", invalid_roles:"未通过判据的点位",
    mapping_confirmed:"映射已确认", blast_volume:"风量", blast_kinetic_energy:"鼓风动能", actual_production_t:"实际产量（t）",
    production:"理论产量（t）", blast_pressure:"风压", hot_blast_temperature:"风温", oxygen_enrichment_pct:"富氧率",
    utilization_coefficient:"利用系数", permeability_index:"透气性指数", available_at:"可用时间（北京时间）",
    production_definition:"产量定义", hourly_aggregation:"聚合口径", target_id:"目标编号", status:"状态", reason:"说明",
    carbon_residual_thickness_m:"模型残厚（m）", heat_flux_w_m2:"电偶导热热流（W/m²）", gas_gap_mm:"气隙（mm）",
    substitution_reason:"替代原因", diagnostic_flags:"诊断标记"};
  const statuses = {ok:"有效",completed:"执行完成",available:"可用",calculated:"已计算",success:"成功",
    unavailable:"不可用",unsupported:"不支持",no_model_decline:"未发现模型残厚下降",insufficient_data:"数据不足"};
  function timestamp(value) {
    if (!value) return NaN;
    const text = String(value), zoned = /(?:Z|[+-]\d{2}:\d{2})$/.test(text) ? text : text + (text.length===10 ? "T00:00:00+08:00" : "+08:00");
    return Date.parse(zoned);
  }
  function stamp(value) {
    if (!value) return "未提供";
    const time = timestamp(value);
    return Number.isNaN(time) ? String(value) : new Intl.DateTimeFormat("zh-CN", {timeZone:"Asia/Shanghai", year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",hourCycle:"h23"}).format(time);
  }
  function cell(key,value) {
    if (value === null || value === undefined) return "缺测";
    if (["time","date","available_at","start","end_exclusive","decision_at","notification_at"].includes(key)) return stamp(value);
    if (key === "event_kind" && value === "temperature_anomaly") return "温度异常";
    if (typeof value === "boolean") return value ? "是" : "否";
    if (finite(value)) return number(value);
    if (key === "status") return statuses[value] || String(value);
    return typeof value === "object" ? JSON.stringify(value) : String(value);
  }
  function describe(block, context={}) {
    const d=block.data||{}, rows=Array.isArray(d.rows)?d.rows:[], p=context.parsed_request||{};
    const total=d.total_rows ?? rows.length, partial=Boolean(d.preview_truncated || total>rows.length);
    const view={title:"计算结果", paragraphs:[], notes:[], cards:[], columns:[], rows};
    const location=[p.furnace_number ? `${p.furnace_number}号高炉` : "",p.tuyere ? `${p.tuyere}#风口` : "",p.elevation_m ? `标高${p.elevation_m}m` : ""].filter(Boolean).join(" · ");
    const window=d.time_range;
    if(location && d.metric!=="d4") view.scope=location;
    if(window) view.period=`${stamp(window.start)} 至 ${stamp(window.end)}（结束时刻不含）`;
    const sidewall=d.metric==="sidewall" || rows.some(r=>"gradient_c_per_m" in r);
    const d4=d.metric==="d4" || rows.some(r=>"D4_trial" in r);
    if (["spatial_analysis","history_analysis","decision_support","analysis_inputs","risk_assessment","knowledge_support"].includes(d.kind)) {
      view.title=({risk_assessment:"本次风险评估",knowledge_support:"知识依据与解释",spatial_analysis:"侵蚀空间范围分析",history_analysis:"环流冲刷历史分析",decision_support:"建议与下一步",analysis_inputs:"分析数据准备"})[d.kind];
      view.paragraphs=String(d.summary||"").split("\n");view.notes=[...(d.next_actions||[]),...(d.limitations||[])];
      if(d.kind==="decision_support") view.paragraphs.push(...rows.map(r=>`${r.finding}：${r.action}`));
      if(d.kind==="knowledge_support") view.paragraphs.push(...rows.map(r=>`${r.title}（${r.locator}，参考资料）：${r.content}`));
      view.columns=d.kind==="risk_assessment" ? ["target_id","first_residual_mm","last_residual_mm","net_drop_mm","period_drop_mm"] : d.kind==="spatial_analysis" ? ["target_id","elevation_m","valid_hours","model_drop_mm","alarm_days"] : d.kind==="history_analysis" ? ["target_id","x_name","y_name","n","r","reason"] : [];
    } else if(sidewall) {
      view.title="侧壁温度梯度";
      const good=rows.filter(r=>finite(r.gradient_c_per_m)).sort((a,b)=>String(a.time).localeCompare(String(b.time)));
      const prefix=partial ? `当前显示的${rows.length}条记录中` : `本次${total}条小时记录中`;
      if(good.length) {
        const latest=good[good.length-1], values=good.map(r=>r.gradient_c_per_m), low=Math.min(...values), high=Math.max(...values);
        view.paragraphs.push(`${prefix}，有${good.length}条可计算梯度。${stamp(latest.time)}的梯度为${number(latest.gradient_c_per_m)}℃/m；对应浅电偶${number(latest.T1_c)}℃，深电偶${number(latest.T2_c)}℃。`);
        view.cards=[[partial?"当前显示的最新有效值":"最新有效梯度",`${number(latest.gradient_c_per_m)} ℃/m`],[partial?"当前显示范围":"期间梯度范围",`${number(low)} — ${number(high)} ℃/m`],["可计算记录",`${good.length} / ${rows.length}`]];
      } else view.paragraphs.push("没有可计算的温度梯度，请核对浅、深电偶读数及输入状态。");
      if(rows.some(r=>r.wall_mapping_status && r.wall_mapping_status!=="same_elevation_same_tuyere")) view.notes.push("壁温使用邻近代理通道，不能当作该位置的直接实测壁温。温度梯度由浅、深电偶计算。");
      view.notes.push("该结果描述温度沿厚度方向的变化，不能单凭梯度数值认定异常或实际侵蚀。");
      view.columns=["time","T1_c","T2_c","wall_temperature_c","gradient_c_per_m","input_complete"];
    } else if(d4) {
      view.title="D4环流指数试算";view.scope="7.790m炉芯与B圈候选组";
      const good=rows.filter(r=>r.input_valid!==false && finite(r.D4_trial));
      if(!good.length) {
        view.paragraphs.push(partial ? `当前显示的${rows.length}条记录没有有效D4指数；不代表未显示时段。` : `本次${total}条小时记录均未得到有效D4指数，暂不能据此判断环流强弱。`);
        const roles=[...new Set(rows.flatMap(r=>String(r.invalid_roles||"").split(",")).filter(Boolean))];
        if(roles.length) view.notes.push(`未通过原包输入判据的点位：${roles.join("、")}。没有将无效数据填成指数。`);
      } else {
        const values=good.map(r=>r.D4_trial);
        view.paragraphs.push(`${partial?"当前显示记录":"本次结果"}中有${good.length}条有效试算值，范围${number(Math.min(...values))}—${number(Math.max(...values))}（无量纲）。`);
      }
      view.notes.push("使用候选点位试算，映射尚未确认；不据此给出正式环流诊断。");
      view.columns=["time","D4_trial","input_valid","invalid_roles"];
    } else if(block.type==="reading_verification") {
      view.title="用户读数核对";
      view.paragraphs.push(`你提供的读数为${number(d.reported_value_c)}℃，核对时刻为${stamp(d.observed_at)}。`);
      if(!d.source_rows?.length) view.paragraphs.push("该时刻没有找到精确匹配的源记录，本次未使用相邻时刻或插值代替。");
      for(const r of d.source_rows||[]) view.paragraphs.push(`${r.sensor_id}：源记录为${number(r.value)}℃，与所报读数的差值（源值减所报值）为${number(r.difference_c)}℃。`);
      view.notes.push("读数差异不等于异常判定，异常状态仍需结合检测结果或已确认判据。");
    } else if(block.type==="data_table") {
      view.title=d.dataset_id==="factors_daily" ? "工况查询结果" : "温度查询结果";
      view.paragraphs.push(`查询到${total}条记录${partial?`，当前显示${rows.length}条`:""}。`);
      if(d.note) view.notes.push(d.note);
      view.columns=d.columns||["time","sensor_id","value"];
    } else {
      view.title=({thickness:"残厚计算结果",anomaly:"温度异常检测结果",attribution:"候选原因分析"})[d.algorithm]||"程序返回结果";
      view.paragraphs.push(d.targets?.length ? `服务返回${d.targets.length}个目标的状态，具体有效性及原因如下。` : "服务已返回结果，请查看目标状态和公开结果；不能仅凭作业完成判断计算有效。");
      for(const t of d.targets||[]) view.paragraphs.push(`${t.target_id||"目标"}：${statuses[t.status]||t.status||"状态未提供"}${t.reason ? `；${t.reason}` : ""}。`);
      if(d.algorithm==="thickness") view.notes.push("这是模型试算结果；保留替代与诊断标记，不等同于现场实测残厚。");
      if(d.algorithm==="attribution") view.notes.push("候选原因不是已证实因果，需结合支持证据、反证及适用条件。");
    }
    if(partial) view.notes.push(`摘要仅基于当前显示的${rows.length}条记录，总计${total}条；没有用截断数据描述完整期间。`);
    return view;
  }
  const analysisLabels={first_residual_mm:"期初模型残厚（mm）",last_residual_mm:"期末模型残厚（mm）",net_drop_mm:"首尾净下降（mm）",period_drop_mm:"期间累计下降（mm）",elevation_m:"标高（m）",valid_hours:"有效残厚小时",model_drop_mm:"模型下降（mm）",alarm_days:"报警天数",x_name:"解释指标",y_name:"响应指标",n:"有效配对天数",r:"Pearson r",reason:"不可计算原因"};
  const timelineLabels={start:"事件开始",end_exclusive:"事件结束（不含）",decision_at:"判定时刻",notification_at:"通知时刻",event_kind:"事件类型"};
  const api={describe,cell,label:key=>analysisLabels[key]||labels[key]||timelineLabels[key]||key,number,stamp,timestamp};
  if(typeof module!=="undefined" && module.exports) module.exports=api;
  else root.ResultView=api;
})(typeof globalThis!=="undefined"?globalThis:this);
