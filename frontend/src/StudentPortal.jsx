import { useEffect, useState } from "react";
import axios from "axios";
import {
  User, BookOpen, BriefcaseBusiness, Wallet,
  Bell, RefreshCw, Send, CheckCircle2, AlertCircle,
  ShieldCheck, LockKeyhole, Search, MessageCircle
} from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const styles = {
  card: {
    background: "#fff", border: "1px solid #e2e8f0",
    borderRadius: 16, padding: 22, marginBottom: 18
  },
  button: {
    background: "#4338ca", color: "#fff", border: 0,
    borderRadius: 9, padding: "11px 17px",
    fontWeight: 700, cursor: "pointer"
  },
  input: {
    width: "100%", padding: 12, border: "1px solid #cbd5e1",
    borderRadius: 9, marginTop: 7, marginBottom: 14,
    boxSizing: "border-box", font: "inherit"
  },
  muted: { color: "#64748b", fontSize: 14 },
  label: { fontWeight: 700, color: "#334155", fontSize: 14 }
};

export default function StudentPortal() {
  const [profile, setProfile] = useState(null);
  const [applications, setApplications] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [feeRequests, setFeeRequests] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [tab, setTab] = useState("overview");

  const [applicationForm, setApplicationForm] = useState({
    opportunity_type: "internship",
    opportunity_id: 1,
    opportunity_title: "",
    organization: "",
    external_url: ""
  });

  const [feeForm, setFeeForm] = useState({
    request_type: "Scholarship Fee Assistance",
    amount_requested: 10000,
    reason: ""
  });

  const [supportForm, setSupportForm] = useState({
    category: "Academic",
    message: ""
  });
  const [supportSubmitting, setSupportSubmitting] = useState(false);
  const [ticketCode, setTicketCode] = useState("");
  const [trackingCode, setTrackingCode] = useState("");
  const [trackingLoading, setTrackingLoading] = useState(false);
  const [trackedTicket, setTrackedTicket] = useState(null);

  const loadPortal = async () => {
    setLoading(true);
    setError("");
    try {
      const [me, apps, notices, fees] = await Promise.all([
        axios.get(`${API}/student-portal/me`),
        axios.get(`${API}/student-portal/applications`),
        axios.get(`${API}/student-portal/notifications`),
        axios.get(`${API}/student-portal/fee-support`)
      ]);

      setProfile(me.data);
      setApplications(Array.isArray(apps.data) ? apps.data : []);
      setNotifications(Array.isArray(notices.data) ? notices.data : []);
      setFeeRequests(Array.isArray(fees.data) ? fees.data : []);
    } catch (err) {
      setError(err.response?.data?.detail || "Unable to load Student Portal.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPortal();
  }, []);

  const submitApplication = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");

    try {
      await axios.post(`${API}/student-portal/applications`, {
        opportunity_title: applicationForm.opportunity_title,
        opportunity_type:
          applicationForm.opportunity_type.toLowerCase() === "internship"
            ? "Internship"
            : "Scholarship",
        organization: applicationForm.organization || null,
        source_url: applicationForm.external_url || null,
        notes: "Added through Student Portal"
      });

      setMessage("Application added successfully.");
      setApplicationForm({
        opportunity_type: "internship",
        opportunity_id: 1,
        opportunity_title: "",
        organization: "",
        external_url: ""
      });
      await loadPortal();
    } catch (err) {
      setError(err.response?.data?.detail || "Application could not be added.");
    }
  };

  const submitFeeRequest = async (e) => {
    e.preventDefault();
    setMessage("");
    setError("");
    try {
      await axios.post(`${API}/student-portal/fee-support`, {
        ...feeForm,
        amount_requested: Number(feeForm.amount_requested)
      });
      setMessage("Fee support request submitted successfully.");
      setFeeForm({
        request_type: "Scholarship Fee Assistance",
        amount_requested: 10000,
        reason: ""
      });
      await loadPortal();
    } catch (err) {
      setError(err.response?.data?.detail || "Fee support request failed.");
    }
  };

  const markRead = async (id) => {
    try {
      await axios.patch(`${API}/student-portal/notifications/${id}/read`);
      await loadPortal();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not update notification.");
    }
  };

  const submitConfidentialSupport = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    setTicketCode("");
    setTrackedTicket(null);
    setSupportSubmitting(true);

    try {
      const response = await axios.post(
        `${API}/confidential-support/submit`,
        supportForm
      );

      setTicketCode(response.data.ticket_code || "");
      setSupportForm({ category: "Academic", message: "" });
      setMessage("Your confidential message has been submitted.");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Your message could not be submitted. Please try again."
      );
    } finally {
      setSupportSubmitting(false);
    }
  };

  const trackSupportTicket = async (e) => {
    e.preventDefault();
    setError("");
    setMessage("");
    setTrackedTicket(null);
    setTrackingLoading(true);

    try {
      const code = trackingCode.trim();
      const response = await axios.get(
        `${API}/confidential-support/track/${encodeURIComponent(code)}`
      );
      setTrackedTicket(response.data);
    } catch (err) {
      setError(
        err.response?.status === 404
          ? "Ticket not found. Please check your Ticket Code."
          : err.response?.data?.detail || "Unable to track this ticket."
      );
    } finally {
      setTrackingLoading(false);
    }
  };

  const tabs = [
    ["overview", "Overview"],
    ["applications", "My Applications"],
    ["fees", "Fee Support"],
    ["notifications", "Notifications"],
    ["confidential", "Confidential Support"]
  ];

  if (loading) {
    return <section style={styles.card}>Loading your Student Portal...</section>;
  }

  const student = profile?.student || {};
  const academic = profile?.academic || {};
  const summary = profile?.summary || {};

  return (
    <section style={{ padding: "8px 0 30px" }}>
      <div style={{ marginBottom: 24 }}>
        <p style={{ color: "#4f46e5", fontWeight: 800, fontSize: 12 }}>
          STUDENT SELF-SERVICE
        </p>
        <h1 style={{ margin: "5px 0", color: "#0f172a" }}>My Student Portal</h1>
        <p style={{ color: "#64748b" }}>
          Your academic profile, applications and student support in one place.
        </p>
        <button style={styles.button} onClick={loadPortal}>
          <RefreshCw size={15} style={{ verticalAlign: "middle", marginRight: 7 }} />
          Refresh Portal
        </button>
      </div>

      {error && (
        <div style={{ ...styles.card, color: "#b91c1c" }}>
          <AlertCircle size={17} /> {String(error)}
        </div>
      )}
      {message && (
        <div style={{ ...styles.card, color: "#047857" }}>
          <CheckCircle2 size={17} /> {message}
        </div>
      )}

      <div style={{ display: "flex", flexWrap: "wrap", gap: 9, marginBottom: 20 }}>
        {tabs.map(([key, label]) => (
          <button key={key} onClick={() => setTab(key)} style={{
            ...styles.button,
            background: tab === key ? "#4338ca" : "#e2e8f0",
            color: tab === key ? "#fff" : "#334155"
          }}>
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" && <>
        <div style={styles.card}>
          <h2><User size={19} /> Welcome, {student.name || "Student"}</h2>
          <p><b>Student ID:</b> {student.student_id || "-"}</p>
          <p><b>Email:</b> {student.email || "-"}</p>
          <p><b>Department:</b> {student.department || "-"}</p>
          <p><b>Semester:</b> {student.semester ?? "-"}</p>
        </div>

        <div style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit,minmax(145px,1fr))",
          gap: 14
        }}>
          {[
            ["Applications", summary.applications ?? 0, BriefcaseBusiness],
            ["Unread Notifications", summary.unread_notifications ?? 0, Bell],
            ["Fee Support Requests", summary.fee_support_requests ?? 0, Wallet]
          ].map(([label, value, Icon]) => (
            <div key={label} style={styles.card}>
              <Icon color="#4f46e5" size={24} />
              <h2 style={{ margin: "12px 0 4px" }}>{value}</h2>
              <span style={{ color: "#64748b" }}>{label}</span>
            </div>
          ))}
        </div>

        <div style={styles.card}>
          <h2><BookOpen size={19} /> Academic Summary</h2>
          <p>Semester: {academic.semester ?? "-"}</p>
          <p>Attendance: {academic.attendance ?? "-"}%</p>
          <p>Internal Marks: {academic.internal_marks ?? "-"}</p>
          <p>Backlogs: {academic.backlogs ?? "-"}</p>
        </div>
      </>}

      {tab === "applications" && <>
        <div style={styles.card}>
          <h2>Track My Applications</h2>
          {applications.length === 0 ? <p>No applications added yet.</p> :
            applications.map((app, index) => (
              <div key={app.id || app.application_id || index}
                style={{ borderTop: "1px solid #e2e8f0", padding: 14 }}>
                <b>{app.opportunity_title || app.title || "Opportunity"}</b>
                <p>{app.organization || "Organization not specified"}</p>
                <p>Status: {app.status || "Interested"}</p>
              </div>
            ))}
        </div>

        <form style={styles.card} onSubmit={submitApplication}>
          <h2>Add an Opportunity</h2>
          <label>Opportunity type</label>
          <select style={styles.input} value={applicationForm.opportunity_type}
            onChange={e => setApplicationForm({ ...applicationForm, opportunity_type: e.target.value })}>
            <option value="internship">Internship</option>
            <option value="scholarship">Scholarship</option>
          </select>
          <label>Opportunity title</label>
          <input required style={styles.input} value={applicationForm.opportunity_title}
            onChange={e => setApplicationForm({ ...applicationForm, opportunity_title: e.target.value })} />
          <label>Organization</label>
          <input required style={styles.input} value={applicationForm.organization}
            onChange={e => setApplicationForm({ ...applicationForm, organization: e.target.value })} />
          <label>External URL</label>
          <input type="url" style={styles.input} value={applicationForm.external_url}
            onChange={e => setApplicationForm({ ...applicationForm, external_url: e.target.value })} />
          <button style={styles.button}><Send size={15} /> Add Application</button>
        </form>
      </>}

      {tab === "fees" && <>
        <div style={styles.card}>
          <h2>My Fee Support Requests</h2>
          {feeRequests.length === 0 ? <p>No fee support requests found.</p> :
            feeRequests.map((item, index) => (
              <div key={item.id || item.request_id || index}
                style={{ borderTop: "1px solid #e2e8f0", padding: 14 }}>
                <b>{item.request_type || "Fee Support"}</b>
                <p>Amount: ₹{item.amount_requested ?? "-"}</p>
                <p>Status: {item.status || "Pending"}</p>
              </div>
            ))}
        </div>
        <form style={styles.card} onSubmit={submitFeeRequest}>
          <h2>Submit Fee Support Request</h2>
          <label>Request type</label>
          <select style={styles.input} value={feeForm.request_type}
            onChange={e => setFeeForm({ ...feeForm, request_type: e.target.value })}>
            <option>Scholarship Fee Assistance</option>
            <option>Fee Installment Request</option>
            <option>Emergency Financial Support</option>
          </select>
          <label>Amount requested (₹)</label>
          <input type="number" min="1" required style={styles.input}
            value={feeForm.amount_requested}
            onChange={e => setFeeForm({ ...feeForm, amount_requested: e.target.value })} />
          <label>Reason</label>
          <textarea required rows="4" style={styles.input} value={feeForm.reason}
            onChange={e => setFeeForm({ ...feeForm, reason: e.target.value })} />
          <button style={styles.button}><Send size={15} /> Submit Request</button>
        </form>
      </>}

      {tab === "notifications" && <div style={styles.card}>
        <h2>My Notifications</h2>
        {notifications.length === 0 ? <p>No notifications yet.</p> :
          notifications.map((item, index) => (
            <div key={item.id || index}
              style={{ borderTop: "1px solid #e2e8f0", padding: 14 }}>
              <b>{item.title || "Notification"}</b>
              <p>{item.message}</p>
              <p style={{ color: "#64748b" }}>
                {item.is_read || item.read ? "Read" : "Unread"}
              </p>
              {!item.is_read && !item.read && item.id &&
                <button style={styles.button} onClick={() => markRead(item.id)}>
                  Mark as read
                </button>}
            </div>
          ))}
      </div>}

      {tab === "confidential" && <>
        <div style={{
          ...styles.card,
          background: "#f5f3ff",
          borderColor: "#ddd6fe"
        }}>
          <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
            <ShieldCheck size={30} color="#6d28d9" />
            <div>
              <h2 style={{ margin: 0, color: "#4c1d95" }}>Confidential Student Support</h2>
              <p style={{ ...styles.muted, marginBottom: 0 }}>
                A private channel to contact the Administrator directly.
              </p>
            </div>
          </div>
          <div style={{
            display: "flex", gap: 9, alignItems: "flex-start",
            marginTop: 16, color: "#5b21b6", fontSize: 14
          }}>
            <LockKeyhole size={18} />
            <span>
              Your name, email and Student ID are not included in the support
              message record. Only the Administrator can access the original message.
              Faculty cannot access the original support inbox.
            </span>
          </div>
        </div>

        <form style={styles.card} onSubmit={submitConfidentialSupport}>
          <h2><MessageCircle size={20} /> Send a Confidential Message</h2>
          <p style={styles.muted}>
            Share an issue, concern or suggestion with the Administrator.
          </p>

          <label style={styles.label}>Select category</label>
          <select
            required
            style={styles.input}
            value={supportForm.category}
            onChange={e => setSupportForm({
              ...supportForm, category: e.target.value
            })}
          >
            <option value="Academic">Academic Concern</option>
            <option value="Faculty Concern">Faculty Concern</option>
            <option value="Fees">Fees / Financial Issue</option>
            <option value="Scholarship">Scholarship Support</option>
            <option value="Harassment">Harassment / Misconduct Concern</option>
            <option value="Personal Support">Personal Support</option>
            <option value="Other">Other</option>
          </select>

          <label style={styles.label}>Your message</label>
          <textarea
            required
            minLength={20}
            maxLength={4000}
            rows={7}
            style={styles.input}
            placeholder="Explain your concern clearly. Please do not include your name, roll number, email or other identifying details if you want to remain anonymous."
            value={supportForm.message}
            onChange={e => setSupportForm({
              ...supportForm, message: e.target.value
            })}
          />
          <p style={styles.muted}>
            Minimum 20 characters. Maximum 4000 characters.
            Current length: {supportForm.message.length}/4000
          </p>

          <button
            type="submit"
            disabled={supportSubmitting}
            style={{
              ...styles.button,
              opacity: supportSubmitting ? 0.6 : 1,
              cursor: supportSubmitting ? "not-allowed" : "pointer"
            }}
          >
            <Send size={15} style={{ verticalAlign: "middle", marginRight: 7 }} />
            {supportSubmitting ? "Submitting..." : "Submit Confidential Message"}
          </button>
        </form>

        {ticketCode && (
          <div style={{
            ...styles.card,
            border: "1px solid #86efac",
            background: "#f0fdf4"
          }}>
            <CheckCircle2 color="#15803d" size={26} />
            <h2 style={{ color: "#166534" }}>Message Submitted Successfully</h2>
            <p>Your Ticket Code is:</p>
            <div style={{
              background: "#fff", border: "1px dashed #16a34a",
              borderRadius: 10, padding: 16, fontSize: 20,
              fontWeight: 800, letterSpacing: 2, wordBreak: "break-all"
            }}>
              {ticketCode}
            </div>
            <p style={{ color: "#166534", fontWeight: 700 }}>
              Save this code securely. You will need it to check your ticket status.
              It may not be shown again.
            </p>
          </div>
        )}

        <form style={styles.card} onSubmit={trackSupportTicket}>
          <h2><Search size={20} /> Track Your Ticket</h2>
          <p style={styles.muted}>
            Enter the Ticket Code you received after submitting your message.
          </p>
          <label style={styles.label}>Ticket Code</label>
          <input
            required
            style={styles.input}
            placeholder="Paste your Ticket Code"
            value={trackingCode}
            onChange={e => setTrackingCode(e.target.value)}
          />
          <button type="submit" disabled={trackingLoading} style={{
            ...styles.button,
            opacity: trackingLoading ? 0.6 : 1
          }}>
            {trackingLoading ? "Checking..." : "Check Ticket Status"}
          </button>
        </form>

        {trackedTicket && (
          <div style={styles.card}>
            <h2>Ticket Details</h2>
            <p><b>Category:</b> {trackedTicket.category || "-"}</p>
            <p><b>Status:</b> {trackedTicket.status || "Under Review"}</p>
            <p><b>Submitted:</b> {
              trackedTicket.created_at
                ? new Date(trackedTicket.created_at).toLocaleString()
                : "-"
            }</p>
            <div style={{
              background: "#f8fafc", padding: 16,
              borderRadius: 10, marginTop: 14
            }}>
              <b>Administrator Reply</b>
              <p style={{ whiteSpace: "pre-wrap", marginBottom: 0 }}>
                {trackedTicket.admin_reply || "No reply has been added yet."}
              </p>
            </div>
          </div>
        )}
      </>}
    </section>
  );
}
