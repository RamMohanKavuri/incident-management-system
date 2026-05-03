import { useEffect, useState } from 'react';

import { getIncidents } from '../api/client';


const SEV = {
  P0: '#e74c3c',
  P1: '#e67e22',
  P2: '#f1c40f'
};

const STS = {
  OPEN: '#e74c3c',
  INVESTIGATING: '#e67e22',
  RESOLVED: '#2ecc71',
  CLOSED: '#95a5a6'
};


export default function LiveFeed({ onSelect }) {

  const [incidents, setIncidents] = useState([]);

  useEffect(() => {

    const fetchIncidents = async () => {

      try {
        const response = await getIncidents();

        setIncidents(response.data);

      } catch (e) {
        console.error(e);
      }
    };

    fetchIncidents();

    const timer = setInterval(
      fetchIncidents,
      3000
    );

    return () => clearInterval(timer);

  }, []);


  return (
    <div className='live-feed'>

      <h2>Active Incidents</h2>

      {incidents.length === 0 && (
        <p>No active incidents</p>
      )}

      {incidents.map((inc) => (

        <div
          key={inc.id}
          className='card'
          onClick={() => onSelect(inc.id)}
        >

          <span
            className='badge'
            style={{
              background: SEV[inc.severity]
            }}
          >
            {inc.severity}
          </span>

          <div>
            <strong>{inc.component_id}</strong>

            <span>
              {inc.component_type}
            </span>
          </div>

          <span
            style={{
              color: STS[inc.status]
            }}
          >
            {inc.status}
          </span>

          <span>
            {inc.signal_count} signals
          </span>

        </div>
      ))}
    </div>
  );
}
