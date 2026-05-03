import { useState } from 'react'
import LiveFeed from './components/LiveFeed.jsx'
import IncidentDetail from './components/IncidentDetail.jsx'
import RCAForm from './components/RCAForm.jsx'

export default function App() {
  const [selectedId, setSelectedId] = useState(null)
  const [rcaId, setRcaId] = useState(null)

  return (
    <div style={{fontFamily:'Arial', padding:'20px', background:'#f5f5f5', minHeight:'100vh'}}>
      <header style={{background:'#1a1a2e', color:'white', padding:'15px 20px', 
                      borderRadius:'8px', marginBottom:'20px', 
                      display:'flex', justifyContent:'space-between', alignItems:'center'}}>
        <h1 style={{margin:0, color:'#e74c3c'}}>🚨 Incident Management System</h1>
        <span style={{color:'#2ecc71', fontWeight:'bold'}}>● LIVE</span>
      </header>

      <div style={{display:'flex', gap:'20px'}}>
        <div style={{flex:1}}>
          <LiveFeed onSelect={setSelectedId} />
        </div>
        <div style={{flex:2}}>
          <IncidentDetail id={selectedId} onRCAOpen={setRcaId} />
        </div>
      </div>

      {rcaId && (
        <div style={{position:'fixed', top:0, left:0, right:0, bottom:0,
                     background:'rgba(0,0,0,0.5)', display:'flex',
                     alignItems:'center', justifyContent:'center', zIndex:1000}}>
          <RCAForm incidentId={rcaId} onClose={() => setRcaId(null)} />
        </div>
      )}
    </div>
  )
}
