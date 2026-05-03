import { useState } from 'react'
import axios from 'axios'

const CATS = ['Infrastructure Failure','Configuration Error','Dependency Failure',
  'Code Defect','Capacity Issue','Security Incident','Human Error','Unknown']

export default function RCAForm({ incidentId, onClose }) {
  const [form, setForm] = useState({
    start_time:'', end_time:'', root_cause_category: CATS[0],
    root_cause:'', fix_applied:'', prevention_steps:''
  })
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const set = k => e => setForm({...form, [k]: e.target.value})

  const submit = async () => {
    setError(null)
    setResult(null)
    if (!form.start_time || !form.end_time) {
      setError('Please fill in Start Time and End Time')
      return
    }
    if (!form.root_cause || !form.fix_applied || !form.prevention_steps) {
      setError('Please fill in all text fields')
      return
    }
    setLoading(true)
    try {
      const payload = {
        ...form,
        start_time: new Date(form.start_time).toISOString(),
        end_time: new Date(form.end_time).toISOString(),
      }
      const r = await axios.post(
        `http://localhost:8000/api/incidents/${incidentId}/rca`,
        payload
      )
      setResult(r.data)
    } catch(e) {
      setError(e.response?.data?.detail || 'Submission failed')
    } finally {
      setLoading(false)
    }
  }

  const inputStyle = {
    width:'100%', padding:'8px', margin:'4px 0 12px',
    borderRadius:'4px', border:'1px solid #ddd', boxSizing:'border-box',
    fontSize:'14px'
  }

  return (
    <div style={{background:'white', borderRadius:'8px', padding:'25px',
                 width:'500px', maxHeight:'80vh', overflowY:'auto',
                 boxShadow:'0 4px 20px rgba(0,0,0,0.3)'}}>
      <h2 style={{color:'#1a1a2e', marginTop:0}}>
        📝 Root Cause Analysis
      </h2>
      <p style={{color:'#7f8c8d', fontSize:'13px', marginTop:'-10px'}}>
        Incident ID: {incidentId}
      </p>

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Incident Start Time</label>
      <input type="datetime-local" style={inputStyle}
        onChange={set('start_time')} />

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Incident End Time</label>
      <input type="datetime-local" style={inputStyle}
        onChange={set('end_time')} />

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Root Cause Category</label>
      <select style={inputStyle} onChange={set('root_cause_category')}>
        {CATS.map(c => <option key={c} value={c}>{c}</option>)}
      </select>

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Root Cause</label>
      <textarea rows={3} style={inputStyle} onChange={set('root_cause')}
        placeholder="What caused the incident?" />

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Fix Applied</label>
      <textarea rows={3} style={inputStyle} onChange={set('fix_applied')}
        placeholder="What was done to fix it?" />

      <label style={{fontWeight:'bold', fontSize:'13px'}}>Prevention Steps</label>
      <textarea rows={3} style={inputStyle} onChange={set('prevention_steps')}
        placeholder="How to prevent this in future?" />

      {error && (
        <p style={{color:'red', background:'#fff5f5', padding:'8px',
                   borderRadius:'4px', fontSize:'13px'}}>
          ❌ {error}
        </p>
      )}
      {result && (
        <p style={{color:'green', background:'#f0fff4', padding:'8px',
                   borderRadius:'4px', fontSize:'13px'}}>
          ✅ RCA Submitted! MTTR: <strong>{result.mttr_minutes} minutes</strong>
          <br/>You can now close the incident.
        </p>
      )}

      <div style={{display:'flex', gap:'10px', marginTop:'10px'}}>
        <button onClick={submit} disabled={loading}
          style={{background: loading ? '#95a5a6' : '#e74c3c',
                  color:'white', border:'none', padding:'10px 20px',
                  borderRadius:'4px', cursor: loading ? 'not-allowed' : 'pointer',
                  flex:1, fontSize:'14px', fontWeight:'bold'}}>
          {loading ? 'Submitting...' : 'Submit RCA'}
        </button>
        <button onClick={onClose}
          style={{background:'#95a5a6', color:'white', border:'none',
                  padding:'10px 20px', borderRadius:'4px',
                  cursor:'pointer', flex:1, fontSize:'14px'}}>
          Cancel
        </button>
      </div>
    </div>
  )
}