import axios from 'axios';

// Replace with your local IP when testing on a physical device
// 10.0.2.2 is the special address for Android Emulator to access the host machine
const PHYSICAL_DEVICE_IP = '10.226.18.184';
const EMULATOR_IP = '10.0.2.2';
const BASE_URL = `http://${PHYSICAL_DEVICE_IP}:5000`; // Change to EMULATOR_IP if using emulator

const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 600000, // 10 minutes for heavy processing
});

export const uploadVideo = async (fileUri, fileName, fileType, onProgress) => {
  console.log(`>>> Starting upload to: ${BASE_URL}/upload-video`);
  console.log(`>>> File: ${fileName} (${fileType}), URI: ${fileUri}`);

  const formData = new FormData();
  formData.append('video', {
    uri: fileUri,
    name: fileName,
    type: fileType,
  });

  try {
    const response = await apiClient.post('/upload-video', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        if (onProgress) {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(percentCompleted);
        }
      },
    });
    console.log('>>> Upload successful:', response.data);
    return response.data;
  } catch (error) {
    console.error('>>> Upload API Error:', error.response ? error.response.data : error.message);
    if (error.code === 'ERR_NETWORK') {
      console.error(`>>> NETWORK ERROR: Cannot reach ${BASE_URL}. Check if backend is running on this IP and port.`);
    }
    throw error;
  }
};

export const startProcessing = async (taskId, dubLang, subLang) => {
  const response = await apiClient.post('/process-video', {
    task_id: taskId,
    dub_lang: dubLang,
    sub_lang: subLang,
  });
  return response.data;
};

export const getStatus = async (taskId) => {
  const response = await apiClient.get(`/status/${taskId}`);
  return response.data;
};

export const getDownloadUrl = (filename) => `${BASE_URL}/download/${filename}`;
