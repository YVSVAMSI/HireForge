import React from "react";
import PreparationView from "../components/student/workspace/PreparationView";

export default function Preparation() {
  return (
    <div className="min-h-screen bg-neutral-50">
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-neutral-900 mb-1">
            Job Preparation &amp; AI Mentor
          </h1>
          <p className="text-neutral-600 text-sm">
            Study your job-specific skill gaps, track roadmap progress, and learn with the AI Mentor.
          </p>
        </div>
        <PreparationView />
      </div>
    </div>
  );
}
