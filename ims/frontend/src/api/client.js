import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000'
});

export const getIncidents = () =>
  api.get('/api/incidents/');

export const getIncident = (id) =>
  api.get(`/api/incidents/${id}`);

export const transitionIncident = (id) =>
  api.patch(`/api/incidents/${id}/transition`);

export const submitRCA = (id, data) =>
  api.post(`/api/incidents/${id}/rca`, data);

export const ingestSignal = (data) =>
  api.post('/ingest/signal', data);
