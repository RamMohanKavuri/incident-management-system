import { useState } from 'react';

import LiveFeed from './components/LiveFeed';
import IncidentDetail from './components/IncidentDetail';
import RCAForm from './components/RCAForm';


export default function App() {

  const [selectedId, setSelectedId] =
    useState(null);

  const [rcaId, setRcaId] =
    useState(null);


  return (
    <div className='app'>

      <header>
        <h1>
          Incident Management System
        </h1>
      </header>


      <main>

        <LiveFeed
          onSelect={setSelectedId}
        />

        <IncidentDetail
          id={selectedId}
          onRCAOpen={setRcaId}
        />

      </main>


      {rcaId && (

        <div className='modal'>

          <RCAForm
            incidentId={rcaId}
            onClose={() => setRcaId(null)}
          />

        </div>
      )}

    </div>
  );
}
