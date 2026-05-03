import { useEffect, useState } from 'react'
import axios from 'axios'

export default function IncidentDetail({ id, onRCAOpen }) {
  const [inc, setInc] = useState(null)

  useEffect(() => {
    if (!id) return
    axios.get(`http://localhost:8000/api/incidents/${id}`).then(r => setInc(r.data))
  }, [id])

  const advance = async () => {
    try {
      await axios.patch(`http://localhost:8000/api/incidents/${id}/transition`)
      const r = await axios.get(`http://localhost:8000/api/incidents/${id}`)
      setInc(r.data)
    } catch(e) {
      alert(e.response?.data?.detail || 'Error transitioning')
    }
  }

  if (!inc) return (
    <div style={{background:'white', borderRadius:'8px', padding:'20px',
                 boxShadow:'0 2px 4px rgba(0,0,0,0.1)', color:'#95a5a6'}}>
      ← Select an incident to view details
    </div>
  )

  return (
    <div style={{background:'white', borderRadius:'8px', padding:'20px', boxShadow:'0 2px 4px rgba(0,0,0,0.1)'}}>
      <h2 style={{color:'#1a1a2e'}}>{inc.component_id}</h2>
      <p>Type: <strong>{inc.component_type}</strong> | Severity: <strong>{inc.severity}</strong></p>
      <p>Status: <strong style={{color:'#e74c3c'}}>{inc.status}</strong></p>
      <p>Total Signals: <strong>{inc.signal_count}</strong></p>

      <div style={{margin:'15px 0'}}>
        {inc.status !== 'CLOSED' && inc.status !== 'RESOLVED' && (
          <button onClick={advance}
            style={{background:'#3498db', color:'white', border:'none',
                    padding:'8px 16px', borderRadius:'4px', cursor:'pointer', marginRight:'10px'}}>
            ▶ Advance State
          </button>
        )}
        {inc.status === 'RESOLVED' && (
          <>
            <button onClick={() => onRCAOpen(id)}
              style={{background:'#e67e22', color:'white', border:'none',
                      padding:'8px 16px', borderRadius:'4px', cursor:'pointer', marginRight:'10px'}}>
              📝 Submit RCA
            </button>
            <button onClick={advance}
              style={{background:'#2ecc71', color:'white', border:'none',
                      padding:'8px 16px', borderRadius:'4px', cursor:'pointer'}}>
              🔒 Close Incident
            </button>
          </>
        )}
      </div>

      <h3>Raw Signals (last 100)</h3>
      <div style={{maxHeight:'300px', overflowY:'auto'}}>
        {inc.signals?.length === 0 && <p style={{color:'#95a5a6'}}>No signals yet</p>}
        {inc.signals?.map(s => (
          <div key={s.signal_id} style={{borderBottom:'1px solid #eee', padding:'6px 0', fontSize:'13px'}}>
            <code style={{color:'#7f8c8d'}}>{s.timestamp}</code>
            <span style={{marginLeft:'8px'}}>{s.error_code}: {s.error_message}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
