import React, { useState } from "react";
import API from "../services/api";

export default function UploadResume({ onUploaded }) {
  const [file, setFile] = useState(null);
  const [name, setName] = useState("");

  async function handleUpload(e) {
    e.preventDefault();
    if (!file) return alert("Choose a file");
    const formData = new FormData();
    formData.append("file", file);
    formData.append("name", name || "Student");
    const res = await API.post("/upload_resume", formData, { headers: { "Content-Type": "multipart/form-data" }});
    onUploaded(res.data);
  }

  return (
    <div>
      <h3>Upload Resume (PDF/DOCX)</h3>
      <form onSubmit={handleUpload}>
        <div style={{marginBottom:10}}>
          <input type="text" placeholder="Your name" onChange={e=>setName(e.target.value)} />
        </div>
        <div style={{marginBottom:10}}>
          <input type="file" onChange={e=>setFile(e.target.files[0])} />
        </div>
        <button type="submit">Upload</button>
      </form>
    </div>
  );
}