import React, { useState, useEffect } from "react";
import OverviewView from "./workspace/OverviewView";
import OpportunitiesView from "./workspace/OpportunitiesView";
import ApplicationsView from "./workspace/ApplicationsView";
import PreparationView from "./workspace/PreparationView";
import ProgressView from "./workspace/ProgressView";

import client from "../../api/client";

export default function StudentDashboard() {
  const [profile, setProfile] = useState(null);
  const [activeTab, setActiveTab] = useState("overview");
  const [prepJobId, setPrepJobId] = useState(null);
  const [toast, setToast] = useState({ show: false, message: "", type: "info" });

  const [jobs, setJobs] = useState([]);
  const [applications, setApplications] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [showNotifications, setShowNotifications] = useState(false);

  const showToast = (message, type = "info") => {
    setToast({ show: true, message, type });
    setTimeout(() => setToast({ show: false, message: "", type: "info" }), 4000);
  };

  useEffect(() => {
    fetchProfileData();
    fetchJobs();
    fetchApplications();
    fetchNotifications();
  }, []);

  const fetchProfileData = async () => {
    try {
      const res = await client.get(`/student/me`);
      if (res.status === 200) {
        setProfile(res.data);
      } else {
        showToast("Failed to fetch student profile", "error");
      }
    } catch (err) {
      showToast("Error connecting to server", "error");
    }
  };

  const fetchJobs = async () => {
    try {
      const res = await client.get(`/jobs/feed`);
      if (res.status === 200) {
        setJobs(res.data || []);
      }
    } catch (err) {
      console.error("Failed to fetch jobs", err);
    }
  };

  const fetchApplications = async () => {
    try {
      const res = await client.get(`/applications/me`);
      if (res.status === 200) {
        const normalized = (res.data || []).map((app) => ({
          ...app,
          jobId: app.job_id,
          dateApplied: (app.created_at || "").split("T")[0] || new Date().toISOString().split("T")[0],
          resumeUsed: app.resume_mode,
          fitScore: Math.round(app.match_score ?? app.ats_score ?? 0),
          missingSkills: app.missing_skills || [],
        }));
        setApplications(normalized);
      }
    } catch (err) {
      console.error("Failed to fetch applications", err);
    }
  };

  const fetchNotifications = async () => {
    try {
      const res = await client.get(`/notifications`);
      if (res.status === 200) {
        setNotifications(res.data.notifications || []);
        setUnreadCount(res.data.unread_count || 0);
      }
    } catch (err) {
      console.error("Failed to fetch notifications", err);
    }
  };

  const handleMarkNotificationRead = async (notif) => {
    try {
      if (!notif.read) {
        await client.patch(`/notifications/${notif.id}/read`);
        setNotifications((prev) =>
          prev.map((n) => (n.id === notif.id ? { ...n, read: true } : n))
        );
        setUnreadCount((prev) => Math.max(0, prev - 1));
      }
      setShowNotifications(false);
      if (notif.type === "new_eligible_drive") {
        setActiveTab("opportunities");
      } else if (notif.type === "round_update") {
        setActiveTab("applications");
      }
    } catch (err) {
      console.error("Failed to mark notification read", err);
    }
  };

  return (
    <div className="w-full flex flex-col font-sans">
      {toast.show && (
        <div className="mb-3 px-4 py-2.5 rounded-lg bg-neutral-900 text-white text-xs font-medium">
          {toast.message}
        </div>
      )}

      {/* Secondary Navigation & Notifications Bell */}
      <div className="flex items-center justify-between border-b border-neutral-200 w-full gap-4">
        <nav className="flex gap-2 sm:gap-5 overflow-x-auto pb-[-1px]">
          {[
            { id: "overview", label: "Overview" },
            { id: "opportunities", label: "Opportunities" },
            { id: "applications", label: "Applications" },
            { id: "preparation", label: "Preparation" },
            { id: "progress", label: "Progress" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`relative py-4 px-2 text-sm font-bold whitespace-nowrap transition-colors ${
                activeTab === tab.id
                  ? "text-neutral-900 border-b-2 border-neutral-900"
                  : "text-neutral-500 hover:text-neutral-900"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>

        <div className="relative shrink-0">
          <button
            type="button"
            onClick={() => {
              setShowNotifications((prev) => !prev);
              fetchNotifications();
            }}
            aria-label="Notifications"
            className="relative p-2 rounded-full border border-neutral-200 bg-white hover:bg-neutral-50 transition-colors"
          >
            <svg width="18" height="18" fill="none" stroke="currentColor" strokeWidth="2" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 min-w-[18px] h-[18px] px-1 rounded-full bg-rose-600 text-white text-[10px] font-bold flex items-center justify-center">
                {unreadCount}
              </span>
            )}
          </button>

          {showNotifications && (
            <div className="absolute right-0 mt-2 w-80 sm:w-96 bg-white border border-neutral-200 rounded-xl shadow-xl z-50 overflow-hidden">
              <div className="px-4 py-3 border-b border-neutral-100 flex items-center justify-between bg-neutral-50">
                <span className="text-xs font-bold uppercase tracking-wider text-neutral-700">
                  Notifications ({unreadCount} unread)
                </span>
                <button
                  type="button"
                  onClick={() => setShowNotifications(false)}
                  className="text-xs text-neutral-500 hover:text-neutral-900"
                >
                  Close
                </button>
              </div>
              <div className="max-h-80 overflow-y-auto divide-y divide-neutral-100">
                {notifications.length === 0 ? (
                  <div className="p-6 text-center text-sm text-neutral-500">
                    No notifications yet.
                  </div>
                ) : (
                  notifications.map((notif) => (
                    <button
                      key={notif.id}
                      type="button"
                      onClick={() => handleMarkNotificationRead(notif)}
                      className={`w-full text-left p-4 hover:bg-neutral-50 transition-colors flex gap-3 items-start ${
                        notif.read ? "opacity-70 bg-white" : "bg-[#E6FAFA]/40"
                      }`}
                    >
                      <span
                        className={`mt-1.5 w-2 h-2 rounded-full shrink-0 ${
                          notif.read ? "bg-neutral-300" : "bg-[#008080]"
                        }`}
                      />
                      <div className="flex-1 min-w-0">
                        <div className="text-xs font-bold text-neutral-900">
                          {notif.title}
                        </div>
                        <div className="text-xs text-neutral-600 mt-1">
                          {notif.message}
                        </div>
                      </div>
                    </button>
                  ))
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Main Content Area */}
      <main className="w-full pt-4 pb-12">
        {activeTab === "overview" && (
          <OverviewView
            profile={profile}
            applications={applications}
            setActiveTab={setActiveTab}
            onPrepareJob={(jobId) => {
              if (jobId) setPrepJobId(jobId);
              setActiveTab("preparation");
            }}
          />
        )}

        {activeTab === "opportunities" && (
          <OpportunitiesView
            jobs={jobs}
            applications={applications}
            onApplicationSubmitted={async () => {
              await Promise.all([fetchApplications(), fetchJobs()]);
            }}
            setActiveTab={setActiveTab}
          />
        )}

        {activeTab === "applications" && (
          <ApplicationsView applications={applications} />
        )}

        {activeTab === "preparation" && (
          <PreparationView initialJobId={prepJobId} />
        )}

        {activeTab === "progress" && (
          <ProgressView applications={applications} />
        )}
      </main>
    </div>
  );
}
