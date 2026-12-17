import { useCallback, useEffect, useState } from "react";
import axios from "axios";
import {
  ShieldCheck, Inbox, RefreshCw, Send, LockKeyhole,
  MessageSquare, Forward, CheckCircle2, Clock3, AlertCircle
} from "lucide-react";
import "./ConfidentialSupportDesk.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function ConfidentialSupportDesk({ role }) {
  const isAdmin = role === "admin";
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [selectedId, setSelectedId] = useState(null);
  const [status, setStatus] = useState("Under Review");
  const [adminReply, setAdminReply] = useState("");
  const [privateNote, setPrivateNote] = useState("");
  const [forwardText, setForwardText] = useState("");
  const [facultyId, setFacultyId] = useState("");
  const [facultyReplies, setFacultyReplies] = useState({});

  const loadInbox = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const endpoint = isAdmin
        ? `${API}/confidential-support/admin/inbox`
        : `${API}/confidential-support/faculty/inbox`;
      const response = await axios.get(endpoint);
      setItems(isAdmin ? (response.data?.messages || []) : (response.data || []));
    } catch (err) {
      setError(err.response?.data?.detail || "Inbox could not be loaded. Please try again.");
    } finally {
      setLoading(false);
    }
  }, [isAdmin]);

  useEffect(() => {
    loadInbox();
  }, [loadInbox]);

  const selectMessage = (item) => {
    setSelectedId(item.id);
    setStatus(item.status === "Resolved" ? "Resolved" : "Under Review");
    setAdminReply(item.admin_reply || "");
    setPrivateNote(item.private_note || "");
    setForwardText(item.message || "");
    setNotice("");
  };

  const saveAdminUpdate = async () => {
    if (!selectedId) return;
    setError("");
    setNotice("");
    try {
      await axios.patch(`${API}/confidential-support/admin/${selectedId}/reply`, {
        status,
        admin_reply: adminReply.trim() || null,
        private_note: privateNote.trim() || null
      });
      setNotice("Support record updated successfully.");
      await loadInbox();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not save the update.");
    }
  };

  const forwardMessage = async () => {
    if (!selectedId || !facultyId || !forwardText.trim()) {
      setError("Enter an active Faculty account ID and review the message before forwarding.");
      return;
    }
    setError("");
    setNotice("");
    try {
      await axios.post(`${API}/confidential-support/admin/${selectedId}/forward`, {
        faculty_user_id: Number(facultyId),
        forwarded_message: forwardText.trim()
      });
      setNotice("Selected message forwarded to Faculty.");
      setFacultyId("");
      await loadInbox();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not forward this message. Check the Faculty account ID.");
    }
  };

  const submitFacultyReply = async (item) => {
    const reply = (facultyReplies[item.id] || "").trim();
    if (reply.length < 2) {
      setError("Please enter a reply before submitting.");
      return;
    }
    setError("");
    setNotice("");
    try {
      await axios.patch(`${API}/confidential-support/faculty/${item.id}/reply`, {
        faculty_reply: reply,
        status: "Completed"
      });
      setNotice("Your response has been saved for the Administrator.");
      setFacultyReplies((old) => ({ ...old, [item.id]: "" }));
      await loadInbox();
    } catch (err) {
      setError(err.response?.data?.detail || "Could not save your response.");
    }
  };

  const formatDate = (value) => {
    if (!value) return "Date unavailable";
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? "Date unavailable" : date.toLocaleString();
  };

  if (!isAdmin && role !== "faculty") {
    return <section className="support-desk"><p>Access is not available for this role.</p></section>;
  }

  return (
    <section className="support-desk">
      <div className="support-desk-heading">
        <div>
          <p className="eyebrow">{isAdmin ? "ADMINISTRATION · PRIVATE CASE MANAGEMENT" : "FACULTY · ADMIN-REFERRED SUPPORT"}</p>
          <h1>{isAdmin ? "Confidential Support Inbox" : "Forwarded Support"}</h1>
          <p className="subheading">
            {isAdmin
              ? "Review confidential student submissions by name. Only selected content is shared with Faculty."
              : "Review only the support requests assigned to your Faculty account."}
          </p>
        </div>
        <button className="support-refresh" onClick={loadInbox} disabled={loading}>
          <RefreshCw size={16} className={loading ? "support-spin" : ""} /> Refresh
        </button>
      </div>

      <div className="support-privacy-banner">
        <LockKeyhole size={20} />
        <div>
          <strong>{isAdmin ? "Administrator-only original inbox" : "Forwarded copies only"}</strong>
          <p>
            {isAdmin
              ? "Student names and original submissions are visible only to Admin. Remove identifying details before forwarding any content."
              : "You cannot access original submissions, student names, or the confidential Admin inbox."}
          </p>
        </div>
      </div>

      {error && <div className="support-alert support-error"><AlertCircle size={17} />{error}</div>}
      {notice && <div className="support-alert support-success"><CheckCircle2 size={17} />{notice}</div>}

      {loading ? (
        <div className="support-empty"><RefreshCw className="support-spin" /> Loading support records...</div>
      ) : items.length === 0 ? (
        <div className="support-empty">
          <Inbox size={34} />
          <strong>No support messages yet</strong>
          <span>{isAdmin ? "New confidential student submissions will appear here." : "Messages forwarded to your account will appear here."}</span>
        </div>
      ) : isAdmin ? (
        <div className="support-admin-layout">
          <div className="support-message-list">
            <div className="support-list-title"><Inbox size={18} /> Submissions <span>{items.length}</span></div>
            {items.map((item) => (
              <button
                type="button"
                key={item.id}
                className={`support-message-item ${selectedId === item.id ? "selected" : ""}`}
                onClick={() => selectMessage(item)}
              >
                <div className="support-item-top">
                  <strong>Case #{item.id} · {item.student_name || "Student name unavailable"}</strong>
                  <span className={`support-status ${item.status === "Resolved" ? "resolved" : item.status === "Forwarded to Faculty" ? "forwarded" : "pending"}`}>{item.status}</span>
                </div>
                <span className="support-category">{item.category}</span>
                <span className="support-preview">{item.message}</span>
                <small>{formatDate(item.created_at)}</small>
              </button>
            ))}
          </div>

          <div className="support-detail-panel">
            {!selectedId ? (
              <div className="support-empty"><MessageSquare size={30} /><strong>Select a submission</strong><span>Choose a case from the list to review and respond.</span></div>
            ) : (() => {
              const item = items.find((entry) => entry.id === selectedId);
              if (!item) return <div className="support-empty">This record is no longer in the current list. Refresh the inbox.</div>;
              return (
                <>
                  <div className="support-detail-title">
                    <div><span className="support-category">{item.category}</span><h2>Case #{item.id}</h2><p className="support-student-name">Student: {item.student_name || "Name unavailable"}</p></div>
                    <span className={`support-status ${item.status === "Resolved" ? "resolved" : item.status === "Forwarded to Faculty" ? "forwarded" : "pending"}`}>{item.status}</span>
                  </div>
                  <p className="support-date">Submitted: {formatDate(item.created_at)}</p>
                  <div className="support-original-message">{item.message}</div>

                  <div className="support-form-section">
                    <h3>Admin response to student</h3>
                    <label>Status</label>
                    <select value={status} onChange={(e) => setStatus(e.target.value)}>
                      <option>Under Review</option>
                      <option>Resolved</option>
                    </select>
                    <label>Reply visible to student</label>
                    <textarea rows={3} maxLength={3000} value={adminReply} onChange={(e) => setAdminReply(e.target.value)} placeholder="Write an update or response for the student..." />
                    <label>Private Admin note (not visible to student or Faculty)</label>
                    <textarea rows={2} maxLength={3000} value={privateNote} onChange={(e) => setPrivateNote(e.target.value)} placeholder="Internal follow-up note..." />
                    <button className="support-primary" onClick={saveAdminUpdate}><CheckCircle2 size={16} /> Save case update</button>
                  </div>

                  <div className="support-form-section support-forward-section">
                    <h3><Forward size={17} /> Forward selected content to Faculty</h3>
                    <p>Review and remove names or other identifying details. Faculty receives only the text entered below.</p>
                    <label>Active Faculty account ID</label>
                    <input type="number" min="1" value={facultyId} onChange={(e) => setFacultyId(e.target.value)} placeholder="Enter Faculty user ID" />
                    <label>Message to forward (editable/redactable)</label>
                    <textarea rows={4} maxLength={4000} value={forwardText} onChange={(e) => setForwardText(e.target.value)} />
                    <button className="support-secondary" onClick={forwardMessage}><Send size={16} /> Forward to Faculty</button>
                  </div>
                </>
              );
            })()}
          </div>
        </div>
      ) : (
        <div className="support-faculty-list">
          {items.map((item) => (
            <article className="support-faculty-card" key={item.id}>
              <div className="support-item-top">
                <strong>Assigned case #{item.id}</strong>
                <span className={`support-status ${item.status === "Completed" ? "resolved" : "forwarded"}`}>{item.status}</span>
              </div>
              <p className="support-date">Received: {formatDate(item.created_at)}</p>
              <div className="support-original-message">{item.forwarded_message}</div>
              {item.faculty_reply && (
                <div className="support-existing-reply"><strong>Your saved response</strong><p>{item.faculty_reply}</p></div>
              )}
              <label>Response to Administrator</label>
              <textarea rows={3} maxLength={3000} value={facultyReplies[item.id] ?? item.faculty_reply ?? ""} onChange={(e) => setFacultyReplies((old) => ({ ...old, [item.id]: e.target.value }))} placeholder="Share your recommended action or follow-up..." />
              <button className="support-primary" onClick={() => submitFacultyReply(item)}><Send size={16} /> Send response to Admin</button>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
