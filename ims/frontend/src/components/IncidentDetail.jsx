import { useEffect, useState } from 'react';

import {
  getIncident,
  transitionIncident
} from '../api/client';


export default function IncidentDetail({
  id,
  onRCAOpen
}) {

  const [inc, setInc] = useState(null);


  useEffect(() => {

    if (!id) return;

    getIncident(id)
      .then((response) => {
        setInc(response.data);
      });

  }, [id]);


  const advance = async () => {

    await transitionIncident(id);

    const response = await getIncident(id);

    setInc(response.data);
  };


  if (!inc) {
    return (
      <div>
        Select an incident from the list
      </div>
    );
  }


  return (
    <div className='detail'>

      <h2>{inc.component_id}</h2>

      <p>
        Type: {inc.component_type}
        {' | '}
        Severity: {inc.severity}
      </p>

      <p>
        Status:
        {' '}
        <strong>{inc.status}</strong>
      </p>

      <p>
        Signals: {inc.signal_count}
      </p>


      <div className='actions'>

        {inc.status !== 'CLOSED' &&
         inc.status !== 'RESOLVED' && (

          <button onClick={advance}>
            Advance State
          </button>
        )}


        {inc.status === 'RESOLVED' && (
          <>
            <button
              onClick={() => onRCAOpen(id)}
            >
              Submit RCA
            </button>

            <button onClick={advance}>
              Close Incident
            </button>
          </>
        )}

      </div>


      <h3>Raw Signals</h3>

      {inc.signals?.map((s) => (

        <div
          key={s.signal_id}
          className='signal-row'
        >

          <code>{s.timestamp}</code>

          {' — '}

          {s.error_code}

          {': '}

          {s.error_message}

        </div>
      ))}

    </div>
  );
}
