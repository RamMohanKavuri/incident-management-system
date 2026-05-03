import { useEffect, useState } from 'react'
import axios from 'axios'

const SEV_COLOR = { P0:'#e74c3c', P1:'#e67e22', P2:'#f1c40f' }
const STS_COLOR = { OPEN:'#e74c3c', INVESTIGATING:'#e67e22', RESOLVED:'#2ecc71', CLOSED:'#95a5a6' }

const timeAgo = (dateStr) => {
  if (!dateStr) return ''
  const diff = Math.floor((new Date() - new Date(dateStr)) / 1000)
  if (diff < 60) return `${diff}s ago`
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`
  return `${Math.floor(diff / 3600)}h ago`
}

export default function LiveFeed({ onSelect }) {
  const [incidents, setIncidents] = useState([])
  const [selectedId, setSelectedId] = useState(null)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const r = await axios.get('http://localhost:8000/api/incidents/')
        setIncidents(r.data)
      } catch(e) { console.error(e) }
    }
    fetchData()
    const t = setInterval(fetchData, 3000)
    return () => clearInterval(t)
  }, [])

  const handleSelect = (id) => {
    setSelectedId(id)
    onSelect(id)
  }

  return (
    <div style={{background:'white', borderRadius:'8px', padding:'15px',
                 boxShadow:'0 2px 4px rgba(0,0,0,0.1)'}}>
      <h2 style={{margin:'0 0 15px', color:'#1a1a2e'}}>⚡ Active Incidents</h2>
      {incidents.length === 0 && (
        <p style={{color:'#95a5a6', textAlign:'center', padding:'20px'}}>
          No active incidents 🎉
        </p>
      )}
      {incidents.map(inc => (
        <div key={inc.id} onClick={() => handleSelect(inc.id)}
          style={{
            border: selectedId === inc.id ? '2px solid #e74c3c' : '1px solid #eee',
            borderRadius:'6px', padding:'10px', marginBottom:'10px',
            cursor:'pointer',
            background: selectedId === inc.id ? '#fff5f5' : '#fafafa',
            transition:'all 0.2s'
          }}>
          <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
            <span style={{
              background: SEV_COLOR[inc.severity], color:'white',
              padding:'2px 8px', borderRadius:'4px',
              fontWeight:'bold', fontSize:'12px'
            }}>
              {inc.severity}
            </span>
            <span style={{color: STS_COLOR[inc.status], fontWeight:'bold', fontSize:'12px'}}>
              {inc.status}
            </span>
          </div>

          <p style={{margin:'8px 0 4px', fontWeight:'bold', color:'#1a1a2e'}}>
            {inc.component_id}
          </p>

          <div style={{display:'flex', justifyContent:'space-between', alignItems:'center'}}>
            <p style={{margin:0, color:'#7f8c8d', fontSize:'12px'}}>
              {inc.component_type} · 📡 {inc.signal_count} signals
            </p>
            <p style={{margin:0, color:'#bdc3c7', fontSize:'11px'}}>
              🕐 {timeAgo(inc.created_at)}
            </p>
          </div>
        </div>
      ))}

      <div style={{marginTop:'10px', padding:'8px', background:'#f8f9fa',
                   borderRadius:'6px', fontSize:'11px', color:'#95a5a6',
                   textAlign:'center'}}>
        🔄 Auto-refreshing every 3 seconds
      </div>
    </div>
  )
}