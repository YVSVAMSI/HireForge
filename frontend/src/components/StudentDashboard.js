import React, { useState } from "react";

export default function StudentDashboard({ profile }) {
  const [activeTab, setActiveTab] = useState("overview");
  
  if(!profile) return <div>No student profile yet. Upload a resume first.</div>;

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

  const renderRecommendations = () => {
    if (!profile.recommendations) return <div>No recommendations available yet.</div>;
    
    const rec = profile.recommendations;
    
    return (
      <div>
        <h4>Personalized Learning Path</h4>
        <div style={{padding: '15px', backgroundColor: '#f8f9fa', borderRadius: '8px', marginBottom: '20px'}}>
          <strong>Status:</strong> {rec.status === 'complete' ? '🎉 All skills covered!' : '📚 Learning needed'}
          {rec.missing_skills && (
            <div style={{marginTop: '10px'}}>
              <strong>Missing Skills:</strong>
              <div style={{display: 'flex', flexWrap: 'wrap', gap: '5px', marginTop: '5px'}}>
                {rec.missing_skills.map((skill, idx) => (
                  <span key={idx} style={{padding: '2px 6px', backgroundColor: '#ffebee', borderRadius: '3px', fontSize: '0.9em'}}>
                    {skill}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>

        {rec.learning_path && (
          <div>
            <h5>Recommended Learning Path</h5>
            {Object.entries(rec.learning_path).map(([level, resources]) => (
              <div key={level} style={{marginBottom: '15px'}}>
                <h6 style={{textTransform: 'capitalize', color: '#666'}}>{level} Level</h6>
                {resources.map((resource, idx) => (
                  <div key={idx} style={{padding: '10px', border: '1px solid #ddd', borderRadius: '4px', marginBottom: '8px'}}>
                    <strong>{resource.title}</strong> ({resource.platform})
                    <div style={{fontSize: '0.9em', color: '#666'}}>
                      Skills: {resource.skills.join(', ')} | Duration: {resource.duration_hours}h | Cost: ${resource.cost}
                    </div>
                    {resource.url && (
                      <a href={resource.url} target="_blank" rel="noopener noreferrer" style={{fontSize: '0.8em'}}>
                        View Course →
                      </a>
                    )}
                  </div>
                ))}
              </div>
            ))}
          </div>
        )}

        {rec.workshop_recommendations && rec.workshop_recommendations.length > 0 && (
          <div>
            <h5>Recommended Workshops</h5>
            {rec.workshop_recommendations.map((workshop, idx) => (
              <div key={idx} style={{padding: '10px', border: '1px solid #ddd', borderRadius: '4px', marginBottom: '8px'}}>
                <strong>{workshop.name}</strong>
                <div style={{fontSize: '0.9em', color: '#666'}}>
                  Skills: {workshop.skills.join(', ')} | Duration: {workshop.duration_hours}h | Cost: ${workshop.cost}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    );
  };

  return (
    <div>
      <h3>Student Report for {profile.name}</h3>
      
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
        <button 
          onClick={() => setActiveTab("recommendations")} 
          style={{
            padding: '8px 16px', 
            backgroundColor: activeTab === "recommendations" ? '#2196F3' : '#f5f5f5',
            color: activeTab === "recommendations" ? 'white' : 'black',
            border: 'none',
            borderRadius: '4px',
            cursor: 'pointer'
          }}
        >
          Recommendations
        </button>
      </div>

      {activeTab === "overview" && renderOverview()}
      {activeTab === "skills" && renderSkills()}
      {activeTab === "recommendations" && renderRecommendations()}
    </div>
  );
}