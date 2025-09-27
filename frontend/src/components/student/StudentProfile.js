import React, { useState } from "react";

export default function StudentProfile({ profile, onNewUpload }) {
  const [activeTab, setActiveTab] = useState("overview");

  const renderOverview = () => (
    <div>
      <div style={{display: 'flex', gap: '20px', marginBottom: '20px'}}>
        <div style={{flex: 1, padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
          <h4>ATS Score</h4>
          <div style={{fontSize: '2em', fontWeight: 'bold', color: profile.ats.score >= 70 ? 'green' : profile.ats.score >= 50 ? 'orange' : 'red'}}>
            {profile.ats.score}/100
          </div>
          <div style={{fontSize: '0.9em', color: '#666'}}>
            {profile.ats.score >= 70 ? 'Excellent' : profile.ats.score >= 50 ? 'Good' : 'Needs Improvement'}
          </div>
        </div>
        <div style={{flex: 1, padding: '15px', border: '1px solid #ddd', borderRadius: '8px'}}>
          <h4>Skills Extracted</h4>
          <div style={{fontSize: '2em', fontWeight: 'bold', color: '#2196F3'}}>
            {profile.extracted.length}
          </div>
          <div style={{fontSize: '0.9em', color: '#666'}}>
            {profile.extracted.filter(s => s.category === 'TECHNICAL').length} Technical, {profile.extracted.filter(s => s.category === 'SOFT').length} Soft Skills
          </div>
        </div>
      </div>

      <div style={{marginBottom: '20px'}}>
        <h4>ATS Analysis Breakdown</h4>
        <div style={{display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '10px'}}>
          {Object.entries(profile.ats.breakdown || {}).map(([key, value]) => (
            <div key={key} style={{padding: '10px', backgroundColor: '#f5f5f5', borderRadius: '4px'}}>
              <div style={{fontSize: '0.9em', color: '#666'}}>{key.replace('_', ' ')}</div>
              <div style={{fontWeight: 'bold'}}>{value}</div>
            </div>
          ))}
        </div>
      </div>

      <div style={{marginBottom: '20px'}}>
        <h4>Suggestions for Improvement</h4>
        <ul style={{paddingLeft: '20px'}}>
          {profile.ats.suggestions.map((s, i) => <li key={i} style={{marginBottom: '5px'}}>{s}</li>)}
        </ul>
      </div>
    </div>
  );

  const renderSkills = () => (
    <div>
      <h4>Technical Skills</h4>
      <div style={{display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '20px'}}>
        {profile.extracted.filter(s => s.category === 'TECHNICAL').map((skill, idx) => (
          <span key={idx} style={{
            padding: '4px 8px', 
            backgroundColor: '#e3f2fd', 
            borderRadius: '4px',
            fontSize: '0.9em'
          }}>
            {skill.text} ({Math.round(skill.confidence * 100)}%)
          </span>
        ))}
      </div>

      <h4>Soft Skills</h4>
      <div style={{display: 'flex', flexWrap: 'wrap', gap: '8px', marginBottom: '20px'}}>
        {profile.extracted.filter(s => s.category === 'SOFT').map((skill, idx) => (
          <span key={idx} style={{
            padding: '4px 8px', 
            backgroundColor: '#f3e5f5', 
            borderRadius: '4px',
            fontSize: '0.9em'
          }}>
            {skill.text} ({Math.round(skill.confidence * 100)}%)
          </span>
        ))}
      </div>

      <h4>Projects & Experience</h4>
      <div style={{display: 'flex', flexWrap: 'wrap', gap: '8px'}}>
        {profile.extracted.filter(s => s.category === 'PROJECT').map((skill, idx) => (
          <span key={idx} style={{
            padding: '4px 8px', 
            backgroundColor: '#e8f5e8', 
            borderRadius: '4px',
            fontSize: '0.9em'
          }}>
            {skill.text}
          </span>
        ))}
      </div>
    </div>
  );


  return (
    <div>
      <div style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center',
        marginBottom: '20px',
        padding: '15px',
        backgroundColor: 'white',
        borderRadius: '8px',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
      }}>
        <h3>Student Report for {profile.name}</h3>
        {/* Only show upload button if profile was cleared */}
        {!profile.dataSentToAdmin && (
          <button 
            onClick={onNewUpload}
            style={{
              padding: '8px 16px',
              backgroundColor: '#4CAF50',
              color: 'white',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
          >
            Upload New Resume
          </button>
        )}
      </div>
      
      <div style={{marginBottom: '20px'}}>
        <button 
          onClick={() => setActiveTab("overview")} 
          style={{
            padding: '8px 16px', 
            marginRight: '10px', 
            backgroundColor: activeTab === "overview" ? '#2196F3' : '#f5f5f5',
            color: activeTab === "overview" ? 'white' : 'black',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          Overview
        </button>
        <button 
          onClick={() => setActiveTab("skills")} 
          style={{
            padding: '8px 16px', 
            marginRight: '10px', 
            backgroundColor: activeTab === "skills" ? '#2196F3' : '#f5f5f5',
            color: activeTab === "skills" ? 'white' : 'black',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          Skills Analysis
        </button>
      </div>

      <div style={{
        backgroundColor: 'white',
        padding: '20px',
        borderRadius: '8px',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
      }}>
        {activeTab === "overview" && renderOverview()}
        {activeTab === "skills" && renderSkills()}
      </div>
    </div>
  );
}
