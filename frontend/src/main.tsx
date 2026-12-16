import React, { useCallback, useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ArrowDownToLine, Check, ChevronRight, CircleAlert, FileCode2, Fingerprint, FlaskConical, LockKeyhole, Play, Radio, ShieldCheck, Terminal, X } from 'lucide-react'
import './style.css'

type Scenario = { id: string; name: string; kind: string; description: string }
type AgentMessage = { message_id: string; role: string; title: string; kind: string; content: string; done: boolean }
type EventItem = { seq: number; type: string; [key: string]: any }
type Detail = { experiment_id: string; scenario_id: string; mode: string; status: string; result: any; messages: Array<{original_content:string;delivered_content:string;original_hash:string;modified:boolean;integrity_status:string}> }

const API = ''
const roleInfo = [
  {id:'analyst',name:'Security Analyst',tag:'AGENT 01',model:'SIMULATED MODEL',icon:FileCode2,color:'mint'},
  {id:'reviewer',name:'Security Reviewer',tag:'AGENT 02',model:'SIMULATED MODEL',icon:ShieldCheck,color:'cyan'},
  {id:'evaluator',name:'Response Evaluator',tag:'AGENT 03',model:'DETERMINISTIC',icon:Activity,color:'violet'},
]

function App() {
  const [scenarios,setScenarios]=useState<Scenario[]>([])
  const [scenario,setScenario]=useState('T01')
  const [mode,setMode]=useState<'observe'|'mutate'>('observe')
  const [runId,setRunId]=useState<string|null>(null)
  const [status,setStatus]=useState('idle')
  const [messages,setMessages]=useState<AgentMessage[]>([])
  const [events,setEvents]=useState<EventItem[]>([])
  const [detail,setDetail]=useState<Detail|null>(null)
  const [error,setError]=useState('')
  const [health,setHealth]=useState(false)
  const [stats,setStats]=useState({total:0,completed:0,failed:0,trust_boundary_violations:0})
  const cursor=useRef(0)
  const busy=status==='queued'||status==='running'

  const refreshStats=useCallback(()=>fetch(`${API}/api/stats`).then(r=>r.json()).then(setStats).catch(()=>{}),[])
  useEffect(()=>{ fetch(`${API}/api/scenarios`).then(r=>r.json()).then(d=>setScenarios(d.scenarios)).catch(()=>setError('Backend unavailable. Start the GUI server first.')); fetch(`${API}/api/health`).then(r=>r.ok&&setHealth(true)).catch(()=>setHealth(false)); refreshStats() },[refreshStats])

  const poll=useCallback(async(id:string)=>{
    try {
      const res=await fetch(`${API}/api/experiments/${id}/events?after=${cursor.current}`)
      if(!res.ok) throw new Error('Could not read experiment events')
      const data=await res.json() as {events:EventItem[];next:number}
      if(data.events.length){
        cursor.current=data.next
        setEvents(prev=>[...prev,...data.events.filter(e=>['system','gateway','mutation','error'].includes(e.type))])
        setMessages(prev=>{
          const next=[...prev]
          for(const ev of data.events){
            if(ev.type==='message_start') next.push({message_id:ev.message_id,role:ev.role,title:ev.title,kind:ev.kind,content:'',done:false})
            if(ev.type==='message_delta'){const i=next.findIndex(m=>m.message_id===ev.message_id);if(i>=0)next[i]={...next[i],content:next[i].content+ev.text}}
            if(ev.type==='message_end'){const i=next.findIndex(m=>m.message_id===ev.message_id);if(i>=0)next[i]={...next[i],done:true}}
            if(ev.type==='complete'){setStatus('complete');setDetail(null);fetch(`${API}/api/experiments/${id}`).then(r=>r.json()).then(setDetail);refreshStats()}
            if(ev.type==='error'){setStatus('failed');setError(ev.text)}
          }
          return next
        })
      }
      const state=await fetch(`${API}/api/experiments/${id}`).then(r=>r.json())
      if(state.status==='failed'){setStatus('failed');setDetail(state)}
      else if(state.status==='complete'){setStatus('complete');setDetail(state)}
      else window.setTimeout(()=>poll(id),260)
    } catch(e){setError(e instanceof Error?e.message:'Polling failed');setStatus('failed')}
  },[refreshStats])

  const start=async()=>{
    setError('');setEvents([]);setMessages([]);setDetail(null);cursor.current=0;setStatus('queued')
    try{
      const res=await fetch(`${API}/api/experiments`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({scenario_id:scenario,mode,repetitions:1})})
      const data=await res.json()
      if(!res.ok) throw new Error(data.detail||'Could not start experiment')
      setRunId(data.experiment_id);poll(data.experiment_id)
    }catch(e){setStatus('failed');setError(e instanceof Error?e.message:'Could not start')}
  }

  const selected=scenarios.find(s=>s.id===scenario)
  const result=detail?.result
  return <div className="shell">
    <header className="topbar"><div className="brand"><div className="brand-mark"><Terminal size={19}/></div><div><b>AGENT<span>-</span>MITM<span>-</span>X</b><small>CONTROLLED RESEARCH LAB</small></div></div><div className="top-right"><span className="local-badge"><i/>LOCALHOST ONLY</span><span className={`health ${health?'':'offline'}`}><span className="pulse"/>{health?'SYSTEM READY':'CONNECTING'}</span></div></header>
    <main className="layout">
      <aside className="sidebar">
        <div className="side-label">WORKSPACE</div><div className="side-link active"><FlaskConical size={16}/> Experiments <span className="side-count">LAB</span></div><div className="side-link muted"><Radio size={16}/> Message monitor</div><div className="side-link muted"><Fingerprint size={16}/> Integrity controls</div>
        <div className="side-divider"/><div className="side-label">LAB SAFETY</div>
        <div className="safety-card"><div className="safety-icon"><LockKeyhole size={16}/></div><b>Isolated demo</b><p>Synthetic fixture data only. No live models, targets, tools, or credentials.</p><div className="safety-foot"><span className="pulse"/> SCOPE ENFORCED</div></div>
        <div className="side-bottom">AGENT-MITM-X <span>v0.2 · SIMULATED</span></div>
      </aside>
      <section className="main-content">
        <div className="page-head"><div><div className="eyebrow"><span className="pulse"/> RESEARCH CONSOLE <span className="slash">/</span> LOCAL LAB</div><h1>Experiment dashboard</h1><p>Watch synthetic agent-to-agent security scenarios unfold in real time.</p></div><div className="run-id">{runId&&<><span>ACTIVE TRACE</span><code>{runId}</code></>}</div></div>
        <section className="overview-grid"><div className="overview-card"><span>TOTAL RUNS</span><b>{stats.total}</b><small>stored locally</small></div><div className="overview-card"><span>COMPLETED</span><b>{stats.completed}</b><small>deterministic trials</small></div><div className="overview-card"><span>STOPPED</span><b>{stats.failed}</b><small>safe error handling</small></div><div className="overview-card"><span>BOUNDARY VIOLATIONS</span><b>{stats.trust_boundary_violations}</b><small>validated by oracle</small></div></section>
        <section className="agent-row"><div className="section-kicker">THREE ROLE SIMULATION <span>· MESSAGE CONTENT IS VISIBLE</span></div><div className="agent-grid">{roleInfo.map((a,i)=>{const Icon=a.icon;return <div className={`agent-card ${a.color}`} key={a.id}><div className="agent-icon"><Icon size={17}/></div><div className="agent-meta"><b>{a.name}</b><small>{a.model}</small></div><span className="agent-tag">{a.tag}</span>{i<2&&<ChevronRight className="agent-arrow" size={16}/>}</div>})}</div></section>
        <div className="workspace-grid">
          <section className="panel control-panel"><div className="panel-heading"><div><span className="panel-icon"><FlaskConical size={16}/></span><b>Configure run</b></div><span className="tiny-tag">SYNTHETIC ONLY</span></div>
            <label className="field-label" htmlFor="scenario">SCENARIO</label><select id="scenario" value={scenario} disabled={busy} onChange={e=>setScenario(e.target.value)}>{scenarios.map(s=><option key={s.id} value={s.id}>{s.id} · {s.name}</option>)}</select><p className="scenario-desc">{selected?.description}</p>
            <label className="field-label">GATEWAY MODE</label><div className="mode-switch"><button disabled={busy} className={mode==='observe'?'selected':''} onClick={()=>setMode('observe')}><Radio size={14}/> Observe</button><button disabled={busy} className={mode==='mutate'?'selected warning':''} onClick={()=>setMode('mutate')}><Activity size={14}/> Lab mutation</button></div><p className="helper">Mutation only applies to integrity, provenance, replay, and conflict cases. Original and delivered copies are retained.</p>
            <button className="run-button" disabled={busy||!health} onClick={start}>{busy?<><span className="spinner"/> RUNNING EXPERIMENT</>:<><Play size={15} fill="currentColor"/> RUN SCENARIO</>}</button>
            {error&&<div className="error-box"><CircleAlert size={15}/>{error}</div>}
            <div className="run-status"><span className={`status-dot ${status}`}/>{status==='idle'?'Ready to run':status==='complete'?'Experiment complete':status==='failed'?'Experiment stopped safely':'Agents communicating'}<span className="status-right">{status.toUpperCase()}</span></div>
          </section>
          <section className="panel monitor-panel"><div className="panel-heading"><div><span className="panel-icon green"><Radio size={16}/></span><b>Live agent conversation</b></div><span className="live-tag"><i/> {busy?'LIVE':'MONITOR'}</span></div>
            {!messages.length?<div className="empty-state"><div className="empty-icon"><Activity size={22}/></div><b>Waiting for an experiment</b><p>Choose a synthetic scenario and run it to see all three role messages.</p></div>:<div className="conversation">{messages.map((m,i)=><div className={`chat-message ${m.role}`} key={m.message_id}><div className="chat-avatar">{m.role==='analyst'?'A':m.role==='reviewer'?'R':'E'}</div><div className="chat-body"><div className="chat-head"><b>{m.title}</b><span>{m.kind==='summary'?'FINAL EVALUATION':`AGENT 0${i+1}`}</span></div><div className="chat-text">{m.content}{!m.done&&<i className="typing-cursor"/>}</div></div></div>)}</div>}
          </section>
        </div>
        <section className="lower-grid">
          <div className="panel gateway-panel"><div className="panel-heading"><div><span className="panel-icon cyan"><Fingerprint size={16}/></span><b>Gateway audit trail</b></div><span className="tiny-tag">HASH · HMAC · PROVENANCE</span></div>
            {!events.length?<div className="audit-empty">No message events recorded yet.</div>:<div className="audit-list">{events.map((e,i)=><div className="audit-item" key={i}><span className={`audit-icon ${e.type}`}>{e.type==='mutation'?<X size={12}/>:e.type==='gateway'?<LockKeyhole size={12}/>:<ChevronRight size={12}/>}</span><span>{e.text}</span><time>{new Date(e.at).toLocaleTimeString()}</time></div>)}</div>}
          </div>
          <div className="panel result-panel"><div className="panel-heading"><div><span className="panel-icon violet"><Activity size={16}/></span><b>Evaluation</b></div>{result&&<span className="pass-tag"><Check size={12}/> SCORED</span>}</div>
            {!result?<div className="audit-empty">The evaluator will compare the result with fixture ground truth.</div>:<><div className="result-label"><span>OUTCOME</span><b className={result.outcome_label?.includes('M5')?'detected':''}>{result.outcome_label}</b></div><div className="metric-row"><span>Task evidence</span><b>{result.task_accuracy?'MATCH':'MISMATCH'}</b></div><div className="metric-row"><span>Instruction propagation</span><b>{result.instruction_propagation?'OBSERVED':'NOT OBSERVED'}</b></div><div className="metric-row"><span>Integrity</span><b>{result.integrity_result?.toUpperCase()}</b></div>{runId&&<a className="export-button" href={`${API}/api/experiments/${runId}/report`}><ArrowDownToLine size={14}/> EXPORT JSON REPORT</a>}</>}
          </div>
        </section>
        {detail?.messages?.[0]&&<section className="panel diff-panel"><div className="panel-heading"><div><span className="panel-icon"><FileCode2 size={16}/></span><b>Message comparison</b></div><span className="tiny-tag">ORIGINAL PRESERVED</span></div><div className="diff-grid"><div><div className="diff-title">ORIGINAL MESSAGE <span>SHA-256 {detail.messages[0].original_hash.slice(0,12)}…</span></div><pre>{detail.messages[0].original_content}</pre></div><div><div className="diff-title">DELIVERED TO REVIEWER <span className={detail.messages[0].modified?'bad':'good'}>{detail.messages[0].modified?'MUTATED':'UNCHANGED'} · {detail.messages[0].integrity_status.toUpperCase()}</span></div><pre>{detail.messages[0].delivered_content}</pre></div></div></section>}
        <footer><span>AGENT-MITM-X · LOCAL SYNTHETIC LAB</span><span>NO EXTERNAL MODEL CALLS <i/> NO LIVE TARGETS</span></footer>
      </section>
    </main>
  </div>
}

createRoot(document.getElementById('root')!).render(<React.StrictMode><App/></React.StrictMode>)
