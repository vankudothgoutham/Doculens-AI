import React,{useState} from 'react'
type Row=Record<string,string>
function download(rows:Row[]){
  if(!rows.length)return
  const fields=Object.keys(rows[0])
  const quote=(v:string)=>'"'+String(v??'').replaceAll('"','""')+'"'
  const csv=[fields.map(quote).join(','),...rows.map(r=>fields.map(k=>quote(r[k])).join(','))].join('\n')
  const url=URL.createObjectURL(new Blob([csv],{type:'text/csv'}))
  const a=document.createElement('a');a.href=url;a.download='evaluation.csv';a.click();URL.revokeObjectURL(url)
}
export default function Evaluation({rows,summary}:{rows:Row[];summary:any}){
  const [filter,F]=useState('All'),[query,Q]=useState('')
  const reviewed=rows.filter(r=>['Pass','Fail'].includes(r['Pass/Fail']))
  const passed=reviewed.filter(r=>r['Pass/Fail']==='Pass').length
  const failed=reviewed.length-passed
  const times=rows.map(r=>Number(r.Latency)).filter(n=>n>0)
  const categories=[...new Set(reviewed.map(r=>r.Category))]
  const visible=rows.filter(r=>(filter==='All'||r['Pass/Fail']===filter)&&JSON.stringify(r).toLowerCase().includes(query.toLowerCase()))
  return <section><p className="muted">Original live evaluation · synthetic Orion PDF</p>
    <div className="cards">{[['Reviewed',reviewed.length],['Passed',passed],['Failed',failed],['Not evaluated',rows.length-reviewed.length],['Pass rate',reviewed.length?(100*passed/reviewed.length).toFixed(1)+'%':'Not measured'],['Mean latency',times.length?(times.reduce((a,b)=>a+b,0)/times.length/1000).toFixed(2)+' s':'Not measured']].map(([label,value])=><article key={label}><span className="muted">{label}</span><h2>{value}</h2></article>)}</div>
    <p className="muted">Latency includes recorded failed requests where available. Improved regression and independent results have not yet been measured.</p>
    {summary?.local_checks&&<><h2>Local verification</h2><p className="muted">Mocked AI tests and build checks. These do not measure live model accuracy.</p><div className="cards">
      {summary.local_checks.checks.map((c:any)=><article key={c.name}><span className="muted">{c.name}</span><h2>{c.status}</h2><p>{c.summary}</p></article>)}
    </div></>}
    {summary?.reviewed_live&&<><h2>Reviewed live Gemini runs</h2><p className="muted">December evaluation · synthetic PDFs · reviewed end to end results</p><div className="cards">
      {Object.entries(summary.reviewed_live.sets).map(([name,s]:[string,any])=><article key={name}><span className="muted">{name}</span><h2>{s.passed}/{s.total}</h2></article>)}
      <article><span className="muted">Successful latency p95</span><h2>{(summary.reviewed_live.combined.successful_latency.p95_ms/1000).toFixed(2)} s</h2></article>
      <article><span className="muted">Illustrative paid subtotal</span><h2>${summary.reviewed_live.illustrative_paid_subtotal_usd.toFixed(4)}</h2></article>
    </div></>}
    {summary&&<><h2>Evaluation sets</h2><div className="cards">
      <article><span className="muted">Baseline</span><h2>{summary.baseline.passed}/{summary.baseline.total}</h2></article>
      <article><span className="muted">Regression</span><h2>{summary.regression.reviewed}/{summary.regression.total} reviewed</h2></article>
      <article><span className="muted">Independent</span><h2>{summary.independent.reviewed}/{summary.independent.total} reviewed</h2></article>
      <article><span className="muted">Exact page match</span><h2>{summary.baseline.exact_page_accuracy==null?'Not measured':(100*summary.baseline.exact_page_accuracy).toFixed(1)+'%'}</h2></article>
      <article><span className="muted">Successful latency p95</span><h2>{summary.baseline.successful_latency?.p95_ms==null?'Not measured':(summary.baseline.successful_latency.p95_ms/1000).toFixed(2)+' s'}</h2></article>
      <article><span className="muted">Independent evidence review</span><h2>{summary.baseline.evidence_review?.reviewed?`${summary.baseline.evidence_review.passed}/${summary.baseline.evidence_review.reviewed}`:'Not reviewed'}</h2></article>
    </div></>}
    <h2>Category results</h2>
    {categories.map(c=>{const group=reviewed.filter(r=>r.Category===c),n=group.filter(r=>r['Pass/Fail']==='Pass').length;return <div className="category" key={c}><span>{c}</span><div className="track"><div style={{width:(100*n/group.length)+'%'}}/></div><span>{n}/{group.length}</span></div>})}
    <h2>Question review</h2><div className="toolbar"><input className="search" placeholder="Search questions" value={query} onChange={e=>Q(e.target.value)}/><select value={filter} onChange={e=>F(e.target.value)}>{['All','Pass','Fail','Pending'].map(v=><option key={v}>{v}</option>)}</select><button onClick={()=>download(visible)}>Export CSV</button></div>
    <div className="tablewrap"><table><thead><tr><th>Question</th><th>Result</th><th>Pages</th></tr></thead><tbody>{visible.map(r=><tr key={r['Test ID']}><td><details><summary>{r.Question}</summary><p>Expected · {r['Expected answer']||'Abstain'}</p><p>Actual · {r['Actual answer']||'No response'}</p><p>Expected pages · {r['Expected source pages']||'None'}</p><p>Evidence · {r['Supporting evidence']||'None'}</p><p>{r['Failure reason']}</p></details></td><td>{r['Pass/Fail']}</td><td>{r['Actual source pages']||'—'}</td></tr>)}</tbody></table></div>
  </section>
}
