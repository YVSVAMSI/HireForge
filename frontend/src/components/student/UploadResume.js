import React, { useState } from "react";
import API from "../../services/api";
import "../../styles/components/UploadResume.css";

export default function UploadResume({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");

  async function handleUpload(e) {
    e.preventDefault();
    setError("");
    
    if (!file) {
      setError("Please select a file to upload");
      return;
    }

    setIsUploading(true);

    try {
      // Get user name from localStorage
      const user = localStorage.getItem('user');
      const userData = user ? JSON.parse(user) : null;
      const userName = userData?.name || 'Unknown User';

      const formData = new FormData();
      formData.append("file", file);
      formData.append("name", userName);
      
      const res = await API.post("/upload_resume", formData, { 
        headers: { "Content-Type": "multipart/form-data" }
      });
      
      onUploaded(res.data);
    } catch (error) {
      setError("Upload failed. Please try again.");
      console.error("Upload error:", error);
    } finally {
      setIsUploading(false);
    }
  }

  return (
    <div className="upload-container">
      <div className="upload-header">
        <h3 className="upload-title">Upload Your Resume</h3>
        <p className="upload-subtitle">Upload your resume to get started with skill analysis</p>
      </div>
      
      <form className="upload-form" onSubmit={handleUpload}>
        <div className="form-group">
          <label className="form-label">Resume File (PDF or DOCX)</label>
          <div className="file-input-wrapper">
            <input 
              type="file" 
              id="resume-file"
              className="file-input"
              accept=".pdf,.docx,.doc"
              onChange={e => setFile(e.target.files[0])}
            />
            <label htmlFor="resume-file" className="file-input-label">
              <div className="file-icon">📄</div>
              <div className="file-text">
                {file ? file.name : 'Click to select file or drag and drop'}
              </div>
              <div className="file-subtext">
                Supported formats: PDF, DOCX, DOC (Max size: 10MB)
              </div>
            </label>
          </div>
          {file && (
            <div className="selected-file">
              <div className="file-info">
                <div className="file-name">{file.name}</div>
                <div className="file-size">{(file.size / 1024 / 1024).toFixed(2)} MB</div>
              </div>
              <button 
                type="button"
                className="remove-file"
                onClick={() => setFile(null)}
              >
                Remove
              </button>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        <button 
          type="submit" 
          className="submit-button"
          disabled={isUploading}
        >
          {isUploading && <div className="loading-spinner"></div>}
          {isUploading ? 'Analyzing Resume...' : 'Upload & Analyze Resume'}
        </button>
      </form>

      <div className="upload-info">
        <strong>What happens next?</strong>
        <ul>
          <li>Our AI will extract your skills and experience</li>
          <li>You'll get an ATS score and improvement suggestions</li>
          <li>Receive personalized learning recommendations</li>
          <li>View detailed skill analysis and gaps</li>
        </ul>
      </div>
    </div>
  );
}
