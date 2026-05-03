import { useState } from 'react';

import { submitRCA } from '../api/client';


const CATS = [
  'Infrastructure Failure',
  'Configuration Error',
  'Dependency Failure',
  'Code Defect',
  'Capacity Issue',
  'Security Incident',
  'Human Error',
  'Unknown'
];


export default function RCAForm({
  incidentId,
  onClose
}) {

  const [form, setForm] = useState({
    start_time: '',
    end_time: '',
    root_cause_category: CATS[0],

    root_cause: '',
    fix_applied: '',
    prevention_steps: ''
  });

  const [result, setResult] = useState(null);

  const [error, setError] = useState(null);


  const set = (key) => (e) => {
    setForm({
      ...form,
      [key]: e.target.value
    });
  };


  const submit = async () => {

    try {

      const response = await submitRCA(
        incidentId,
        form
      );

      setResult(response.data);

      setError(null);

    } catch (e) {

      setError(
        e.response?.data?.detail || 'Failed'
      );
    }
  };


  return (
    <div className='rca-form'>

      <h2>Root Cause Analysis</h2>

      <label>Start Time</label>

      <input
        type='datetime-local'
        onChange={set('start_time')}
      />


      <label>End Time</label>

      <input
        type='datetime-local'
        onChange={set('end_time')}
      />


      <label>Category</label>

      <select
        onChange={set('root_cause_category')}
      >

        {CATS.map((c) => (
          <option key={c}>
            {c}
          </option>
        ))}

      </select>


      <label>Root Cause</label>

      <textarea
        rows={3}
        onChange={set('root_cause')}
      />


      <label>Fix Applied</label>

      <textarea
        rows={3}
        onChange={set('fix_applied')}
      />


      <label>Prevention Steps</label>

      <textarea
        rows={3}
        onChange={set('prevention_steps')}
      />


      {error && (
        <p style={{ color: 'red' }}>
          {error}
        </p>
      )}


      {result && (
        <p style={{ color: 'green' }}>
          MTTR: {result.mttr_minutes} min
        </p>
      )}


      <button onClick={submit}>
        Submit RCA
      </button>

      <button onClick={onClose}>
        Cancel
      </button>

    </div>
  );
}
