import axios from "axios";

const API = axios.create({ baseURL: process.env.REACT_APP_API_URL || "http://localhost:8000/api" });

API.interceptors.request.use((config) => {
  const resumeId = localStorage.getItem("resume_id");
  if (resumeId) {
    config.headers["X-Resume-Id"] = resumeId;
  }
  return config;
});

export default API;
