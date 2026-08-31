import re

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'r') as f:
    content = f.read()

# Replace the specific resume selection label structure
old_block = """                  <label className={`p-6 rounded-xl border-2 flex flex-col gap-4 cursor-pointer transition-all ${resumeMode === "specific" ? "border-blue-500 bg-blue-50/30" : "border-neutral-200 hover:border-neutral-300"}`}>
                    <div className="flex items-start gap-4">
                      <input type="radio" checked={resumeMode === "specific"} onChange={() => setResumeMode("specific")} className="mt-1" />
                      <div>
                        <div className="text-lg font-bold text-neutral-900">Specific Resume</div>
                        <div className="text-sm text-neutral-500 mt-1">Upload a tailored resume</div>
                      </div>
                    </div>
                    {resumeMode === "specific" && (
                      <div className="ml-8" onClick={e => e.preventDefault()}>
                        <UploadResume mode="analyze" onDataReceived={handleRunMatch} />
                      </div>
                    )}
                  </label>"""

new_block = """                  <div className={`p-6 rounded-xl border-2 flex flex-col gap-4 transition-all ${resumeMode === "specific" ? "border-blue-500 bg-blue-50/30" : "border-neutral-200 hover:border-neutral-300"}`}>
                    <label className="flex items-start gap-4 cursor-pointer">
                      <input type="radio" checked={resumeMode === "specific"} onChange={() => setResumeMode("specific")} className="mt-1" />
                      <div>
                        <div className="text-lg font-bold text-neutral-900">Specific Resume</div>
                        <div className="text-sm text-neutral-500 mt-1">Upload a tailored resume</div>
                      </div>
                    </label>
                    {resumeMode === "specific" && (
                      <div className="ml-8 pt-2">
                        <UploadResume mode="analyze" onDataReceived={handleRunMatch} />
                      </div>
                    )}
                  </div>"""

content = content.replace(old_block, new_block)

with open('frontend/src/components/student/workspace/OpportunitiesView.js', 'w') as f:
    f.write(content)
