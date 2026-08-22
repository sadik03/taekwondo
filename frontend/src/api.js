/**
 * API service for communicating with the backend
 */
import axios from 'axios';

const API_BASE_URL = '/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 300000, // 5 minutes for long video processing
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Health check
 */
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

/**
 * Upload a video file
 * @param {File} file - Video file to upload
 * @param {Function} onUploadProgress - Progress callback
 * @returns {Promise} Response with job_id
 */
export const uploadVideo = async (file, onUploadProgress) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
    onUploadProgress: (progressEvent) => {
      if (onUploadProgress) {
        const percentCompleted = Math.round(
          (progressEvent.loaded * 100) / progressEvent.total
        );
        onUploadProgress(percentCompleted);
      }
    },
  });

  return response.data;
};

/**
 * Start processing a video
 * @param {string} jobId - Job ID from upload
 * @returns {Promise} Response with processing status
 */
export const startProcessing = async (jobId) => {
  const response = await api.post(`/process/${jobId}`);
  return response.data;
};

/**
 * Get processing status
 * @param {string} jobId - Job ID
 * @returns {Promise} Response with current status and progress
 */
export const getStatus = async (jobId) => {
  const response = await api.get(`/status/${jobId}`);
  return response.data;
};

/**
 * Get analysis results
 * @param {string} jobId - Job ID
 * @returns {Promise} Response with analysis results
 */
export const getResults = async (jobId) => {
  const response = await api.get(`/results/${jobId}`);
  return response.data;
};

/**
 * Get download URL for annotated video
 * @param {string} jobId - Job ID
 * @returns {string} Download URL
 */
export const getDownloadUrl = (jobId) => {
  return `/api/download/${jobId}`;
};

/**
 * Get video URL for playback
 * @param {string} jobId - Job ID
 * @returns {string} Video URL
 */
export const getVideoUrl = (jobId) => {
  return `/results/${jobId}_annotated.mp4`;
};

/**
 * Delete a job
 * @param {string} jobId - Job ID
 * @returns {Promise} Response
 */
export const deleteJob = async (jobId) => {
  const response = await api.delete(`/jobs/${jobId}`);
  return response.data;
};

/**
 * List all jobs
 * @returns {Promise} Response with all jobs
 */
export const listJobs = async () => {
  const response = await api.get('/jobs');
  return response.data;
};

export default api;
