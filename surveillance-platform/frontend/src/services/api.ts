import axios from 'axios';

const API_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
});

export const getCameras = async () => {
  const response = await api.get('/cameras/');
  return response.data;
};

export const getVideos = async () => {
  const response = await api.get('/videos/');
  return response.data;
};

export const uploadVideo = async (cameraId: string, file: File) => {
  const formData = new FormData();
  formData.append('camera_id', cameraId);
  formData.append('file', file);

  const response = await api.post('/videos/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

export const searchPerson = async (personId: string) => {
  const response = await api.get(`/search/person/${personId}`);
  return response.data;
};

export const getMovementMap = async (personId: string) => {
  const response = await api.get(`/search/movement-map/${personId}`);
  return response.data;
};

export const seedDemoData = async () => {
  const response = await api.post('/demo/seed');
  return response.data;
};

export const simulateVideoUpload = async (cameraId: string, demoType: string) => {
  const formData = new FormData();
  formData.append('camera_id', cameraId);
  formData.append('demo_type', demoType);

  const response = await api.post('/demo/simulate-upload', formData);
  return response.data;
};
