
import { useState, useEffect, useRef } from "react";
import axios from "axios";
import {
  ShieldCheck, LayoutDashboard, GraduationCap, BrainCircuit,
  BriefcaseBusiness, Award, Settings, Bell, Search, Menu,
  Activity, TrendingUp, ArrowUpRight, Sparkles,
  BookOpen, LoaderCircle, AlertCircle, CheckCircle2,
  Users, UserPlus, Pencil, Trash2, X, RefreshCw, ClipboardList, CalendarDays, Send,
  Camera, Upload, UserRound,
  Target, Circle, ClipboardCheck, FileDown, MessageCircle
} from "lucide-react";
import "./App.css";
import "./Copilot.css";
import "./Alerts.css";
import StudentPortal from "./StudentPortal";
import ConfidentialSupportDesk from "./ConfidentialSupportDesk";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

// Attach the current session token to every protected API request.
axios.interceptors.request.use((config) => {
  try {
    const savedAuth = JSON.parse(sessionStorage.getItem("eduguard_auth") || "null");
    if (savedAuth?.access_token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${savedAuth.access_token}`;
    }
  } catch {
    sessionStorage.removeItem("eduguard_auth");
  }
  return config;
});

function WelcomePage({ onSelectRole }) {
  const roles = [
    { id: "student", title: "Student", subtitle: "Learning & opportunities", icon: GraduationCap },
    { id: "faculty", title: "Faculty", subtitle: "Mentoring & student support", icon: Users },
    { id: "admin", title: "Admin", subtitle: "Platform management", icon: ShieldCheck }
  ];

  return (
    <div className="eg-welcome">
      <style>{`
        @keyframes egDrop {
          0% { opacity: 0; transform: translateY(-90px); }
          70% { opacity: 1; transform: translateY(10px); }
          100% { opacity: 1; transform: translateY(0); }
        }
        @keyframes egFade {
          from { opacity: 0; transform: translateY(22px); }
          to { opacity: 1; transform: translateY(0); }
        }
        @keyframes egGlow {
          0%,100% { opacity: .35; transform: scale(1); }
          50% { opacity: .65; transform: scale(1.12); }
        }
        .eg-welcome {
          min-height: 100vh; box-sizing: border-box; overflow: hidden;
          padding: 28px 22px 40px; color: white;
          background: radial-gradient(ellipse at 50% 20%, #203f70 0%, #101d35 48%, #080f1e 100%);
          font-family: Inter, system-ui, sans-serif; position: relative;
          display: flex; flex-direction: column; align-items: center;
        }
        .eg-welcome:before {
          content: ""; position: absolute; width: 420px; height: 420px;
          border-radius: 50%; background: #2563eb; filter: blur(110px);
          opacity: .22; top: 8%; left: calc(50% - 210px);
          animation: egGlow 6s ease-in-out infinite;
        }
        .eg-brand { width: 100%; max-width: 1050px; display: flex; align-items: center; gap: 12px; z-index: 1; }
        .eg-brand-icon { width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center; background: #31568a; }
        .eg-hero { text-align: center; margin: clamp(65px, 12vh, 115px) 0 44px; z-index: 1; }
        .eg-welcome-small { font-size: clamp(22px, 4vw, 34px); color: #dbeafe; margin: 0 0 8px; animation: egDrop .9s cubic-bezier(.2,.8,.2,1) both; }
        .eg-welcome-title { font-size: clamp(42px, 8vw, 76px); line-height: 1.08; letter-spacing: -2.5px; font-weight: 850; margin: 0; background: linear-gradient(90deg,#fff,#9cc8ff,#fff); background-clip: text; -webkit-background-clip: text; color: transparent; animation: egDrop 1.1s .18s cubic-bezier(.2,.8,.2,1) both; }
        .eg-tagline { color: #c3d5ee; font-size: clamp(14px,2vw,18px); margin-top: 20px; animation: egFade .8s .65s both; }
        .eg-choose { z-index: 1; text-align: center; width: 100%; max-width: 900px; animation: egFade .8s .9s both; }
        .eg-choose h2 { font-size: 21px; margin: 0 0 22px; color: #f1f5f9; }
        .eg-role-grid { display: grid; grid-template-columns: repeat(3,minmax(0,1fr)); gap: 18px; }
        .eg-role-card { color: white; text-align: left; cursor: pointer; padding: 25px 22px; border: 1px solid #456184; border-radius: 20px; background: linear-gradient(145deg,rgba(37,65,101,.88),rgba(20,37,62,.9)); transition: transform .25s,border-color .25s,background .25s; animation: egFade .7s both; }
        .eg-role-card:nth-child(2) { animation-delay: 1.05s; }
        .eg-role-card:nth-child(3) { animation-delay: 1.2s; }
        .eg-role-card:hover { transform: translateY(-7px); border-color: #8fc5ff; background: linear-gradient(145deg,#294f7d,#172d4c); }
        .eg-role-icon { width: 52px; height: 52px; display: grid; place-items: center; border-radius: 15px; background: #315782; color: #b9dcff; margin-bottom: 20px; }
        .eg-role-card h3 { font-size: 21px; margin: 0 0 7px; }
        .eg-role-card p { color: #bdcde1; font-size: 13px; margin: 0; }
        .eg-role-arrow { display: flex; justify-content: flex-end; color: #9cc8ff; margin-top: 20px; }
        .eg-footer { z-index: 1; margin-top: 55px; color: #8198b7; font-size: 11px; letter-spacing: 2px; text-align: center; }
        @media(max-width:650px) {
          .eg-welcome { padding: 22px 16px 30px; }
          .eg-hero { margin-top: 75px; }
          .eg-role-grid { grid-template-columns: 1fr; gap: 12px; max-width: 420px; margin: auto; }
          .eg-role-card { padding: 17px; display: grid; grid-template-columns: 52px 1fr 20px; align-items: center; gap: 14px; }
          .eg-role-icon { margin: 0; }
          .eg-role-card h3 { font-size: 18px; }
          .eg-role-card p { font-size: 12px; }
          .eg-role-arrow { margin: 0; }
          .eg-footer { margin-top: 35px; }
        }
      `}</style>

      <div className="eg-brand">
        <div className="eg-brand-icon"><GraduationCap size={26} /></div>
        <div>
          <div style={{ fontWeight: 850, letterSpacing: 1.3, fontSize: 17 }}>EDUGUARD AI</div>
          <div style={{ color: "#a9c1df", fontSize: 10, letterSpacing: 2 }}>STUDENT SUCCESS PLATFORM</div>
        </div>
      </div>

      <section className="eg-hero">
        <p className="eg-welcome-small">Welcome to</p>
        <h1 className="eg-welcome-title">EduGuard AI</h1>
        <p className="eg-tagline">Empowering Students. Enabling Success.</p>
      </section>

      <section className="eg-choose">
        <h2>Choose your portal</h2>
        <div className="eg-role-grid">
          {roles.map((role) => {
            const Icon = role.icon;
            return (
              <button type="button" className="eg-role-card" key={role.id}
                onClick={() => onSelectRole(role.id)}>
                <div className="eg-role-icon"><Icon size={27} /></div>
                <div>
                  <h3>{role.title}</h3>
                  <p>{role.subtitle}</p>
                </div>
                <div className="eg-role-arrow"><ArrowUpRight size={20} /></div>
              </button>
            );
          })}
        </div>
      </section>

      <div className="eg-footer">INTELLIGENT SUPPORT • BETTER FUTURES</div>
    </div>
  );
}

function LoginPage({ onLogin, selectedRole, onBack }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const roleNames = { student: "Student", faculty: "Faculty", admin: "Administrator" };

  const submitLogin = async (event) => {
    event.preventDefault();
    setLoading(true);
    setError("");
    try {
      const formData = new URLSearchParams();
      formData.append("username", email.trim());
      formData.append("password", password);

      const response = await axios.post(`${API}/auth/login`, formData, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        timeout: 90000
      });

      const authData = {
        ...response.data.user,
        access_token: response.data.access_token,
        token_type: response.data.token_type || "bearer"
      };

      if (!authData.access_token || !authData.role) {
        throw new Error("Login response did not contain a token and user role.");
      }

      if (String(authData.role).toLowerCase() !== selectedRole) {
        setError(`This account belongs to ${roleNames[String(authData.role).toLowerCase()] || authData.role}. Please select the correct portal.`);
        return;
      }

      sessionStorage.setItem("eduguard_auth", JSON.stringify(authData));
      onLogin(authData);
    } catch (err) {
      if (err.code === "ECONNABORTED") {
        setError("Server is taking longer than expected to respond. Please try again in a moment.");
      } else {
        setError(err.response?.data?.detail || err.message || "Login failed. Please check your details.");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      minHeight: "100vh", display: "grid", placeItems: "center", padding: 22,
      boxSizing: "border-box",
      background: "radial-gradient(circle at top,#263f68,#101d35 55%,#080f1e)",
      fontFamily: "Inter,system-ui,sans-serif"
    }}>
      <div style={{
        width: "100%", maxWidth: 430, boxSizing: "border-box",
        background: "#fff", border: "1px solid #dbe5f1", borderRadius: 22,
        padding: 32, boxShadow: "0 25px 80px rgba(0,0,0,.28)"
      }}>
        <button type="button" onClick={onBack} style={{
          border: 0, background: "transparent", color: "#315b8d",
          cursor: "pointer", padding: 0, marginBottom: 24, fontWeight: 700
        }}>← Back to portals</button>

        <div style={{
          width: 54, height: 54, borderRadius: 16, display: "grid",
          placeItems: "center", color: "#fff", background: "#315b8d", marginBottom: 20
        }}>
          {selectedRole === "student" ? <GraduationCap size={28} /> :
           selectedRole === "faculty" ? <Users size={28} /> : <ShieldCheck size={28} />}
        </div>

        <p style={{ margin: "0 0 8px", color: "#315b8d", fontSize: 12, fontWeight: 800, letterSpacing: 1.5 }}>
          {roleNames[selectedRole]?.toUpperCase()} PORTAL
        </p>
        <h1 style={{ margin: 0, color: "#102039", fontSize: 28 }}>Welcome back</h1>
        <p style={{ margin: "10px 0 25px", color: "#64748b", lineHeight: 1.6 }}>
          Sign in to continue to your EduGuard AI {roleNames[selectedRole]} account.
        </p>

        <form onSubmit={submitLogin}>
          <label style={{ display: "block", color: "#334155", fontSize: 13, fontWeight: 700, marginBottom: 7 }}>Email address</label>
          <input type="email" autoComplete="username" required value={email}
            onChange={(event) => setEmail(event.target.value)}
            placeholder="name@example.com"
            style={{ boxSizing: "border-box", width: "100%", padding: 13, border: "1px solid #cbd5e1", borderRadius: 10, marginBottom: 17, fontSize: 14 }} />

          <label style={{ display: "block", color: "#334155", fontSize: 13, fontWeight: 700, marginBottom: 7 }}>Password</label>
          <input type="password" autoComplete="current-password" required value={password}
            onChange={(event) => setPassword(event.target.value)}
            placeholder="Enter your password"
            style={{ boxSizing: "border-box", width: "100%", padding: 13, border: "1px solid #cbd5e1", borderRadius: 10, marginBottom: 18, fontSize: 14 }} />

          {error && <div role="alert" style={{ background: "#fef2f2", color: "#b91c1c", border: "1px solid #fecaca", borderRadius: 9, padding: 11, fontSize: 13, marginBottom: 16 }}>{error}</div>}

          <button type="submit" disabled={loading} style={{
            width: "100%", padding: 14, border: 0, borderRadius: 10,
            background: loading ? "#8299b8" : "#244c7b", color: "#fff",
            fontSize: 15, fontWeight: 750, cursor: loading ? "wait" : "pointer"
          }}>
            {loading ? "Connecting securely..." : "Sign in securely"}
          </button>
        </form>
        <p style={{ margin: "20px 0 0", color: "#94a3b8", fontSize: 11, lineHeight: 1.5 }}>
          Secure access for authorised EduGuard AI users.
        </p>
      </div>
    </div>
  );
}
function App() {
  const [selectedRole, setSelectedRole] = useState("");
  const [activePage, setActivePage] = useState("Dashboard");
  const [menuOpen, setMenuOpen] = useState(false);
  const [auth, setAuth] = useState(() => {
    try {
      return JSON.parse(sessionStorage.getItem("eduguard_auth") || "null");
    } catch {
      return null;
    }
  });

  const handleLogout = () => {
    sessionStorage.removeItem("eduguard_auth");
    window.location.reload();
  };

  // AI Analysis
  const [form, setForm] = useState({
    attendance: 75,
    internal_marks: 65,
    backlogs: 0,
    skills: "Python, SQL, Git",
    career_interest: "Python Developer",
    percentage: 72,
    category: "OBC",
    annual_income: 200000,
  });

  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [serverStatus, setServerStatus] = useState("Connecting to server...");

  useEffect(() => {
    let active = true;
    axios.get(`${API}/docs`, { timeout: 90000 })
      .then(() => {
        if (active) setServerStatus("Server connected. You can sign in.");
      })
      .catch(() => {
        if (active) setServerStatus("Server is waking up. Please wait before signing in.");
      });
    return () => { active = false; };
  }, []);

  // Student Management
  const [students, setStudents] = useState([]);
  const [totalStudents, setTotalStudents] = useState(0);
  const [studentsLoading, setStudentsLoading] = useState(false);
  const [studentError, setStudentError] = useState("");
  const [studentMessage, setStudentMessage] = useState("");
  const [searchTerm, setSearchTerm] = useState("");
  const [showStudentForm, setShowStudentForm] = useState(false);
  const [editingId, setEditingId] = useState(null);

  const emptyStudent = {
    student_id: "",
    name: "",
    email: "",
    department: "Computer Science",
    semester: 7,
  };

  const [studentForm, setStudentForm] = useState(emptyStudent);
  const [studentPhotoFile, setStudentPhotoFile] = useState(null);
  const [studentPhotoPreview, setStudentPhotoPreview] = useState("");
  const [cameraOpen, setCameraOpen] = useState(false);
  const videoRef = useRef(null);
  const cameraStreamRef = useRef(null);

  useEffect(() => {
    if (cameraOpen && videoRef.current && cameraStreamRef.current) {
      videoRef.current.srcObject = cameraStreamRef.current;
    }
  }, [cameraOpen]);

  useEffect(() => {
    return () => {
      cameraStreamRef.current?.getTracks().forEach((track) => track.stop());
    };
  }, []);

  // Academic Performance
  const [selectedStudentId, setSelectedStudentId] = useState("");
  const [academicRecords, setAcademicRecords] = useState([]);
  const [academicLoading, setAcademicLoading] = useState(false);
  const [academicError, setAcademicError] = useState("");
  const [academicMessage, setAcademicMessage] = useState("");
  const [academicForm, setAcademicForm] = useState({
    semester: 7,
    attendance_percentage: 75,
    internal_marks: 65,
    backlogs: 0,
  });

  // ML Risk Prediction
  const [riskStudentId, setRiskStudentId] = useState("");
  const [riskPrediction, setRiskPrediction] = useState(null);
  const [riskLoading, setRiskLoading] = useState(false);
  const [riskError, setRiskError] = useState("");

  // Faculty Dashboard and Mentor Notes
  const [facultyStudents, setFacultyStudents] = useState([]);
  const [facultyLoading, setFacultyLoading] = useState(false);
  const [facultyError, setFacultyError] = useState("");
  const [facultySelectedId, setFacultySelectedId] = useState("");
  const [facultyOverview, setFacultyOverview] = useState(null);
  const [facultyNotes, setFacultyNotes] = useState([]);
  const [facultyNoteLoading, setFacultyNoteLoading] = useState(false);
  const [facultyMessage, setFacultyMessage] = useState("");
  const [reportLoading, setReportLoading] = useState(false);
  const [facultyForm, setFacultyForm] = useState({
    faculty_name: "Faculty Mentor",
    note: "",
    follow_up_date: "",
  });

// Faculty Application Review
const [facultyApplications, setFacultyApplications] = useState([]);
const [applicationReviewLoading, setApplicationReviewLoading] = useState(false);
const [applicationReviewError, setApplicationReviewError] = useState("");
const [applicationReviewMessage, setApplicationReviewMessage] = useState("");
const [applicationReviewNotes, setApplicationReviewNotes] = useState({});
const [applicationReviewSaving, setApplicationReviewSaving] = useState(null);


  // Admin Dashboard overview
  const [adminLoading, setAdminLoading] = useState(false);
  const [adminError, setAdminError] = useState("");
  const [adminMentorNotes, setAdminMentorNotes] = useState([]);

  // Bulk ML predictions for the synthetic DEMO26 student cohort.
  const [bulkDemoPredictions, setBulkDemoPredictions] = useState(null);
  const [bulkDemoLoading, setBulkDemoLoading] = useState(false);
  const [bulkDemoError, setBulkDemoError] = useState("");

  // Career guidance and internship recommendations
  const [careerForm, setCareerForm] = useState({
    skills: "Python, SQL, Git",
    career_interest: "Python Developer",
    attendance: 75,
    internal_marks: 65,
    backlogs: 0,
    percentage: 72,
    category: "General",
    annual_income: 200000,
  });
  const [careerResult, setCareerResult] = useState(null);
  const [careerLoading, setCareerLoading] = useState(false);
  const [careerError, setCareerError] = useState("");

  // Scholarship eligibility screening
  const [scholarshipForm, setScholarshipForm] = useState({
    percentage: 72,
    category: "OBC",
    annual_income: 200000,
  });
  const [scholarshipResult, setScholarshipResult] = useState(null);
  const [scholarshipLoading, setScholarshipLoading] = useState(false);
  const [scholarshipError, setScholarshipError] = useState("");
  // Official opportunity catalogue
const [officialInternships, setOfficialInternships] = useState([]);
const [officialInternshipDirectories, setOfficialInternshipDirectories] = useState([]);
const [officialScholarships, setOfficialScholarships] = useState([]);

const [internshipCatalogueLoading, setInternshipCatalogueLoading] = useState(false);
const [scholarshipCatalogueLoading, setScholarshipCatalogueLoading] = useState(false);

const [internshipCatalogueError, setInternshipCatalogueError] = useState("");
const [scholarshipCatalogueError, setScholarshipCatalogueError] = useState("");

const [internshipSearch, setInternshipSearch] = useState("");
const [scholarshipSearch, setScholarshipSearch] = useState("");

  // Student Success Action Plan
  const [actionStudentId, setActionStudentId] = useState("");
  const [actionPlans, setActionPlans] = useState([]);
  const [actionLoading, setActionLoading] = useState(false);
  const [actionGenerating, setActionGenerating] = useState(false);
  const [actionError, setActionError] = useState("");
  const [actionMessage, setActionMessage] = useState("");
  const [updatingTaskId, setUpdatingTaskId] = useState(null);

  // EduGuard AI Copilot
  const [copilotStudentId, setCopilotStudentId] = useState("");
  const [copilotInput, setCopilotInput] = useState("");
  const [copilotMessages, setCopilotMessages] = useState([
    {
      role: "assistant",
      text: "Hello! I am EduGuard AI Copilot. Ask me about attendance, backlogs, internal marks, career guidance or scholarships."
    }
  ]);
  const [copilotLoading, setCopilotLoading] = useState(false);
  const [copilotError, setCopilotError] = useState("");

  // Fetch students from MySQL through FastAPI
  const fetchStudents = async () => {
    setStudentsLoading(true);
    setStudentError("");

    try {
      const response = await axios.get(`${API}/students/`);
      setStudents(response.data.students || []);
      setTotalStudents(response.data.total_students || 0);
    } catch (err) {
      setStudentError(
        err.response?.data?.detail ||
        "Could not load students. Check whether the backend is running."
      );
    } finally {
      setStudentsLoading(false);
    }
  };

  // Fetch complete student records only for authorized staff roles.
useEffect(() => {
  if (
    auth?.access_token &&
    ["admin", "faculty"].includes(auth?.role)
  ) {
    fetchStudents();
  } else {
    setStudents([]);
    setTotalStudents(0);
  }
}, [auth?.access_token, auth?.role]);

  // Select the first available student when Academic Performance opens.
  useEffect(() => {
    if (
      activePage === "Academic Performance" &&
      students.length > 0 &&
      !selectedStudentId
    ) {
      setSelectedStudentId(String(students[0].id));
    }
  }, [activePage, students, selectedStudentId]);

  // Load academic history whenever the selected student changes.
  useEffect(() => {
    if (activePage === "Academic Performance" && selectedStudentId) {
      fetchAcademicRecords(selectedStudentId);
    }
  }, [activePage, selectedStudentId]);

  // Select the first available student when AI Risk Analysis opens.
  useEffect(() => {
    if (activePage === "AI Risk Analysis" && students.length > 0 && !riskStudentId) {
      setRiskStudentId(String(students[0].id));
    }
  }, [activePage, students, riskStudentId]);

  const update = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const updateStudentForm = (e) => {
    setStudentForm({
      ...studentForm,
      [e.target.name]: e.target.value,
    });
  };

  // Academic Performance API functions
  const fetchAcademicRecords = async (studentId) => {
    if (!studentId) {
      setAcademicRecords([]);
      return;
    }

    setAcademicLoading(true);
    setAcademicError("");

    try {
      const response = await axios.get(`${API}/academic/${studentId}`);
      setAcademicRecords(response.data.academic_records || []);
    } catch (err) {
      setAcademicError(
        err.response?.data?.detail || "Could not load academic records."
      );
      setAcademicRecords([]);
    } finally {
      setAcademicLoading(false);
    }
  };

  const addAcademicRecord = async (e) => {
    e.preventDefault();
    setAcademicError("");
    setAcademicMessage("");

    if (!selectedStudentId) {
      setAcademicError("Please select a student first.");
      return;
    }

    const payload = {
      student_id: Number(selectedStudentId),
      semester: Number(academicForm.semester),
      attendance_percentage: Number(academicForm.attendance_percentage),
      internal_marks: Number(academicForm.internal_marks),
      backlogs: Number(academicForm.backlogs),
    };

    try {
      const response = await axios.post(`${API}/academic/add`, payload);
      setAcademicMessage(
        response.data.message || "Academic record saved successfully."
      );
      await fetchAcademicRecords(selectedStudentId);
    } catch (err) {
      setAcademicError(
        err.response?.data?.detail || "Could not save academic record."
      );
    }
  };

  // Student-wise ML prediction API
  const runRiskPrediction = async () => {
    if (!riskStudentId) {
      setRiskError("Please select a student first.");
      return;
    }

    setRiskLoading(true);
    setRiskError("");
    setRiskPrediction(null);

    try {
      const response = await axios.get(
        `${API}/ml/student/predict/${riskStudentId}`
      );
      setRiskPrediction(response.data);
    } catch (err) {
      setRiskError(
        err.response?.data?.detail ||
        "Prediction failed. Check the backend and the student's ML profile."
      );
    } finally {
      setRiskLoading(false);
    }
  };

  // Faculty Dashboard API functions
  const fetchFacultyStudents = async () => {
    setFacultyLoading(true);
    setFacultyError("");
    try {
      const response = await axios.get(`${API}/faculty/students`);
      setFacultyStudents(response.data.students || []);
    } catch (err) {
      setFacultyError(err.response?.data?.detail || "Could not load faculty student records.");
    } finally {
      setFacultyLoading(false);
    }
  };

  const fetchFacultyOverview = async (studentId) => {
    if (!studentId) {
      setFacultyOverview(null);
      setFacultyNotes([]);
      return;
    }
    setFacultyNoteLoading(true);
    setFacultyError("");
    try {
      const response = await axios.get(`${API}/faculty/students/${studentId}/overview`);
      setFacultyOverview(response.data);
      setFacultyNotes(response.data.mentor_notes || []);
    } catch (err) {
      setFacultyError(err.response?.data?.detail || "Could not load student overview.");
      setFacultyOverview(null);
      setFacultyNotes([]);
    } finally {
      setFacultyNoteLoading(false);
    }
  };

  const downloadStudentReport = async () => {
    if (!facultySelectedId) return;
    setReportLoading(true);
    setFacultyError("");
    try {
      const response = await axios.get(
        `${API}/reports/student/${facultySelectedId}/pdf`,
        { responseType: "blob" }
      );
      const blobUrl = window.URL.createObjectURL(
        new Blob([response.data], { type: "application/pdf" })
      );
      const link = document.createElement("a");
      link.href = blobUrl;
      link.download = `EduGuard_Student_Report_${facultyOverview?.student?.student_id || facultySelectedId}.pdf`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(blobUrl);
      setFacultyMessage("Student PDF report downloaded.");
    } catch (err) {
      setFacultyError("Could not generate report. Ensure the backend and ReportLab are installed.");
    } finally {
      setReportLoading(false);
    }
  };

  const createMentorNote = async (e) => {
    e.preventDefault();
    if (!facultySelectedId) return;
    setFacultyError("");
    setFacultyMessage("");
    try {
      const payload = {
        student_id: Number(facultySelectedId),
        faculty_name: facultyForm.faculty_name.trim(),
        note: facultyForm.note.trim(),
        follow_up_date: facultyForm.follow_up_date || null,
      };
      const response = await axios.post(`${API}/faculty/mentor-notes`, payload);
      setFacultyMessage(response.data.message || "Mentor note saved.");
      setFacultyForm({ ...facultyForm, note: "", follow_up_date: "" });
      await fetchFacultyOverview(facultySelectedId);
      await fetchFacultyStudents();
    } catch (err) {
      setFacultyError(err.response?.data?.detail || "Could not save mentor note.");
    }
  };

  const updateMentorNoteStatus = async (noteId, status) => {
    setFacultyError("");
    setFacultyMessage("");
    try {
      await axios.patch(`${API}/faculty/mentor-notes/${noteId}`, { status });
      setFacultyMessage("Mentor note status updated.");
      await fetchFacultyOverview(facultySelectedId);
      await fetchFacultyStudents();
    } catch (err) {
      setFacultyError(err.response?.data?.detail || "Could not update mentor note.");
    }
  };
// Faculty Application Review API
const fetchFacultyApplications = async () => {
  setApplicationReviewLoading(true);
  setApplicationReviewError("");

  try {
    const response = await axios.get(
      `${API}/student-services/applications`
    );

    const records = response.data?.applications || [];
    setFacultyApplications(records);

    setApplicationReviewNotes((previous) => {
      const updated = { ...previous };

      records.forEach((item) => {
        if (updated[item.id] === undefined) {
          updated[item.id] = item.notes || "";
        }
      });

      return updated;
    });
  } catch (err) {
    setApplicationReviewError(
      err.response?.data?.detail ||
      "Could not load student applications."
    );
  } finally {
    setApplicationReviewLoading(false);
  }
};

const updateFacultyApplication = async (item, newStatus = item.status) => {
  setApplicationReviewSaving(item.id);
  setApplicationReviewError("");
  setApplicationReviewMessage("");

  try {
    const response = await axios.patch(
      `${API}/student-services/applications/${item.id}`,
      {
        status: newStatus,
        notes: applicationReviewNotes[item.id] ?? item.notes ?? null,
      }
    );

    setApplicationReviewMessage(
      response.data?.message || "Application review updated successfully."
    );

    await fetchFacultyApplications();
  } catch (err) {
    setApplicationReviewError(
      err.response?.data?.detail ||
      "Could not update application review."
    );
  } finally {
    setApplicationReviewSaving(null);
  }
};
 useEffect(() => {
  if (activePage === "Faculty Dashboard" || activePage === "Academic Alerts") {
    fetchFacultyStudents();
  }

  if (activePage === "Faculty Dashboard") {
    fetchFacultyApplications();
  }
}, [activePage]);

  useEffect(() => {
    if (activePage === "Faculty Dashboard" && facultySelectedId) {
      fetchFacultyOverview(facultySelectedId);
    }
  }, [activePage, facultySelectedId]);

  // Admin Dashboard: aggregate existing backend records for a system overview.
  const fetchAdminOverview = async () => {
    setAdminLoading(true);
    setAdminError("");
    try {
      const [studentResponse, facultyResponse, notesResponse] = await Promise.all([
        axios.get(`${API}/students/`),
        axios.get(`${API}/faculty/students`),
        axios.get(`${API}/faculty/mentor-notes`),
      ]);
      setStudents(studentResponse.data.students || []);
      setTotalStudents(studentResponse.data.total_students || 0);
      setFacultyStudents(facultyResponse.data.students || []);
      const notesData = notesResponse.data;
      setAdminMentorNotes(Array.isArray(notesData) ? notesData : (notesData.mentor_notes || notesData.notes || []));
    } catch (err) {
      setAdminError(err.response?.data?.detail || "Could not load the admin overview. Check the backend and available dashboard APIs.");
    } finally {
      setAdminLoading(false);
    }
  };

  const fetchBulkDemoPredictions = async () => {
    setBulkDemoLoading(true);
    setBulkDemoError("");
    try {
      const response = await axios.get(`${API}/ml/student/bulk-demo`);
      setBulkDemoPredictions(response.data);
    } catch (err) {
      setBulkDemoError(
        err.response?.data?.detail ||
        "Could not load bulk demo predictions. Confirm that GET /ml/student/bulk-demo is available."
      );
      setBulkDemoPredictions(null);
    } finally {
      setBulkDemoLoading(false);
    }
  };

  useEffect(() => {
    if (activePage === "Admin Dashboard" || activePage === "Faculty Dashboard") {
      fetchBulkDemoPredictions();
    }
  }, [activePage]);

  useEffect(() => {
    if (activePage === "Admin Dashboard") fetchAdminOverview();
  }, [activePage]);

  // AI Analysis
  // Run the existing multi-agent API for career and internship guidance.
  const runCareerAnalysis = async (e) => {
    e.preventDefault();
    setCareerLoading(true);
    setCareerError("");
    setCareerResult(null);
    try {
      const payload = {
        attendance: Number(careerForm.attendance),
        internal_marks: Number(careerForm.internal_marks),
        backlogs: Number(careerForm.backlogs),
        skills: careerForm.skills.split(",").map((skill) => skill.trim()).filter(Boolean),
        career_interest: careerForm.career_interest,
        percentage: Number(careerForm.percentage),
        category: careerForm.category,
        annual_income: Number(careerForm.annual_income),
      };
      const response = await axios.post(`${API}/agents/analyze`, payload);
      setCareerResult(response.data?.student_analysis || response.data);
    } catch (err) {
      setCareerError(
        err.response?.data?.detail ||
        "Could not generate recommendations. Check whether the FastAPI backend is running."
      );
    } finally {
      setCareerLoading(false);
    }
  };

  const careerAnalysis = careerResult?.career_analysis || {};
  const internshipAnalysis = careerResult?.internship_matches || {};

  // The scholarship agent is part of the existing multi-agent analysis endpoint.
  const runScholarshipAnalysis = async (e) => {
    e.preventDefault();
    setScholarshipLoading(true);
    setScholarshipError("");
    setScholarshipResult(null);
    try {
      const payload = {
        attendance: 75,
        internal_marks: 65,
        backlogs: 0,
        skills: [],
        career_interest: "Python Developer",
        percentage: Number(scholarshipForm.percentage),
        category: scholarshipForm.category,
        annual_income: Number(scholarshipForm.annual_income),
      };
      const response = await axios.post(`${API}/agents/analyze`, payload);
      setScholarshipResult(response.data?.student_analysis || response.data);
    } catch (err) {
      setScholarshipError(
        err.response?.data?.detail ||
        "Could not check scholarship matches. Check whether the FastAPI backend is running."
      );
    } finally {
      setScholarshipLoading(false);
    }
  };

  const scholarshipAnalysis = scholarshipResult?.scholarship_matches || {};
  const fetchOfficialInternships = async (keyword = "") => {
  setInternshipCatalogueLoading(true);
  setInternshipCatalogueError("");

  try {
    const response = await axios.get(`${API}/opportunities/internships`, {
      params: keyword.trim() ? { keyword: keyword.trim() } : {}
    });

    setOfficialInternships(response.data?.internships || []);
    setOfficialInternshipDirectories(response.data?.official_directories || []);
  } catch (err) {
    setInternshipCatalogueError(
      err.response?.data?.detail || "Could not load official internship listings."
    );
  } finally {
    setInternshipCatalogueLoading(false);
  }
};

const fetchOfficialScholarships = async (keyword = "") => {
  setScholarshipCatalogueLoading(true);
  setScholarshipCatalogueError("");

  try {
    const response = await axios.get(`${API}/opportunities/scholarships`, {
      params: keyword.trim() ? { keyword: keyword.trim() } : {}
    });

    const records = response.data?.scholarships || [];
    setOfficialScholarships(records.map((item) => ({
      ...item,
      title: item.title || item.name || item.scholarship_name || "",
      category: item.category || (
        Array.isArray(item.category_tags)
          ? item.category_tags.join(", ")
          : item.category_tags || ""
      ),
      eligibility: item.eligibility || item.eligibility_note || "",
      deadline: item.deadline || item.application_deadline || "",
      benefits: item.benefits || item.award_amount || "",
      provider: item.provider || item.organization || item.source_name || ""
    })));
  } catch (err) {
    setScholarshipCatalogueError(
      err.response?.data?.detail || "Could not load official scholarship listings."
    );
  } finally {
    setScholarshipCatalogueLoading(false);
  }
};

const applyToOfficialOpportunity = async (item, type) => {
  const title = item.title || item.name || item.scholarship_name;

  if (!title) {
    alert("Opportunity title is missing.");
    return;
  }

  try {
    const response = await axios.post(`${API}/student-portal/applications`, {
      opportunity_title: title,
      opportunity_type: type,
      organization: item.organization || item.provider || null,
      source_url:
        item.apply_url ||
        item.application_url ||
        item.source_url ||
        null,
      deadline: item.deadline || null,
      notes: `Official catalogue reference: ${item.id || item.scholarship_id || "Not available"}. Source: ${item.source_name || "Official catalogue"}`,
    });

    alert(response.data?.message || "Application added to your tracker.");
  } catch (err) {
    alert(
      err.response?.data?.detail ||
      "Could not add this opportunity. Please login with your student account."
    );
  }
};
useEffect(() => {
  if (activePage !== "Internships" && activePage !== "Scholarships") return;

  const timer = setTimeout(() => {
    if (activePage === "Internships") {
      fetchOfficialInternships(internshipSearch);
    } else if (activePage === "Scholarships") {
      fetchOfficialScholarships(scholarshipSearch);
    }
  }, 350);

  return () => clearTimeout(timer);
}, [activePage, internshipSearch, scholarshipSearch]);


  const analyzeStudent = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);

    try {
      const payload = {
        attendance: Number(form.attendance),
        internal_marks: Number(form.internal_marks),
        backlogs: Number(form.backlogs),
        skills: form.skills.split(",").map((s) => s.trim()).filter(Boolean),
        career_interest: form.career_interest,
        percentage: Number(form.percentage),
        category: form.category,
        annual_income: Number(form.annual_income),
      };

      const response = await axios.post(`${API}/agents/analyze`, payload);
      setResult(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Could not connect to the backend. Please check whether FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  // Stop the camera and release browser camera access.
  const stopStudentCamera = () => {
    cameraStreamRef.current?.getTracks().forEach((track) => track.stop());
    cameraStreamRef.current = null;
    setCameraOpen(false);
  };

  const clearStudentPhoto = () => {
    stopStudentCamera();
    setStudentPhotoFile(null);
    setStudentPhotoPreview("");
  };

  const selectStudentPhoto = (event) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) {
      setStudentError("Please choose a JPG, PNG or WebP image.");
      event.target.value = "";
      return;
    }

    if (file.size > 5 * 1024 * 1024) {
      setStudentError("Photo size must be 5 MB or less.");
      event.target.value = "";
      return;
    }

    setStudentError("");
    setStudentPhotoFile(file);
    setStudentPhotoPreview(URL.createObjectURL(file));
    stopStudentCamera();
  };

  const startStudentCamera = async () => {
    try {
      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error("Camera is unavailable in this browser. Use image upload instead.");
      }
      stopStudentCamera();
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user" },
        audio: false,
      });
      cameraStreamRef.current = stream;
      setCameraOpen(true);
    } catch (error) {
      setStudentError(error.message || "Camera permission denied. You can upload a photo instead.");
    }
  };

  const captureStudentPhoto = () => {
    const video = videoRef.current;
    if (!video?.videoWidth) {
      setStudentError("Camera is not ready yet. Please wait a moment.");
      return;
    }

    const canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext("2d").drawImage(video, 0, 0);

    canvas.toBlob((blob) => {
      if (!blob) {
        setStudentError("Could not capture the photo. Please try again.");
        return;
      }
      const file = new File([blob], "student-profile.jpg", { type: "image/jpeg" });
      setStudentPhotoFile(file);
      setStudentPhotoPreview(URL.createObjectURL(file));
      setStudentError("");
      stopStudentCamera();
    }, "image/jpeg", 0.9);
  };

  // Open add form
  const openAddForm = () => {
    clearStudentPhoto();
    setStudentForm(emptyStudent);
    setEditingId(null);
    setStudentMessage("");
    setStudentError("");
    setShowStudentForm(true);
  };

  // Open edit form
  const openEditForm = (student) => {
    clearStudentPhoto();
    setStudentPhotoPreview(student.photo_url || "");
    setStudentForm({
      student_id: student.student_id,
      name: student.name,
      email: student.email,
      department: student.department,
      semester: student.semester,
    });
    setEditingId(student.id);
    setStudentMessage("");
    setStudentError("");
    setShowStudentForm(true);
  };

  // Register/update student, then upload the selected profile photo.
  const saveStudent = async (e) => {
    e.preventDefault();
    setStudentError("");
    setStudentMessage("");

    const payload = {
      ...studentForm,
      semester: Number(studentForm.semester),
    };

    try {
      let studentId = editingId;

      if (editingId) {
        const { student_id, ...updatePayload } = payload;
        await axios.put(`${API}/students/${editingId}`, updatePayload);
      } else {
        const response = await axios.post(`${API}/students/register`, payload);
        studentId = response.data?.id;
        if (!studentId) {
          throw new Error("Student was saved, but the server did not return its ID.");
        }
      }

      if (studentPhotoFile) {
        try {
          const formData = new FormData();
          formData.append("photo", studentPhotoFile);
          await axios.post(`${API}/students/${studentId}/photo`, formData);
        } catch (photoError) {
          setEditingId(studentId);
          setShowStudentForm(true);
          setStudentError(
            `Student record saved, but photo upload failed: ${
              photoError.response?.data?.detail || photoError.message || "Please try again."
            }`
          );
          await fetchStudents();
          return;
        }
      }

      setStudentMessage(editingId ? "Student updated successfully." : "Student registered successfully.");
      setShowStudentForm(false);
      setStudentForm(emptyStudent);
      setEditingId(null);
      clearStudentPhoto();
      await fetchStudents();
    } catch (err) {
      setStudentError(
        err.response?.data?.detail ||
        err.message ||
        "Student operation failed. Please try again."
      );
    }
  };

  // Delete student
  const deleteStudent = async (id, name) => {
    const confirmed = window.confirm(
      `Are you sure you want to delete ${name}?`
    );

    if (!confirmed) return;

    setStudentError("");
    setStudentMessage("");

    try {
      const response = await axios.delete(`${API}/students/${id}`);
      setStudentMessage(response.data.message || "Student deleted successfully.");
      await fetchStudents();
    } catch (err) {
      setStudentError(
        err.response?.data?.detail || "Could not delete student."
      );
    }
  };

  // EduGuard AI Copilot API
  const sendCopilotMessage = async (suggestedMessage) => {
    const message = (suggestedMessage ?? copilotInput).trim();

    if (!message || copilotLoading) return;

    if (auth?.role !== "student" && !copilotStudentId) {
      setCopilotError("Please select a student first.");
      return;
    }

    setCopilotMessages((previous) => [
      ...previous,
      { role: "user", text: message }
    ]);
    setCopilotInput("");
    setCopilotLoading(true);
    setCopilotError("");

    try {
      const payload = {
        message,
        history: copilotMessages.slice(-12).map(({ role, text }) => ({
          role,
          text
        }))
      };

      if (auth?.role !== "student") {
        payload.student_id = Number(copilotStudentId);
      }

      const response = await axios.post(`${API}/copilot/chat`, payload);

      setCopilotMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          text: response.data.reply || "I could not prepare a response. Please try again."
        }
      ]);
    } catch (err) {
      setCopilotError(
        err.response?.data?.detail ||
        "Unable to connect to EduGuard AI Copilot. Check the backend."
      );
    } finally {
      setCopilotLoading(false);
    }
  };

  const resetCopilotChat = () => {
    setCopilotMessages([
      {
        role: "assistant",
        text: "New conversation started. Ask me about attendance, backlogs, internal marks, career guidance or scholarships."
      }
    ]);
    setCopilotError("");
    setCopilotInput("");
  };

  // Student Success Action Plan API functions
  const fetchActionPlans = async (studentId) => {
    if (!studentId) {
      setActionPlans([]);
      return;
    }
    setActionLoading(true);
    setActionError("");
    try {
      const response = await axios.get(`${API}/action-plans/student/${studentId}`);
      setActionPlans(response.data.action_plans || []);
    } catch (err) {
      setActionError(err.response?.data?.detail || "Could not load the student's action plans.");
      setActionPlans([]);
    } finally {
      setActionLoading(false);
    }
  };

  const generateStudentActionPlan = async () => {
    if (!actionStudentId) {
      setActionError("Please select a student first.");
      return;
    }
    setActionGenerating(true);
    setActionError("");
    setActionMessage("");
    try {
      const response = await axios.post(`${API}/action-plans/generate/${actionStudentId}`);
      setActionMessage(response.data.message || "Success plan generated.");
      await fetchActionPlans(actionStudentId);
    } catch (err) {
      setActionError(err.response?.data?.detail || "Could not generate the action plan.");
    } finally {
      setActionGenerating(false);
    }
  };

  const updateActionTask = async (taskId, status) => {
    setUpdatingTaskId(taskId);
    setActionError("");
    setActionMessage("");
    try {
      await axios.patch(`${API}/action-plans/tasks/${taskId}`, { status });
      setActionMessage("Task progress updated.");
      await fetchActionPlans(actionStudentId);
    } catch (err) {
      setActionError(err.response?.data?.detail || "Could not update this task.");
    } finally {
      setUpdatingTaskId(null);
    }
  };

  useEffect(() => {
    if (activePage === "AI Copilot" && students.length > 0 && !copilotStudentId) {
      setCopilotStudentId(String(students[0].id));
    }
  }, [activePage, students, copilotStudentId]);

  // Start a clean chat when the selected student changes.
  useEffect(() => {
    if (copilotStudentId) {
      setCopilotMessages([
        {
          role: "assistant",
          text: "Hello! I am EduGuard AI Copilot. Ask me about attendance, backlogs, internal marks, career guidance or scholarships."
        }
      ]);
      setCopilotError("");
    }
  }, [copilotStudentId]);

  useEffect(() => {
    if (activePage === "Student Success Plan" && students.length > 0 && !actionStudentId) {
      setActionStudentId(String(students[0].id));
    }
  }, [activePage, students, actionStudentId]);

  useEffect(() => {
    if (activePage === "Student Success Plan" && actionStudentId) {
      fetchActionPlans(actionStudentId);
    }
  }, [activePage, actionStudentId]);

  const filteredStudents = students.filter((student) => {
    const query = searchTerm.toLowerCase();

    return (
      student.name.toLowerCase().includes(query) ||
      student.student_id.toLowerCase().includes(query) ||
      student.email.toLowerCase().includes(query) ||
      student.department.toLowerCase().includes(query)
    );
  });

  const stats = [
    {
      title: "Registered Students",
      value: totalStudents,
      note: "Live MySQL database records",
      icon: Users,
    },
    {
      title: "ML Model Accuracy",
      value: "70.51%",
      note: "Research dataset test result",
      icon: Activity,
    },
    {
      title: "AI Support Agents",
      value: "04",
      note: "Academic, Career, Internship, Scholarship",
      icon: BrainCircuit,
    },
    {
      title: "Career Guidance",
      value: "Active",
      note: "Skill gap analysis enabled",
      icon: TrendingUp,
    },
  ];

  const analysis = result?.student_analysis || result;

  const currentActionPlan = actionPlans[0] || null;
  const actionTasks = currentActionPlan?.tasks || [];
  const completedActionTasks = actionTasks.filter((task) => task.status === "Completed").length;
  const actionProgress = actionTasks.length
    ? Math.round((completedActionTasks / actionTasks.length) * 100)
    : 0;
  const selectedActionStudent = students.find(
    (student) => String(student.id) === String(actionStudentId)
  );

  // Academic alerts are derived from the latest records returned by the faculty API.
  // They are support prompts, not automated academic decisions.
  const academicAlerts = facultyStudents.flatMap((student) => {
    const alerts = [];
    const attendance = student.attendance == null ? null : Number(student.attendance);
    const marks = student.internal_marks == null ? null : Number(student.internal_marks);
    const backlogs = student.backlogs == null ? null : Number(student.backlogs);

    if (attendance !== null && Number.isFinite(attendance) && attendance < 75) {
      alerts.push({
        id: `${student.id}-attendance`,
        student,
        type: "Attendance",
        level: "Needs attention",
        message: `Attendance is ${attendance}%, below the 75% reference threshold.`,
        suggestion: "Discuss attendance barriers and agree on a practical attendance plan."
      });
    }

    if (backlogs !== null && Number.isFinite(backlogs) && backlogs > 0) {
      alerts.push({
        id: `${student.id}-backlogs`,
        student,
        type: "Backlogs",
        level: "Follow-up suggested",
        message: `${backlogs} backlog${backlogs === 1 ? "" : "s"} recorded.`,
        suggestion: "Review pending subjects and plan faculty or peer-learning support."
      });
    }

    if (marks !== null && Number.isFinite(marks) && marks < 40) {
      alerts.push({
        id: `${student.id}-marks`,
        student,
        type: "Internal marks",
        level: "Needs attention",
        message: `Internal marks are ${marks}/100, below the 40-mark reference point.`,
        suggestion: "Identify difficult topics and arrange a discussion or revision support."
      });
    }

    return alerts;
  });
// Set the correct landing page for student accounts.
// Keep this hook outside all conditional blocks.
useEffect(() => {
  if (auth?.role === "student") {
    setActivePage("Student Portal");
  }
}, [auth?.role]);

  const navItems = [
    { name: "Dashboard", icon: LayoutDashboard },
    { name: "Admin Dashboard", icon: ShieldCheck },
    { name: "Students", icon: GraduationCap },
    { name: "Academic Performance", icon: BookOpen },
    { name: "AI Risk Analysis", icon: BrainCircuit },
    { name: "Faculty Dashboard", icon: ClipboardList },
    { name: "Internships", icon: BriefcaseBusiness },
    { name: "Career Guidance", icon: TrendingUp },
    { name: "Scholarships", icon: Award },
    { name: "Student Success Plan", icon: Target },
    { name: "AI Copilot", icon: MessageCircle },
    { name: "Academic Alerts", icon: Bell },
    { name: "Student Portal", icon: GraduationCap },
    { name: "Confidential Inbox", icon: ShieldCheck },
    { name: "Forwarded Support", icon: MessageCircle },
  ];

  // Admin-only pages are hidden from faculty accounts.
  const visibleNavItems =
  auth?.role === "student"
    ? navItems.filter((item) =>
        ["Student Portal", "AI Copilot", "Internships", "Scholarships"].includes(item.name)
      )
    : auth?.role === "admin"
      ? navItems
      : navItems.filter(
          (item) =>
            item.name !== "Admin Dashboard" &&
            item.name !== "Students" &&
            item.name !== "Student Portal"
        );

  if (!auth?.access_token) {
    return selectedRole
      ? <LoginPage selectedRole={selectedRole} onBack={() => setSelectedRole("")} onLogin={setAuth} />
      : <WelcomePage onSelectRole={setSelectedRole} />;
  }

  return (
    <div className="app-shell">
      <aside className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={25} /></div>
          <div>
            <h2>EduGuard <span>AI</span></h2>
            <small>Student Success Platform</small>
          </div>
        </div>

        <div className="nav-label">MAIN MENU</div>

        <nav>
          {visibleNavItems.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${activePage === item.name ? "active" : ""}`}
                onClick={() => {
                  setActivePage(item.name);
                  setMenuOpen(false);
                  if (item.name === "Students" || item.name === "Student Success Plan" || item.name === "AI Copilot") fetchStudents();
                  if (item.name === "Academic Alerts") fetchFacultyStudents();
                }}
              >
                <Icon size={19} />
                {item.name}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="help-card">
            <Sparkles size={20} />
            <h4>AI Student Support</h4>
            <p>Turn student data into meaningful guidance.</p>
          </div>

          <button className="nav-item">
            <Settings size={19} /> Settings
          </button>

          <div className="profile">
            <div className="avatar">EG</div>
            <div>
              <strong>{auth?.name || auth?.email || "EduGuard User"}</strong>
              <small>{auth?.role === "admin" ? "Administrator" : "Faculty"}</small>
              <button
                type="button"
                onClick={handleLogout}
                style={{ marginTop: "7px", padding: "5px 9px", border: "1px solid #cbd5e1", borderRadius: "7px", background: "transparent", color: "inherit", cursor: "pointer", fontSize: "12px" }}
              >
                Sign out
              </button>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <button
            className="mobile-menu"
            onClick={() => setMenuOpen(!menuOpen)}
          >
            <Menu size={22} />
          </button>

          <div className="breadcrumb">
            Pages / <strong>{activePage}</strong>
          </div>

          <div className="top-actions">
            <div className="top-avatar">EG</div>
          </div>
        </header>

        {/* DASHBOARD PAGE */}
        {activePage === "Dashboard" && (
          <>
            <section className="page-heading">
              <div>
                <p className="eyebrow">OVERVIEW</p>
                <h1>Dashboard</h1>
                <p className="subheading">
                  Monitor student success and explore AI-powered support.
                </p>
              </div>
              <div className="date-chip">
                <Activity size={16} /> AI-powered platform
              </div>
            </section>

            <section className="stats-grid">
              {stats.map((item) => {
                const Icon = item.icon;

                return (
                  <div className="stat-card" key={item.title}>
                    <div className="stat-top">
                      <div className="stat-icon"><Icon size={21} /></div>
                      <ArrowUpRight size={17} className="muted-icon" />
                    </div>
                    <p>{item.title}</p>
                    <h2>{item.value}</h2>
                    <small>{item.note}</small>
                  </div>
                );
              })}
            </section>

            <section className="content-grid">
              <div className="panel analysis-panel">
                <div className="panel-heading">
                  <div>
                    <div className="heading-icon">
                      <BrainCircuit size={20} />
                    </div>
                    <h2>AI Student Analysis</h2>
                    <p>Enter student details to receive support recommendations.</p>
                  </div>
                  <span className="live-tag"><span /> AI AGENTS</span>
                </div>

                <form onSubmit={analyzeStudent}>
                  <div className="form-section-title">
                    <BookOpen size={17} /> Academic Information
                  </div>

                  <div className="form-grid">
                    <label>Attendance (%)
                      <input name="attendance" type="number" min="0" max="100" value={form.attendance} onChange={update} required />
                    </label>

                    <label>Internal Marks
                      <input name="internal_marks" type="number" min="0" max="100" value={form.internal_marks} onChange={update} required />
                    </label>

                    <label>Number of Backlogs
                      <input name="backlogs" type="number" min="0" value={form.backlogs} onChange={update} required />
                    </label>

                    <label>Previous Percentage
                      <input name="percentage" type="number" min="0" max="100" value={form.percentage} onChange={update} required />
                    </label>
                  </div>

                  <div className="form-section-title second-title">
                    <BriefcaseBusiness size={17} /> Career & Eligibility Information
                  </div>

                  <div className="form-grid">
                    <label className="full-field">Skills (comma separated)
                      <input name="skills" value={form.skills} onChange={update} placeholder="Python, SQL, Git" />
                    </label>

                    <label>Career Interest
                      <select name="career_interest" value={form.career_interest} onChange={update}>
                        <option>Python Developer</option>
                        <option>Web Developer</option>
                        <option>Data Analyst</option>
                        <option>Machine Learning Engineer</option>
                      </select>
                    </label>

                    <label>Category
                      <select name="category" value={form.category} onChange={update}>
                        <option>General</option>
                        <option>OBC</option>
                        <option>SC</option>
                        <option>ST</option>
                        <option>EWS</option>
                      </select>
                    </label>

                    <label className="full-field">Annual Family Income (â‚¹)
                      <input name="annual_income" type="number" min="0" value={form.annual_income} onChange={update} required />
                    </label>
                  </div>

                  <button className="analyze-button" type="submit" disabled={loading}>
                    {loading
                      ? <><LoaderCircle className="spin" size={18} /> Analyzing...</>
                      : <><Sparkles size={18} /> Analyze Student <ArrowUpRight size={17} /></>}
                  </button>

                  {error && (
                    <div className="error-message">
                      <AlertCircle size={18} /> {error}
                    </div>
                  )}
                </form>
              </div>

              <div className="panel insights-panel">
                <div className="panel-heading">
                  <div>
                    <div className="heading-icon purple">
                      <Sparkles size={20} />
                    </div>
                    <h2>AI Insights</h2>
                    <p>Analysis results from your AI agents.</p>
                  </div>
                </div>

                {!result && !loading && (
                  <div className="empty-state">
                    <div className="empty-illustration">
                      <BrainCircuit size={38} />
                    </div>
                    <h3>Ready to analyze</h3>
                    <p>
                      Submit student information to see academic recommendations,
                      career skill gaps, internship matches and scholarship screening.
                    </p>
                  </div>
                )}

                {loading && (
                  <div className="empty-state">
                    <LoaderCircle className="spin" size={35} />
                    <h3>AI agents are working</h3>
                    <p>Analyzing the submitted student information...</p>
                  </div>
                )}

                {result && (
                  <div className="results">
                    <div className="success-banner">
                      <CheckCircle2 size={18} /> Analysis completed successfully
                    </div>

                    <div className="result-block">
                      <h3><GraduationCap size={17} /> Academic Recommendations</h3>
                      {(analysis.academic_analysis?.recommendations || []).map((item, i) => (
                        <p className="result-line" key={i}>â€¢ {item}</p>
                      ))}
                      {(analysis.academic_analysis?.mentor_alerts || []).map((item, i) => (
                        <p className="alert-line" key={i}>âš  {item}</p>
                      ))}
                    </div>

                    <div className="result-block">
                      <h3><BrainCircuit size={17} /> Career Skill Gaps</h3>
                      <p className="result-muted">
                        Target: {analysis.career_analysis?.career_interest || form.career_interest}
                      </p>
                      {(analysis.career_analysis?.skill_gaps || []).length > 0
                        ? analysis.career_analysis.skill_gaps.map((skill, i) => (
                            <span className="skill-chip" key={i}>{skill}</span>
                          ))
                        : <p className="result-line">No skill gaps identified.</p>
                      }
                      {(analysis.career_analysis?.recommendations || []).map((item, i) => (
                        <p className="result-line" key={i}>â€¢ {item}</p>
                      ))}
                    </div>

                    <div className="result-block">
                      <h3><BriefcaseBusiness size={17} /> Internship Matches</h3>
                      <p className="result-muted">
                        Total matches: {analysis.internship_matches?.total_matches || 0}
                      </p>
                      {(analysis.internship_matches?.internships || []).map((item, i) => (
                        <div className="opportunity-card" key={i}>
                          <strong>{item.title}</strong>
                          <p>{item.company}</p>
                          <p>{item.duration} Â· {item.mode}</p>
                          <span className="skill-chip">{item.match_percentage}% Match</span>
                          <p className="result-muted">
                            Matched skills: {(item.matched_skills || []).join(", ") || "None"}
                          </p>
                          <p className="result-muted">
                            Missing skills: {(item.missing_skills || []).join(", ") || "None"}
                          </p>
                          <a href={item.apply_url} target="_blank" rel="noreferrer">
                            View opportunity â†—
                          </a>
                        </div>
                      ))}
                      <p className="disclaimer">{analysis.internship_matches?.notice}</p>
                    </div>

                    <div className="result-block">
                      <h3><Award size={17} /> Scholarship Screening</h3>
                      <p className="result-muted">
                        Potential matches: {analysis.scholarship_matches?.total_matches || 0}
                      </p>
                      {(analysis.scholarship_matches?.matched_scholarships || []).map((item, i) => (
                        <div className="opportunity-card" key={i}>
                          <strong>{item.name}</strong>
                          <p>{item.status}</p>
                          <p className="result-muted">
                            Minimum percentage: {item.minimum_percentage}%
                          </p>
                          <p className="result-muted">
                            Income limit: â‚¹{Number(item.income_limit).toLocaleString("en-IN")}
                          </p>
                        </div>
                      ))}
                      <p className="disclaimer">{analysis.scholarship_matches?.notice}</p>
                    </div>

                    <p className="disclaimer">
                      Prototype output only. Internship and scholarship entries are
                      demonstration data. Verify official opportunities and eligibility independently.
                    </p>
                  </div>
                )}
              </div>
            </section>
          </>
        )}

        {/* ADMIN DASHBOARD PAGE */}
        {activePage === "Admin Dashboard" && (
          <section className="students-page admin-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">ADMINISTRATION Â· SYSTEM OVERVIEW</p>
                <h1>Admin Dashboard</h1>
                <p className="subheading">Review registered students, academic coverage, ML profiles and mentor support activity.</p>
              </div>
              <button className="refresh-btn" onClick={fetchAdminOverview} disabled={adminLoading}>
                <RefreshCw size={17} className={adminLoading ? "spin" : ""} /> Refresh
              </button>
            </div>

            {adminError && <div className="error-message student-notice"><AlertCircle size={18} /> {adminError}</div>}

            <div className="faculty-summary-grid admin-summary-grid">
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><Users size={23} /></div>
                <div><p>Registered students</p><h2>{totalStudents}</h2><small>Live records from MySQL</small></div>
              </div>
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><BrainCircuit size={23} /></div>
                <div><p>Saved ML profiles</p><h2>{facultyStudents.filter((item) => item.ml_profile_available).length}</h2><small>Profiles available for review</small></div>
              </div>
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><ClipboardList size={23} /></div>
                <div><p>Open mentor follow-ups</p><h2>{facultyStudents.reduce((sum, item) => sum + (item.open_mentor_notes || 0), 0)}</h2><small>Pending or in progress</small></div>
              </div>
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><BookOpen size={23} /></div>
                <div><p>Students with academic data</p><h2>{facultyStudents.filter((item) => item.attendance != null || item.internal_marks != null || item.backlogs != null).length}</h2><small>At least one latest record available</small></div>
              </div>
            </div>

            <div className="student-table-panel">
              <div className="student-table-heading">
                <div>
                  <h2>Demo Cohort ML Overview</h2>
                  <p>Batch predictions from the saved synthetic DEMO26 student profiles.</p>
                </div>
                <button className="refresh-btn" onClick={fetchBulkDemoPredictions} disabled={bulkDemoLoading}>
                  <RefreshCw size={16} className={bulkDemoLoading ? "spin" : ""} /> Refresh ML results
                </button>
              </div>

              {bulkDemoError && <div className="error-message student-notice"><AlertCircle size={18} /> {bulkDemoError}</div>}
              {bulkDemoLoading && !bulkDemoPredictions ? (
                <div className="table-empty"><LoaderCircle className="spin" size={28} /><p>Loading bulk ML predictions...</p></div>
              ) : bulkDemoPredictions ? (
                <>
                  <div className="faculty-summary-grid admin-summary-grid">
                    <div className="student-summary faculty-summary-card">
                      <div className="student-summary-icon"><Users size={22} /></div>
                      <div><p>Demo students</p><h2>{bulkDemoPredictions.total_demo_students ?? 0}</h2><small>DEMO26 cohort</small></div>
                    </div>
                    <div className="student-summary faculty-summary-card">
                      <div className="student-summary-icon"><CheckCircle2 size={22} /></div>
                      <div><p>Predictions generated</p><h2>{bulkDemoPredictions.predicted_count ?? 0}</h2><small>{bulkDemoPredictions.missing_profile_count ?? 0} profiles missing</small></div>
                    </div>
                    <div className="student-summary faculty-summary-card">
                      <div className="student-summary-icon"><AlertCircle size={22} /></div>
                      <div><p>Dropout class estimate</p><h2>{bulkDemoPredictions.outcome_summary?.Dropout ?? 0}</h2><small>Model output; not confirmed outcomes</small></div>
                    </div>
                    <div className="student-summary faculty-summary-card">
                      <div className="student-summary-icon"><GraduationCap size={22} /></div>
                      <div><p>Graduate class estimate</p><h2>{bulkDemoPredictions.outcome_summary?.Graduate ?? 0}</h2><small>Model output; not confirmed outcomes</small></div>
                    </div>
                  </div>

                  <div className="student-table-heading">
                    <div><h3>Predicted outcome distribution</h3><p>Counts returned by the current research prototype model.</p></div>
                  </div>
                  <div className="alerts-summary-grid">
                    <article className="alerts-summary-card"><span className="alerts-summary-icon"><AlertCircle size={20} /></span><small>Dropout estimate</small><strong>{bulkDemoPredictions.outcome_summary?.Dropout ?? 0}</strong></article>
                    <article className="alerts-summary-card"><span className="alerts-summary-icon"><Activity size={20} /></span><small>Enrolled estimate</small><strong>{bulkDemoPredictions.outcome_summary?.Enrolled ?? 0}</strong></article>
                    <article className="alerts-summary-card"><span className="alerts-summary-icon"><GraduationCap size={20} /></span><small>Graduate estimate</small><strong>{bulkDemoPredictions.outcome_summary?.Graduate ?? 0}</strong></article>
                  </div>

                  <div className="table-scroll">
                    <table className="students-table">
                      <thead><tr><th>Student ID</th><th>Name</th><th>Department</th><th>Semester</th><th>Model estimate</th><th>Dropout probability</th></tr></thead>
                      <tbody>
                        {(bulkDemoPredictions.students || []).map((student) => (
                          <tr key={student.student_id}>
                            <td><strong>{student.student_id}</strong></td>
                            <td>{student.student_name}</td>
                            <td>{student.department || "â€”"}</td>
                            <td>{student.semester ?? "â€”"}</td>
                            <td><span className={`faculty-status ${student.predicted_outcome === "Dropout" ? "pending" : "available"}`}>{student.predicted_outcome || "â€”"}</span></td>
                            <td>{student.probabilities?.Dropout == null ? "â€”" : `${Number(student.probabilities.Dropout).toFixed(2)}%`}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  <div className="table-footer">Showing {(bulkDemoPredictions.students || []).length} synthetic demo predictions</div>
                  <p className="disclaimer">{bulkDemoPredictions.notice || "Synthetic demo profiles only. These are model estimates, not actual student outcomes."}</p>
                </>
              ) : (
                <div className="table-empty"><BrainCircuit size={28} /><p>Bulk ML results have not been loaded.</p></div>
              )}
            </div>

            {adminLoading ? (
              <div className="student-table-panel table-empty admin-loading"><LoaderCircle className="spin" size={30} /><p>Loading system overview...</p></div>
            ) : (
              <>
                <div className="admin-quick-actions">
                  <div className="student-table-panel admin-action-card">
                    <div className="admin-action-icon"><GraduationCap size={22} /></div>
                    <div><h2>Student Management</h2><p>Register students, update details, search records or remove a test record.</p><button className="edit-student-btn" onClick={() => setActivePage("Students")}>Manage Students <ArrowUpRight size={15} /></button></div>
                  </div>
                  <div className="student-table-panel admin-action-card">
                    <div className="admin-action-icon"><ClipboardList size={22} /></div>
                    <div><h2>Faculty & Mentor Support</h2><p>Review academic context and monitor supportive follow-up notes.</p><button className="edit-student-btn" onClick={() => setActivePage("Faculty Dashboard")}>Open Faculty Dashboard <ArrowUpRight size={15} /></button></div>
                  </div>
                  <div className="student-table-panel admin-action-card">
                    <div className="admin-action-icon"><Activity size={22} /></div>
                    <div><h2>AI Risk Analysis</h2><p>Review model estimates and feature explanations for saved ML profiles.</p><button className="edit-student-btn" onClick={() => setActivePage("AI Risk Analysis")}>Open AI Analysis <ArrowUpRight size={15} /></button></div>
                  </div>
                </div>

                <div className="student-table-panel">
                  <div className="student-table-heading"><div><h2>Student Records Snapshot</h2><p>Current student records and availability of academic and ML information.</p></div></div>
                  {facultyStudents.length === 0 ? (
                    <div className="table-empty"><Users size={30} /><p>No student records available.</p></div>
                  ) : (
                    <div className="table-scroll">
                      <table className="students-table">
                        <thead><tr><th>Student</th><th>Department</th><th>Semester</th><th>Academic Data</th><th>ML Profile</th><th>Open Notes</th></tr></thead>
                        <tbody>
                          {facultyStudents.map((student) => (
                            <tr key={student.id}>
                              <td><strong>{student.name}</strong><br /><small>{student.student_id}</small></td>
                              <td>{student.department}</td><td>{student.semester}</td>
                              <td>{student.attendance == null && student.internal_marks == null && student.backlogs == null ? "Not available" : `${student.attendance ?? "â€”"}% Â· ${student.internal_marks ?? "â€”"} marks Â· ${student.backlogs ?? "â€”"} backlogs`}</td>
                              <td><span className={`faculty-status ${student.ml_profile_available ? "available" : "missing"}`}>{student.ml_profile_available ? "Available" : "Not saved"}</span></td>
                              <td>{student.open_mentor_notes || 0}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                  <div className="table-footer">Showing {facultyStudents.length} student records</div>
                </div>

                <div className="student-table-panel">
                  <div className="student-table-heading">
                    <div><h2>Recent Mentor Activity</h2><p>Latest support notes recorded by faculty mentors.</p></div>
                    <button className="edit-student-btn" onClick={() => setActivePage("Faculty Dashboard")}>View all in Faculty Dashboard</button>
                  </div>
                  {adminMentorNotes.length === 0 ? (
                    <div className="table-empty"><ClipboardList size={28} /><p>No mentor activity has been recorded yet.</p></div>
                  ) : (
                    <div className="faculty-note-list">
                      {[...adminMentorNotes].sort((a, b) => new Date(b.created_at || 0) - new Date(a.created_at || 0)).slice(0, 5).map((note) => (
                        <div className="faculty-note-card" key={note.id}>
                          <div className="faculty-note-heading">
                            <div><strong>{note.faculty_name || "Faculty Mentor"}</strong><small>Created: {note.created_at ? new Date(note.created_at).toLocaleString() : "â€”"}</small></div>
                            <span className={`faculty-status ${note.status === "Completed" ? "available" : "pending"}`}>{note.status || "Pending"}</span>
                          </div>
                          <p>{note.note}</p>
                          <div className="faculty-note-footer"><small><CalendarDays size={14} /> Follow-up: {note.follow_up_date || "Not scheduled"}</small></div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </>
            )}

            <div className="admin-prototype-notice">
              <AlertCircle size={18} />
              <p><strong>ML review note:</strong> Predictions are prototype estimates based on a historical research dataset, not confirmed student outcomes or automated decisions.</p>
            </div>
          </section>
        )}

        {/* STUDENTS MANAGEMENT PAGE */}
        {activePage === "Students" && (
          <section className="students-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">DATABASE MANAGEMENT</p>
                <h1>Student Management</h1>
                <p className="subheading">
                  Manage registered students stored in your MySQL database.
                </p>
              </div>

              {auth?.role === "admin" && (
                <button className="add-student-btn" onClick={openAddForm}>
                  <UserPlus size={18} /> Add Student
                </button>
              )}
            </div>

            <div className="student-summary">
              <div className="student-summary-icon"><Users size={24} /></div>
              <div>
                <p>Total Registered Students</p>
                <h2>{totalStudents}</h2>
                <small>Live records from MySQL database</small>
              </div>
              <button className="refresh-btn" onClick={fetchStudents} disabled={studentsLoading}>
                <RefreshCw size={17} className={studentsLoading ? "spin" : ""} />
                Refresh
              </button>
            </div>

            {studentMessage && (
              <div className="success-banner student-notice">
                <CheckCircle2 size={18} /> {studentMessage}
              </div>
            )}

            {studentError && (
              <div className="error-message student-notice">
                <AlertCircle size={18} /> {studentError}
              </div>
            )}

            {auth?.role === "admin" && showStudentForm && (
              <div className="student-form-panel">
                <div className="student-form-heading">
                  <div>
                    <h2>{editingId ? "Edit Student" : "Register New Student"}</h2>
                    <p>Enter the student's information below.</p>
                  </div>
                  <button
                    className="close-form-btn"
                    type="button"
                    onClick={() => setShowStudentForm(false)}
                  >
                    <X size={20} />
                  </button>
                </div>

                <form onSubmit={saveStudent}>
                  <div className="form-grid">
                    <label>Student ID
                      <input
                        name="student_id"
                        value={studentForm.student_id}
                        onChange={updateStudentForm}
                        placeholder="e.g. CSE2026001"
                        disabled={Boolean(editingId)}
                        required
                      />
                    </label>

                    <label>Full Name
                      <input
                        name="name"
                        value={studentForm.name}
                        onChange={updateStudentForm}
                        placeholder="Enter full name"
                        required
                      />
                    </label>

                    <label>Email Address
                      <input
                        name="email"
                        type="email"
                        value={studentForm.email}
                        onChange={updateStudentForm}
                        placeholder="student@example.com"
                        required
                      />
                    </label>

                    <label>Department
                      <select
                        name="department"
                        value={studentForm.department}
                        onChange={updateStudentForm}
                      >
                        <option>Computer Science</option>
                        <option>Information Technology</option>
                        <option>Electronics</option>
                        <option>Mechanical</option>
                        <option>Civil</option>
                        <option>Electrical</option>
                      </select>
                    </label>

                    <label>Semester
                      <select
                        name="semester"
                        value={studentForm.semester}
                        onChange={updateStudentForm}
                      >
                        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((sem) => (
                          <option key={sem} value={sem}>{sem}</option>
                        ))}
                      </select>
                    </label>
                  </div>


                  <div className="student-photo-editor">
                    <div className="student-photo-preview">
                      {studentPhotoPreview ? (
                        <img src={studentPhotoPreview} alt="Student profile preview" />
                      ) : (
                        <UserRound size={34} />
                      )}
                    </div>
                    <div className="student-photo-controls">
                      <strong>Student Profile Photo</strong>
                      <p>Choose an image or capture a photo using the camera. JPG, PNG or WebP; maximum 5 MB.</p>
                      <div className="student-photo-buttons">
                        <label className="student-photo-action">
                          <Upload size={16} /> Choose Photo
                          <input
                            type="file"
                            accept="image/jpeg,image/png,image/webp"
                            onChange={selectStudentPhoto}
                          />
                        </label>
                        <button type="button" className="student-photo-action" onClick={startStudentCamera}>
                          <Camera size={16} /> Open Camera
                        </button>
                        {studentPhotoPreview && (
                          <button type="button" className="student-photo-clear" onClick={clearStudentPhoto}>
                            Remove Preview
                          </button>
                        )}
                      </div>
                    </div>
                  </div>

                  {cameraOpen && (
                    <div className="student-camera-panel">
                      <video ref={videoRef} autoPlay playsInline muted />
                      <div className="student-photo-buttons">
                        <button type="button" className="add-student-btn" onClick={captureStudentPhoto}>
                          <Camera size={16} /> Capture Photo
                        </button>
                        <button type="button" className="cancel-btn" onClick={stopStudentCamera}>
                          Cancel Camera
                        </button>
                      </div>
                    </div>
                  )}

                  <div className="student-form-actions">
                    <button type="button" className="cancel-btn" onClick={() => setShowStudentForm(false)}>
                      Cancel
                    </button>
                    <button type="submit" className="add-student-btn">
                      <CheckCircle2 size={17} />
                      {editingId ? "Update Student" : "Register Student"}
                    </button>
                  </div>
                </form>
              </div>
            )}

            <div className="student-table-panel">
              <div className="student-table-heading">
                <div>
                  <h2>All Students</h2>
                  <p>Student records retrieved from the database.</p>
                </div>

                <div className="student-search">
                  <Search size={17} />
                  <input
                    placeholder="Search students..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                  />
                </div>
              </div>

              {studentsLoading ? (
                <div className="table-empty">
                  <LoaderCircle className="spin" size={30} />
                  <p>Loading student records...</p>
                </div>
              ) : studentError && students.length === 0 ? (
                <div className="table-empty">
                  <AlertCircle size={30} />
                  <p>Unable to load student records.</p>
                </div>
              ) : filteredStudents.length === 0 ? (
                <div className="table-empty">
                  <Users size={34} />
                  <h3>No students found</h3>
                  <p>
                    {searchTerm
                      ? "Try another search term."
                      : "Register your first student to see records here."}
                  </p>
                </div>
              ) : (
                <div className="table-scroll">
                  <table className="students-table">
                    <thead>
                      <tr>
                        <th>Student ID</th>
                        <th>Name</th>
                        <th>Email</th>
                        <th>Department</th>
                        <th>Semester</th>
                        {auth?.role === "admin" && <th>Actions</th>}
                      </tr>
                    </thead>
                    <tbody>
                      {filteredStudents.map((student) => (
                        <tr key={student.id}>
                          <td><strong>{student.student_id}</strong></td>
                          <td>
                            <div className="student-name-cell">
                              {student.photo_url ? (
                                <img src={student.photo_url} alt={`${student.name} profile`} />
                              ) : (
                                <span className="student-avatar-fallback">
                                  {(student.name || "?").trim().split(/\\s+/).slice(0, 2).map((part) => part[0]).join("").toUpperCase()}
                                </span>
                              )}
                              <strong>{student.name}</strong>
                            </div>
                          </td>
                          <td>{student.email}</td>
                          <td>{student.department}</td>
                          <td>
                            <span className="semester-badge">
                              Semester {student.semester}
                            </span>
                          </td>
                          {auth?.role === "admin" && (
                            <td>
                              <div className="student-actions">
                                <button
                                  className="edit-student-btn"
                                  title="Edit student"
                                  onClick={() => openEditForm(student)}
                                >
                                  <Pencil size={16} />
                                </button>
                                <button
                                  className="delete-student-btn"
                                  title="Delete student"
                                  onClick={() => deleteStudent(student.id, student.name)}
                                >
                                  <Trash2 size={16} />
                                </button>
                              </div>
                            </td>
                          )}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}

              <div className="table-footer">
                Showing {filteredStudents.length} of {totalStudents} students
              </div>
            </div>
          </section>
        )}

        {/* ACADEMIC PERFORMANCE PAGE */}
        {activePage === "Academic Performance" && (
          <section className="students-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">ACADEMIC MONITORING</p>
                <h1>Academic Performance</h1>
                <p className="subheading">
                  Add and monitor semester-wise student performance.
                </p>
              </div>
            </div>

            <div className="student-form-panel">
              <div className="student-form-heading">
                <div>
                  <h2>Select Student</h2>
                  <p>Choose a registered student to view their academic history.</p>
                </div>
              </div>

              <label>
                Student
                <select
                  value={selectedStudentId}
                  onChange={(e) => {
                    setSelectedStudentId(e.target.value);
                    setAcademicMessage("");
                    setAcademicError("");
                  }}
                  required
                >
                  <option value="">Select a student</option>
                  {students.map((student) => (
                    <option key={student.id} value={student.id}>
                      {student.name} ({student.student_id})
                    </option>
                  ))}
                </select>
              </label>

              {students.length === 0 && (
                <p className="result-muted">
                  No registered students found. Register a student first.
                </p>
              )}
            </div>

            {selectedStudentId && (
              <>
                <div className="student-form-panel">
                  <div className="student-form-heading">
                    <div>
                      <h2>Add Academic Record</h2>
                      <p>Enter this student's performance for a semester.</p>
                    </div>
                  </div>

                  <form onSubmit={addAcademicRecord}>
                    <div className="form-grid">
                      <label>Semester
                        <select
                          value={academicForm.semester}
                          onChange={(e) => setAcademicForm({
                            ...academicForm,
                            semester: e.target.value
                          })}
                        >
                          {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map((sem) => (
                            <option key={sem} value={sem}>Semester {sem}</option>
                          ))}
                        </select>
                      </label>

                      <label>Attendance Percentage
                        <input
                          type="number"
                          min="0"
                          max="100"
                          step="0.01"
                          value={academicForm.attendance_percentage}
                          onChange={(e) => setAcademicForm({
                            ...academicForm,
                            attendance_percentage: e.target.value
                          })}
                          required
                        />
                      </label>

                      <label>Internal Marks
                        <input
                          type="number"
                          min="0"
                          max="100"
                          step="0.01"
                          value={academicForm.internal_marks}
                          onChange={(e) => setAcademicForm({
                            ...academicForm,
                            internal_marks: e.target.value
                          })}
                          required
                        />
                      </label>

                      <label>Number of Backlogs
                        <input
                          type="number"
                          min="0"
                          step="1"
                          value={academicForm.backlogs}
                          onChange={(e) => setAcademicForm({
                            ...academicForm,
                            backlogs: e.target.value
                          })}
                          required
                        />
                      </label>
                    </div>

                    <div className="student-form-actions">
                      <button type="submit" className="add-student-btn">
                        <CheckCircle2 size={17} /> Save Academic Record
                      </button>
                    </div>
                  </form>
                </div>

                {academicMessage && (
                  <div className="success-banner student-notice">
                    <CheckCircle2 size={18} /> {academicMessage}
                  </div>
                )}

                {academicError && (
                  <div className="error-message student-notice">
                    <AlertCircle size={18} /> {academicError}
                  </div>
                )}

                <div className="student-table-panel">
                  <div className="student-table-heading">
                    <div>
                      <h2>Academic History</h2>
                      <p>Saved semester-wise performance records.</p>
                    </div>

                    <button
                      className="refresh-btn"
                      onClick={() => fetchAcademicRecords(selectedStudentId)}
                      disabled={academicLoading}
                    >
                      <RefreshCw size={17} className={academicLoading ? "spin" : ""} />
                      Refresh
                    </button>
                  </div>

                  {academicLoading ? (
                    <div className="table-empty">
                      <LoaderCircle className="spin" size={30} />
                      <p>Loading academic records...</p>
                    </div>
                  ) : academicRecords.length === 0 ? (
                    <div className="table-empty">
                      <BookOpen size={34} />
                      <h3>No academic records found</h3>
                      <p>Add the student's first semester record above.</p>
                    </div>
                  ) : (
                    <div className="table-scroll">
                      <table className="students-table">
                        <thead>
                          <tr>
                            <th>Semester</th>
                            <th>Attendance</th>
                            <th>Internal Marks</th>
                            <th>Backlogs</th>
                            <th>Record ID</th>
                          </tr>
                        </thead>
                        <tbody>
                          {academicRecords.map((record) => (
                            <tr key={record.id}>
                              <td>
                                <span className="semester-badge">
                                  Semester {record.semester}
                                </span>
                              </td>
                              <td>{record.attendance_percentage}%</td>
                              <td>{record.internal_marks}/100</td>
                              <td>{record.backlogs}</td>
                              <td>#{record.id}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}

                  <div className="table-footer">
                    Total academic records: {academicRecords.length}
                  </div>
                </div>
              </>
            )}
          </section>
        )}

        {/* AI RISK ANALYSIS PAGE */}
        {activePage === "AI Risk Analysis" && (
          <section className="students-page risk-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">MACHINE LEARNING Â· EXPLAINABLE AI</p>
                <h1>AI Risk Analysis</h1>
                <p className="subheading">
                  Review a model-generated academic outcome estimate and the features influencing it.
                </p>
              </div>
            </div>

            <div className="student-form-panel risk-selector-panel">
              <div className="student-form-heading">
                <div>
                  <h2>Select Student</h2>
                  <p>Choose a student with a saved ML profile.</p>
                </div>
              </div>
              <div className="risk-controls">
                <label>
                  Student
                  <select
                    value={riskStudentId}
                    onChange={(e) => {
                      setRiskStudentId(e.target.value);
                      setRiskPrediction(null);
                      setRiskError("");
                    }}
                  >
                    <option value="">Select a student</option>
                    {students.map((student) => (
                      <option key={student.id} value={student.id}>
                        {student.name} ({student.student_id})
                      </option>
                    ))}
                  </select>
                </label>
                <button
                  className="add-student-btn risk-run-button"
                  type="button"
                  onClick={runRiskPrediction}
                  disabled={!riskStudentId || riskLoading}
                >
                  {riskLoading
                    ? <><LoaderCircle className="spin" size={18} /> Predicting...</>
                    : <><BrainCircuit size={18} /> Run ML Prediction</>}
                </button>
              </div>
              {students.length === 0 && (
                <p className="result-muted">Register a student before running a prediction.</p>
              )}
              {riskError && (
                <div className="error-message student-notice">
                  <AlertCircle size={18} /> {riskError}
                </div>
              )}
            </div>

            {riskLoading && (
              <div className="student-table-panel risk-empty-state">
                <LoaderCircle className="spin" size={32} />
                <h3>Analyzing student profile</h3>
                <p>The Random Forest model is generating an estimate and SHAP explanation.</p>
              </div>
            )}

            {!riskPrediction && !riskLoading && !riskError && (
              <div className="student-table-panel risk-empty-state">
                <div className="risk-empty-icon"><BrainCircuit size={34} /></div>
                <h3>Ready to assess the selected profile</h3>
                <p>Select a student and run the prediction to view the model output.</p>
              </div>
            )}

            {riskPrediction && (
              <>
                <div className="risk-result-heading">
                  <div>
                    <p className="eyebrow">MODEL RESULT</p>
                    <h2>{riskPrediction.student_name}</h2>
                    <p className="result-muted">Student database ID: {riskPrediction.student_id}</p>
                  </div>
                  <span className="risk-outcome-badge">
                    Predicted: {riskPrediction.predicted_outcome}
                  </span>
                </div>

                <div className="risk-probability-grid">
                  {[
                    { label: "Dropout estimate", key: "Dropout", tone: "dropout" },
                    { label: "Enrolled estimate", key: "Enrolled", tone: "enrolled" },
                    { label: "Graduate estimate", key: "Graduate", tone: "graduate" },
                  ].map((item) => {
                    const value = Number(riskPrediction.probabilities?.[item.key] ?? 0);
                    return (
                      <div className={`risk-probability-card ${item.tone}`} key={item.key}>
                        <p>{item.label}</p>
                        <h2>{value.toFixed(2)}%</h2>
                        <div className="risk-progress-track">
                          <div className="risk-progress-fill" style={{ width: `${Math.max(0, Math.min(100, value))}%` }} />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div className="student-table-panel shap-panel">
                  <div className="student-table-heading">
                    <div>
                      <h2><Activity size={19} /> Explainable AI â€“ SHAP</h2>
                      <p>Features with the largest absolute contribution to the Dropout-class model output.</p>
                    </div>
                  </div>
                  {Array.isArray(riskPrediction.important_features) && riskPrediction.important_features.length > 0 ? (
                    <div className="shap-feature-list">
                      {riskPrediction.important_features.map((item, index) => {
                        const contribution = Number(item.contribution || 0);
                        const width = Math.min(100, Math.max(4, Math.abs(contribution) * 100));
                        return (
                          <div className="shap-feature-row" key={`${item.feature}-${index}`}>
                            <div className="shap-feature-topline">
                              <strong>{item.feature}</strong>
                              <span>{contribution > 0 ? "+" : ""}{contribution.toFixed(4)}</span>
                            </div>
                            <div className="shap-track">
                              <div
                                className={`shap-fill ${contribution >= 0 ? "positive" : "negative"}`}
                                style={{ width: `${width}%` }}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="risk-explanation-unavailable">
                      <AlertCircle size={18} />
                      <p>SHAP explanation is not available in this API response. The prediction itself was returned successfully.</p>
                    </div>
                  )}
                  <p className="disclaimer">
                    SHAP values explain model behaviour; they do not establish real-world causes or prove why a student may experience difficulty.
                  </p>
                </div>

                <div className="risk-notice">
                  <AlertCircle size={19} />
                  <div>
                    <strong>Research prototype â€“ use with care</strong>
                    <p>{riskPrediction.notice || "This estimate is based on a historical Portuguese higher-education dataset and has not been validated for Indian students. It must not be used for high-stakes decisions."}</p>
                    <p>A faculty mentor should review the context and discuss appropriate support with the student. This prediction is not a final judgement.</p>
                  </div>
                </div>
              </>
            )}
          </section>
        )}

        {/* FACULTY DASHBOARD PAGE */}
        {activePage === "Faculty Dashboard" && (
          <section className="students-page faculty-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">FACULTY Â· STUDENT SUPPORT</p>
                <h1>Faculty Dashboard</h1>
                <p className="subheading">Review academic context and record supportive mentor follow-ups.</p>
              </div>
              <button className="refresh-btn" onClick={fetchFacultyStudents} disabled={facultyLoading}>
                <RefreshCw size={17} className={facultyLoading ? "spin" : ""} /> Refresh
              </button>
            </div>

            <div className="faculty-summary-grid">
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><Users size={23} /></div>
                <div><p>Registered students</p><h2>{facultyStudents.length}</h2><small>Records available for review</small></div>
              </div>
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><ClipboardList size={23} /></div>
                <div><p>Open mentor follow-ups</p><h2>{facultyStudents.reduce((sum, item) => sum + (item.open_mentor_notes || 0), 0)}</h2><small>Pending or in progress</small></div>
              </div>
              <div className="student-summary faculty-summary-card">
                <div className="student-summary-icon"><BrainCircuit size={23} /></div>
                <div><p>Saved ML profiles</p><h2>{facultyStudents.filter((item) => item.ml_profile_available).length}</h2><small>Profiles available for model review</small></div>
              </div>
            </div>

            {facultyMessage && <div className="success-banner student-notice"><CheckCircle2 size={18} /> {facultyMessage}</div>}
            {facultyError && <div className="error-message student-notice"><AlertCircle size={18} /> {facultyError}</div>}

            <div className="student-table-panel">
              <div className="student-table-heading">
                <div><h2>Student Overview</h2><p>Academic indicators and profile availability. These are review cues, not automatic risk decisions.</p></div>
              </div>
              {facultyLoading ? (
                <div className="table-empty"><LoaderCircle className="spin" size={28} /><p>Loading faculty records...</p></div>
              ) : facultyStudents.length === 0 ? (
                <div className="table-empty"><Users size={30} /><p>No student records available.</p></div>
              ) : (
                <div className="table-scroll">
                  <table className="students-table">
                    <thead><tr><th>Student</th><th>Department</th><th>Semester</th><th>Attendance</th><th>Marks</th><th>Backlogs</th><th>ML Profile</th><th>Batch estimate</th><th>Open Notes</th><th>Review</th></tr></thead>
                    <tbody>
                      {facultyStudents.map((student) => {
                        const batchPrediction = (bulkDemoPredictions?.students || []).find((item) => item.student_id === student.student_id);
                        return (
                        <tr key={student.id}>
                          <td><strong>{student.name}</strong><br /><small>{student.student_id}</small></td>
                          <td>{student.department}</td>
                          <td>{student.semester}</td>
                          <td>{student.attendance == null ? "â€”" : `${student.attendance}%`}</td>
                          <td>{student.internal_marks == null ? "â€”" : student.internal_marks}</td>
                          <td>{student.backlogs == null ? "â€”" : student.backlogs}</td>
                          <td><span className={`faculty-status ${student.ml_profile_available ? "available" : "missing"}`}>{student.ml_profile_available ? "Available" : "Not saved"}</span></td>
                          <td>{batchPrediction ? <span className={`faculty-status ${batchPrediction.predicted_outcome === "Dropout" ? "pending" : "available"}`}>{batchPrediction.predicted_outcome}</span> : "â€”"}</td>
                          <td>{student.open_mentor_notes}</td>
                          <td><button className="edit-student-btn" onClick={() => setFacultySelectedId(String(student.id))}>View</button></td>
                        </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              )}
              {bulkDemoError && <p className="result-muted faculty-empty-copy">{bulkDemoError}</p>}
              {bulkDemoPredictions && <p className="result-muted faculty-empty-copy">Batch estimate is shown only for DEMO26 synthetic profiles. It is a research prototype output, not a confirmed outcome or a basis for decisions.</p>}
            </div>

            <div className="student-form-panel faculty-select-panel">
              <div className="student-form-heading"><div><h2>Review Student & Mentor Notes</h2><p>Select a student to inspect academic history and follow-up notes.</p></div></div>
              <label>Student
                <select value={facultySelectedId} onChange={(e) => { setFacultySelectedId(e.target.value); setFacultyMessage(""); setFacultyError(""); }}>
                  <option value="">Select a student</option>
                  {facultyStudents.map((student) => <option key={student.id} value={student.id}>{student.name} ({student.student_id})</option>)}
                </select>
              </label>
            </div>

            {facultyOverview && (
              <>
                <div className="student-table-panel">
                  <div className="student-table-heading"><div><h2>{facultyOverview.student.name}</h2><p>{facultyOverview.student.student_id} Â· {facultyOverview.student.department} Â· Semester {facultyOverview.student.semester}</p></div><button className="edit-student-btn" onClick={downloadStudentReport} disabled={reportLoading}><FileDown size={15} /> {reportLoading ? "Generating..." : "Download PDF Report"}</button></div>
                  <div className="table-scroll">
                    <table className="students-table">
                      <thead><tr><th>Semester</th><th>Attendance</th><th>Internal Marks</th><th>Backlogs</th></tr></thead>
                      <tbody>
                        {(facultyOverview.academic_records || []).map((record, index) => (
                          <tr key={`${record.semester}-${index}`}><td>Semester {record.semester}</td><td>{record.attendance}%</td><td>{record.internal_marks}/100</td><td>{record.backlogs}</td></tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  {(facultyOverview.academic_records || []).length === 0 && <p className="result-muted faculty-empty-copy">No academic records have been added for this student.</p>}
                  <p className="result-muted faculty-empty-copy">ML profile: {facultyOverview.ml_profile_available ? "Available for separate model review" : "Not created"}. Model estimates are not shown as confirmed student outcomes.</p>
                </div>

                <div className="student-form-panel">
                  <div className="student-form-heading"><div><h2>Create Mentor Follow-up</h2><p>Record a supportive discussion or agreed next step.</p></div></div>
                  <form onSubmit={createMentorNote}>
                    <div className="form-grid">
                      <label>Faculty / Mentor Name
                        <input value={facultyForm.faculty_name} onChange={(e) => setFacultyForm({ ...facultyForm, faculty_name: e.target.value })} required maxLength="100" />
                      </label>
                      <label>Follow-up Date
                        <input type="date" value={facultyForm.follow_up_date} onChange={(e) => setFacultyForm({ ...facultyForm, follow_up_date: e.target.value })} />
                      </label>
                      <label className="full-field">Discussion Notes
                        <textarea value={facultyForm.note} onChange={(e) => setFacultyForm({ ...facultyForm, note: e.target.value })} rows="4" maxLength="2000" placeholder="Summarize the discussion, support offered, and agreed next steps..." required />
                      </label>
                    </div>
                    <button className="analyze-button" type="submit" disabled={facultyNoteLoading || !facultyForm.note.trim()}><Send size={17} /> Save Mentor Note</button>
                  </form>
                </div>

                <div className="student-table-panel">
                  <div className="student-table-heading"><div><h2>Mentor Follow-up History</h2><p>Track the status of recorded support actions.</p></div></div>
                  {facultyNoteLoading ? <div className="table-empty"><LoaderCircle className="spin" size={26} /><p>Loading notes...</p></div> : facultyNotes.length === 0 ? <div className="table-empty"><ClipboardList size={28} /><p>No mentor notes recorded yet.</p></div> : (
                    <div className="faculty-note-list">
                      {facultyNotes.map((note) => (
                        <div className="faculty-note-card" key={note.id}>
                          <div className="faculty-note-heading"><div><strong>{note.faculty_name}</strong><small>Created: {note.created_at ? new Date(note.created_at).toLocaleString() : "â€”"}</small></div><span className={`faculty-status ${note.status === "Completed" ? "available" : "pending"}`}>{note.status}</span></div>
                          <p>{note.note}</p>
                          <div className="faculty-note-footer"><small><CalendarDays size={14} /> Follow-up: {note.follow_up_date || "Not scheduled"}</small>
                            <label>Update status
                              <select value={note.status} onChange={(e) => updateMentorNoteStatus(note.id, e.target.value)}>
                                <option>Pending</option><option>In Progress</option><option>Completed</option>
                              </select>
                            </label>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </>
            )}
                        {/* FACULTY APPLICATION REVIEW */}
            <div className="student-table-panel">
              <div className="student-table-heading">
                <div>
                  <h2>Student Application Review</h2>
                  <p>Review internship and scholarship applications submitted by students.</p>
                </div>
                <button
                  className="edit-student-btn"
                  onClick={fetchFacultyApplications}
                  disabled={applicationReviewLoading}
                >
                  <RefreshCw size={15} />
                  {applicationReviewLoading ? "Refreshing..." : "Refresh"}
                </button>
              </div>

              {applicationReviewError && (
                <p className="error-message">{applicationReviewError}</p>
              )}

              {applicationReviewMessage && (
                <p className="success-message">{applicationReviewMessage}</p>
              )}

              {applicationReviewLoading ? (
                <div className="table-empty">
                  <LoaderCircle className="spin" size={26} />
                  <p>Loading student applications...</p>
                </div>
              ) : facultyApplications.length === 0 ? (
                <div className="table-empty">
                  <ClipboardList size={28} />
                  <p>No student applications submitted yet.</p>
                </div>
              ) : (
                <div className="faculty-note-list">
                  {facultyApplications.map((item) => {
                    const student = facultyStudents.find(
                      (s) => Number(s.id) === Number(item.student_id)
                    );

                    return (
                      <div className="faculty-note-card" key={item.id}>
                        <div className="faculty-note-heading">
                          <div>
                            <strong>{item.opportunity_title}</strong>
                            <small>
                              {student
                                ? `${student.name} (${student.student_id})`
                                : `Student ID: ${item.student_id}`}
                            </small>
                          </div>
                          <span className="faculty-status pending">
                            {item.opportunity_type}
                          </span>
                        </div>

                        <p>
                          Organization: {item.organization || "Not specified"}
                        </p>

                        {item.source_url && (
                          <p>
                            <a
                              href={item.source_url}
                              target="_blank"
                              rel="noreferrer"
                            >
                              View Official Opportunity
                            </a>
                          </p>
                        )}

                        <p>
                          Submitted:{" "}
                          {item.created_at
                            ? new Date(item.created_at).toLocaleString()
                            : "Not available"}
                        </p>

                        <label>
                          Application Status
                          <select
                            value={item.status}
                            onChange={(e) =>
                              updateFacultyApplication(item, e.target.value)
                            }
                            disabled={applicationReviewSaving === item.id}
                          >
                            <option value="Interested">Interested</option>
                            <option value="Applied">Applied</option>
                            <option value="Under Review">Under Review</option>
                            <option value="Shortlisted">Shortlisted</option>
                            <option value="Selected">Selected</option>
                            <option value="Rejected">Rejected</option>
                            <option value="Withdrawn">Withdrawn</option>
                          </select>
                        </label>

                        <label>
                          Faculty Review Notes
                          <textarea
                            rows="3"
                            value={applicationReviewNotes[item.id] ?? ""}
                            onChange={(e) =>
                              setApplicationReviewNotes((previous) => ({
                                ...previous,
                                [item.id]: e.target.value,
                              }))
                            }
                            placeholder="Add feedback or review comments..."
                          />
                        </label>

                        <button
                          className="analyze-button"
                          onClick={() => updateFacultyApplication(item)}
                          disabled={applicationReviewSaving === item.id}
                        >
                          {applicationReviewSaving === item.id
                            ? "Saving..."
                            : "Save Review"}
                        </button>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </section>
        )}

        {/* INTERNSHIP MATCHING PAGE */}
      {activePage === "Internships" && (
        <section className="page-section opportunity-dashboard internship-dashboard">
          <div className="opportunity-hero">
            <div>
              <span className="opportunity-eyebrow">CAREER OPPORTUNITIES</span>
              <h1>Internship Explorer</h1>
              <p>Discover internship opportunities from official government and institutional sources.</p>
            </div>
            <button className="opportunity-refresh" onClick={fetchOfficialInternships} disabled={internshipCatalogueLoading}>
              <RefreshCw size={16} className={internshipCatalogueLoading ? "spin" : ""} />
              {internshipCatalogueLoading ? "Refreshing..." : "Refresh listings"}
            </button>
          </div>

          <div className="opportunity-stats">
            <div className="opportunity-stat">
              <span>Available listings</span>
              <strong>{officialInternships.length}</strong>
              <small>Loaded from catalogue</small>
            </div>
            <div className="opportunity-stat">
              <span>With stipend details</span>
              <strong>{officialInternships.filter(x => x.stipend).length}</strong>
              <small>Stipend mentioned in source</small>
            </div>
            <div className="opportunity-stat">
              <span>Official links</span>
              <strong>{officialInternships.filter(x => x.apply_url || x.source_url).length}</strong>
              <small>Application or source portal</small>
            </div>
          </div>

          <div className="opportunity-search-panel">
            <div>
              <span className="opportunity-eyebrow">FIND YOUR NEXT OPPORTUNITY</span>
              <h2>Search internships</h2>
              <p>Search by role, organization, location, eligibility or discipline.</p>
            </div>
            <input
              type="text"
              value={internshipSearch}
              onChange={(e) => setInternshipSearch(e.target.value)}
              placeholder="e.g. Software Development, Python, Remote..."
              aria-label="Search internships"
            />
          </div>

          {internshipCatalogueError && <div className="error-message">{internshipCatalogueError}</div>}
          {internshipCatalogueLoading && <div className="opportunity-empty">Loading official internship opportunities...</div>}

          {!internshipCatalogueLoading && !internshipCatalogueError && (
            <>
              <div className="opportunity-results-heading">
                <div>
                  <h2>Explore opportunities</h2>
                  <p>{officialInternships.filter(item => [
                    item.title, item.organization, item.location, item.eligibility,
                    ...(Array.isArray(item.disciplines) ? item.disciplines : [])
                  ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase())).length} matching listings</p>
                </div>
              </div>

              <div className="opportunity-grid redesigned-opportunity-grid">
                {officialInternships
                  .filter(item => [
                    item.title, item.organization, item.location, item.eligibility,
                    ...(Array.isArray(item.disciplines) ? item.disciplines : [])
                  ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase()))
                  .map(item => (
                    <article className="career-opportunity-card redesigned-opportunity-card" key={item.id || item.opportunity_id || item.title}>
                      <div className="opportunity-card-topline">
                        <span className="opportunity-type-label">INTERNSHIP</span>
                        <span className="status-badge">{item.current_status || item.status || "Check official portal"}</span>
                      </div>

                      <h3>{item.title || "Internship opportunity"}</h3>
                      <p className="opportunity-organization">{item.organization || "Organization not specified"}</p>

                      <div className="opportunity-detail-grid">
                        <div><span>Location</span><strong>{item.location || "See official notice"}</strong></div>
                        <div><span>Stipend</span><strong>{item.stipend || "Not specified"}</strong></div>
                        <div><span>Start date</span><strong>{item.start_date || "Not specified"}</strong></div>
                        <div><span>Deadline</span><strong>{item.deadline || "Check official portal"}</strong></div>
                      </div>

                      <div className="opportunity-description">
                        <strong>Eligibility</strong>
                        <p>{item.eligibility || "Refer to the official notification for eligibility criteria."}</p>
                      </div>

                      {Array.isArray(item.disciplines) && item.disciplines.length > 0 && (
                        <div className="opportunity-tags">
                          {item.disciplines.map((discipline, i) => <span key={`${discipline}-${i}`}>{discipline}</span>)}
                        </div>
                      )}

                      <div className="opportunity-source">
                        <span>Source: {item.source_name || "Official source"}</span>
                        {item.source_checked_on && <span>Checked: {item.source_checked_on}</span>}
                      </div>

                      <div className="opportunity-card-actions">
                        {(item.apply_url || item.source_url) && (
                          <a href={item.apply_url || item.source_url} target="_blank" rel="noreferrer">Official portal ↗</a>
                        )}
                        {item.source_document && (
                          <a href={item.source_document} target="_blank" rel="noreferrer">View notice ↗</a>
                        )}
                        {auth?.role === "student" && (
                          <button type="button" onClick={() => applyToOfficialOpportunity(item, "Internship")}>
                            <Send size={15} /> Apply / Track
                          </button>
                        )}
                      </div>
                    </article>
                  ))}
              </div>

              {/* OFFICIAL INTERNSHIP DISCOVERY PORTALS */}
              {officialInternshipDirectories.filter(item => [
                item.name, item.description, item.source_name, item.status
              ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase())).length > 0 && (
                <div className="official-directory-section">
                  <div className="opportunity-results-heading">
                    <div>
                      <h2>Official internship portals</h2>
                      <p>Explore government and national internship discovery platforms.</p>
                    </div>
                  </div>

                  <div className="opportunity-grid redesigned-opportunity-grid">
                    {officialInternshipDirectories
                      .filter(item => [
                        item.name, item.description, item.source_name, item.status
                      ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase()))
                      .map(item => (
                        <article
                          className="career-opportunity-card redesigned-opportunity-card official-directory-card"
                          key={item.id || item.name}
                        >
                          <div className="opportunity-card-topline">
                            <span className="opportunity-type-label">OFFICIAL DIRECTORY</span>
                            <span className="status-badge">{item.status || "Visit official portal"}</span>
                          </div>

                          <h3>{item.name}</h3>
                          <p className="opportunity-organization">{item.source_name || "Government portal"}</p>
                          <div className="opportunity-description">
                            <p>{item.description || "Explore current opportunities on the official portal."}</p>
                          </div>
                          <div className="opportunity-source">
                            <span>Source: {item.source_name || "Official source"}</span>
                            {item.source_checked_on && <span>Checked: {item.source_checked_on}</span>}
                          </div>
                          <div className="opportunity-card-actions">
                            {item.url && (
                              <a href={item.url} target="_blank" rel="noreferrer">
                                Explore official portal ?
                              </a>
                            )}
                          </div>
                        </article>
                      ))}
                  </div>
                </div>
              )}

              {officialInternships.filter(item => [
                item.title, item.organization, item.location, item.eligibility,
                ...(Array.isArray(item.disciplines) ? item.disciplines : [])
              ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase())).length === 0 &&
              officialInternshipDirectories.filter(item => [
                item.name, item.description, item.source_name, item.status
              ].filter(Boolean).join(" ").toLowerCase().includes(internshipSearch.toLowerCase())).length === 0 && (
                <div className="opportunity-empty">
                  <h3>No matching internships found</h3>
                  <p>Try another keyword or clear your search.</p>
                </div>
              )}
            </>
          )}
        </section>
      )}
        {/* CAREER GUIDANCE PAGE */}
        {activePage === "Career Guidance" && (
          <section className="students-page career-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">AI CAREER AGENT Â· SKILL GAP ANALYSIS</p>
                <h1>Career Guidance</h1>
                <p className="subheading">Explore skill gaps and practical next steps for a selected career direction.</p>
              </div>
            </div>
            <div className="student-form-panel">
              <div className="student-form-heading"><div><h2>Career Profile</h2><p>Update the target role and skills, then generate your guidance report.</p></div></div>
              <form onSubmit={runCareerAnalysis}>
                <div className="form-grid">
                  <label className="full-field">Current Skills (comma separated)
                    <input value={careerForm.skills} onChange={(e) => setCareerForm({ ...careerForm, skills: e.target.value })} placeholder="Python, SQL, Git" required />
                  </label>
                  <label>Target Career
                    <select value={careerForm.career_interest} onChange={(e) => setCareerForm({ ...careerForm, career_interest: e.target.value })}>
                      <option>Python Developer</option><option>Web Developer</option><option>Data Analyst</option><option>Machine Learning Engineer</option>
                    </select>
                  </label>
                  <label>Previous Percentage
                    <input type="number" min="0" max="100" value={careerForm.percentage} onChange={(e) => setCareerForm({ ...careerForm, percentage: e.target.value })} required />
                  </label>
                </div>
                <button className="analyze-button career-submit" type="submit" disabled={careerLoading}>
                  {careerLoading ? <><LoaderCircle className="spin" size={18} /> Analyzing skills...</> : <><TrendingUp size={18} /> Generate Career Roadmap</>}
                </button>
              </form>
              {careerError && <div className="error-message student-notice"><AlertCircle size={18} /> {careerError}</div>}
            </div>
            {careerLoading && <div className="student-table-panel risk-empty-state"><LoaderCircle className="spin" size={30} /><h3>Preparing career guidance</h3><p>The career agent is reviewing your selected role and current skills.</p></div>}
            {careerResult && !careerLoading && (
              <div className="student-table-panel">
                <div className="student-table-heading"><div><h2>Career Skill Gap Report</h2><p>Target role: {careerAnalysis.career_interest || careerForm.career_interest}</p></div></div>
                <div className="career-guidance-grid">
                  <div className="career-guidance-card"><div className="career-guidance-icon"><CheckCircle2 size={20} /></div><h3>Skills you have</h3><p>{careerForm.skills.split(",").map((x) => x.trim()).filter(Boolean).join(", ") || "No skills entered"}</p></div>
                  <div className="career-guidance-card"><div className="career-guidance-icon"><BookOpen size={20} /></div><h3>Skills to develop</h3><div className="career-chip-list">{(careerAnalysis.skill_gaps || []).length ? careerAnalysis.skill_gaps.map((skill, i) => <span className="skill-chip" key={`${skill}-${i}`}>{skill}</span>) : <p>No skill gaps identified by the demo agent.</p>}</div></div>
                </div>
                <div className="career-recommendations"><h3>Recommended next steps</h3>
                  {(careerAnalysis.recommendations || []).length ? <ol>{careerAnalysis.recommendations.map((item, i) => <li key={i}>{item}</li>)}</ol> : <p>No recommendations were returned by the career agent.</p>}
                </div>
                <p className="disclaimer">Career guidance is generated by a rule-based prototype agent. Treat it as a starting point and compare it with current job descriptions and learning resources.</p>
              </div>
            )}
          </section>
        )}

        {/* SCHOLARSHIP ELIGIBILITY PAGE */}

      {activePage === "Scholarships" && (
        <section className="page-section opportunity-dashboard scholarship-dashboard">
          <div className="opportunity-hero scholarship-hero">
            <div>
              <span className="opportunity-eyebrow">FINANCIAL SUPPORT & EDUCATION</span>
              <h1>Scholarship Finder</h1>
              <p>Explore scholarship schemes and review their official eligibility requirements.</p>
            </div>
            <button className="opportunity-refresh" onClick={fetchOfficialScholarships} disabled={scholarshipCatalogueLoading}>
              <RefreshCw size={16} className={scholarshipCatalogueLoading ? "spin" : ""} />
              {scholarshipCatalogueLoading ? "Refreshing..." : "Refresh schemes"}
            </button>
          </div>

          <div className="opportunity-stats">
            <div className="opportunity-stat">
              <span>Listed schemes</span>
              <strong>{officialScholarships.length}</strong>
              <small>Loaded from catalogue</small>
            </div>
            <div className="opportunity-stat">
              <span>Categories</span>
              <strong>{new Set(officialScholarships.map(x => x.category).filter(Boolean)).size}</strong>
              <small>Categories in current listings</small>
            </div>
            <div className="opportunity-stat">
              <span>Official portals</span>
              <strong>{officialScholarships.filter(x => x.application_url || x.apply_url || x.source_url).length}</strong>
              <small>Application or source links</small>
            </div>
          </div>

          <div className="opportunity-search-panel">
            <div>
              <span className="opportunity-eyebrow">FIND FINANCIAL SUPPORT</span>
              <h2>Search scholarship schemes</h2>
              <p>Search by scheme name, provider, category, region or eligibility.</p>
            </div>
            <input
              type="text"
              value={scholarshipSearch}
              onChange={(e) => setScholarshipSearch(e.target.value)}
              placeholder="e.g. Post Matric, Merit, OBC, Madhya Pradesh..."
              aria-label="Search scholarships"
            />
          </div>

          {scholarshipCatalogueError && <div className="error-message">{scholarshipCatalogueError}</div>}
          {scholarshipCatalogueLoading && <div className="opportunity-empty">Loading scholarship schemes...</div>}

          {!scholarshipCatalogueLoading && !scholarshipCatalogueError && (
            <>
              <div className="opportunity-results-heading">
                <div>
                  <h2>Available scholarship schemes</h2>
                  <p>{officialScholarships.filter(item => [
                    item.title, item.name, item.provider, item.organization, item.category,
                    item.region, item.eligibility, item.benefits, item.notes
                  ].filter(value => typeof value === "string").join(" ").toLowerCase().includes(scholarshipSearch.toLowerCase())).length} matching schemes</p>
                </div>
              </div>

              <div className="opportunity-grid redesigned-opportunity-grid">
                {officialScholarships
                  .filter(item => [
                    item.title, item.name, item.provider, item.organization, item.category,
                    item.region, item.eligibility, item.benefits, item.notes
                  ].filter(value => typeof value === "string").join(" ").toLowerCase().includes(scholarshipSearch.toLowerCase()))
                  .map(item => {
                    const title = item.title || item.name || item.scholarship_name || "Scholarship scheme";
                    const officialUrl = item.application_url || item.apply_url || item.source_url;

                    return (
                      <article className="career-opportunity-card redesigned-opportunity-card scholarship-opportunity-card" key={item.id || item.scholarship_id || title}>
                        <div className="opportunity-card-topline">
                          <span className="opportunity-type-label scholarship-type-label">SCHOLARSHIP</span>
                          <span className="status-badge">{item.current_status || item.status || "Check official portal"}</span>
                        </div>

                        <h3>{title}</h3>
                        <p className="opportunity-organization">{item.provider || item.organization || "Government scheme"}</p>

                        <div className="opportunity-detail-grid">
                          <div><span>Category</span><strong>{item.category || "See scheme guidelines"}</strong></div>
                          <div><span>Region</span><strong>{item.region || "Not specified"}</strong></div>
                          <div><span>Application deadline</span><strong>{item.deadline || "Check official portal"}</strong></div>
                          <div><span>Provider</span><strong>{item.provider || item.organization || "Not specified"}</strong></div>
                        </div>

                        <div className="opportunity-description">
                          <strong>Eligibility criteria</strong>
                          <p>{item.eligibility || "Refer to the official scheme guidelines for eligibility details."}</p>
                        </div>

                        {item.benefits && typeof item.benefits === "string" && (
                          <div className="opportunity-highlight">
                            <strong>Scholarship benefits</strong>
                            <p>{item.benefits}</p>
                          </div>
                        )}

                        {item.notes && (
                          <div className="opportunity-description">
                            <strong>Important information</strong>
                            <p>{item.notes}</p>
                          </div>
                        )}

                        <div className="opportunity-source">
                          <span>Source: {item.source_name || "Official source"}</span>
                          {item.source_checked_on && <span>Checked: {item.source_checked_on}</span>}
                        </div>

                        <div className="opportunity-card-actions">
                          {officialUrl && <a href={officialUrl} target="_blank" rel="noreferrer">Official application portal ↗</a>}
                          {item.source_document && <a href={item.source_document} target="_blank" rel="noreferrer">Scheme guidelines ↗</a>}
                          {auth?.role === "student" && (
                            <button type="button" onClick={() => applyToOfficialOpportunity(item, "Scholarship")}>
                              <Send size={15} /> Apply / Track
                            </button>
                          )}
                        </div>
                      </article>
                    );
                  })}
              </div>

              {officialScholarships.filter(item => [
                item.title, item.name, item.provider, item.organization, item.category,
                item.region, item.eligibility, item.benefits, item.notes
              ].filter(value => typeof value === "string").join(" ").toLowerCase().includes(scholarshipSearch.toLowerCase())).length === 0 && (
                <div className="opportunity-empty">
                  <h3>No matching scholarships found</h3>
                  <p>Try another keyword or clear your search.</p>
                </div>
              )}
            </>
          )}
        </section>
      )}
        {/* EDUGUARD AI COPILOT */}
        {activePage === "AI Copilot" && (
          <section className="students-page copilot-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">CONVERSATIONAL STUDENT SUPPORT</p>
                <h1>EduGuard AI Copilot</h1>
                <p className="subheading">
                  Ask questions about academic progress, career preparation and student support.
                </p>
              </div>
              <div className="date-chip"><MessageCircle size={16} /> SUPPORT ASSISTANT</div>
            </div>

            <div className="copilot-layout">
              <div className="copilot-chat-card">
                <div className="copilot-chat-header">
                  <div className="copilot-avatar"><Sparkles size={22} /></div>
                  <div className="copilot-heading-copy">
                    <h2>EduGuard Assistant</h2>
                    <p>Academic and career guidance</p>
                  </div>
                  <button className="copilot-reset-button" type="button" onClick={resetCopilotChat}>
                    <RefreshCw size={14} /> New chat
                  </button>
                </div>

                {auth?.role !== "student" && (
                  <div className="copilot-student-select">
                    <label htmlFor="copilot-student">Student profile</label>
                    <select
                      id="copilot-student"
                      value={copilotStudentId}
                      onChange={(e) => setCopilotStudentId(e.target.value)}
                    >
                      <option value="">Select a student</option>
                      {students.map((student) => (
                        <option key={student.id} value={student.id}>
                          {student.name} ({student.student_id})
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                <div className="copilot-messages" aria-live="polite">
                  {copilotMessages.map((message, index) => (
                    <div className={`copilot-message ${message.role}`} key={`${index}-${message.role}`}>
                      {message.role === "assistant" && (
                        <div className="copilot-small-avatar"><Sparkles size={14} /></div>
                      )}
                      <div className="copilot-message-bubble">{message.text}</div>
                    </div>
                  ))}
                  {copilotLoading && (
                    <div className="copilot-typing">
                      <LoaderCircle size={15} className="spin" />
                      Preparing guidance...
                    </div>
                  )}
                </div>

                {copilotError && (
                  <div className="error-message copilot-error">
                    <AlertCircle size={16} /> {copilotError}
                  </div>
                )}

                <form
                  className="copilot-input-area"
                  onSubmit={(e) => {
                    e.preventDefault();
                    sendCopilotMessage();
                  }}
                >
                  <input
                    type="text"
                    value={copilotInput}
                    onChange={(e) => setCopilotInput(e.target.value)}
                    placeholder="Ask about attendance, backlogs, career..."
                    disabled={copilotLoading}
                    maxLength={1000}
                    aria-label="Your question"
                  />
                  <button type="submit" disabled={
                      copilotLoading ||
                      !copilotInput.trim() ||
                      (auth?.role !== "student" && !copilotStudentId)
                    }>
                    {copilotLoading ? <LoaderCircle size={17} className="spin" /> : <Send size={17} />}
                    Send
                  </button>
                </form>
              </div>

              <aside className="copilot-suggestions">
                <div className="action-insight-icon"><MessageCircle size={21} /></div>
                <p className="eyebrow">QUICK PROMPTS</p>
                <h2>What can I help with?</h2>
                <p>Choose a question to send it to the assistant.</p>
                {[
                  "How can I improve my attendance?",
                  "How should I clear my backlogs?",
                  "How can I improve my internal marks?",
                  "How can I become a Python Developer?",
                  "Tell me about scholarships."
                ].map((question) => (
                  <button
                    type="button"
                    key={question}
                    onClick={() => sendCopilotMessage(question)}
                    disabled={copilotLoading || (auth?.role !== "student" && !copilotStudentId)}
                  >
                    <MessageCircle size={14} />
                    <span>{question}</span>
                  </button>
                ))}
                <div className="copilot-disclaimer">
                  <AlertCircle size={16} />
                  <span>Responses are rule-based guidance using available academic records, not a substitute for faculty advice.</span>
                </div>
              </aside>
            </div>
          </section>
        )}

        {activePage === "Student Success Plan" && (
          <section className="students-page action-plan-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">PERSONALIZED STUDENT SUPPORT Â· ACTION TRACKER</p>
                <h1>Student Success Plan</h1>
                <p className="subheading">Turn academic signals into practical next steps and track progress with faculty support.</p>
              </div>
              <div className="date-chip"><Target size={16} /> ACTION CENTER</div>
            </div>

            <div className="action-hero">
              <div className="action-hero-copy">
                <span className="action-kicker"><Sparkles size={15} /> EDUGUARD SUPPORT ENGINE</span>
                <h2>Small steps. Measurable progress.</h2>
                <p>Generate a practical plan from the student's latest recorded academic performance. Review recommendations with a faculty mentor.</p>
                <div className="action-hero-controls">
                  <select value={actionStudentId} onChange={(e) => setActionStudentId(e.target.value)} aria-label="Select student">
                    <option value="">Select a student</option>
                    {students.map((student) => (
                      <option key={student.id} value={student.id}>{student.name} Â· {student.student_id}</option>
                    ))}
                  </select>
                  <button className="primary-button" onClick={generateStudentActionPlan} disabled={!actionStudentId || actionGenerating}>
                    {actionGenerating ? <><LoaderCircle className="spin" size={17} /> Generating...</> : <><Sparkles size={17} /> Generate Success Plan</>}
                  </button>
                </div>
              </div>
              <div className="action-hero-art">
                <div className="action-orbit orbit-one"></div>
                <div className="action-orbit orbit-two"></div>
                <div className="action-hero-icon"><Target size={48} /></div>
                <span className="orbit-tag tag-top">FOCUS</span>
                <span className="orbit-tag tag-bottom">GROWTH</span>
              </div>
            </div>

            {actionError && <div className="error-message student-notice"><AlertCircle size={18} /> {actionError}</div>}
            {actionMessage && <div className="success-message student-notice"><CheckCircle2 size={18} /> {actionMessage}</div>}

            {selectedActionStudent && (
              <div className="action-student-strip">
                <div className="action-student-avatar">{selectedActionStudent.name?.split(" ").map((part) => part[0]).slice(0, 2).join("").toUpperCase()}</div>
                <div><strong>{selectedActionStudent.name}</strong><span>{selectedActionStudent.student_id} Â· {selectedActionStudent.department} Â· Semester {selectedActionStudent.semester}</span></div>
                <span className="action-live-pill"><span></span> Student profile selected</span>
              </div>
            )}

            {actionLoading ? (
              <div className="student-table-panel risk-empty-state"><LoaderCircle className="spin" size={30} /><h3>Loading success plan</h3><p>Retrieving saved tasks from MySQL.</p></div>
            ) : currentActionPlan ? (
              <>
                <div className="action-metrics-grid">
                  <article className="action-metric-card"><span className="action-metric-icon violet"><ClipboardList size={19} /></span><small>Total action items</small><strong>{actionTasks.length}</strong><span>In this plan</span></article>
                  <article className="action-metric-card"><span className="action-metric-icon green"><CheckCircle2 size={19} /></span><small>Completed</small><strong>{completedActionTasks}</strong><span>Tasks finished</span></article>
                  <article className="action-metric-card"><span className="action-metric-icon amber"><Activity size={19} /></span><small>Remaining</small><strong>{actionTasks.length - completedActionTasks}</strong><span>Pending or in progress</span></article>
                  <article className="action-metric-card progress-metric"><span className="action-metric-icon blue"><TrendingUp size={19} /></span><small>Plan progress</small><strong>{actionProgress}%</strong><div className="action-progress-track"><div style={{ width: `${actionProgress}%` }} /></div></article>
                </div>

                <div className="action-plan-layout">
                  <div className="student-table-panel action-task-panel">
                    <div className="student-table-heading">
                      <div><h2><ClipboardCheck size={19} /> Your action roadmap</h2><p>{currentActionPlan.title} Â· Plan #{currentActionPlan.plan_id}</p></div>
                      <span className="action-count-pill">{completedActionTasks}/{actionTasks.length} done</span>
                    </div>
                    <div className="action-large-progress"><div><span>Overall completion</span><strong>{actionProgress}%</strong></div><div className="action-progress-track"><div style={{ width: `${actionProgress}%` }} /></div></div>
                    <div className="action-task-list">
                      {actionTasks.map((task, index) => (
                        <article className={`action-task-card ${task.status === "Completed" ? "task-complete" : ""}`} key={task.id}>
                          <div className="action-task-index">{task.status === "Completed" ? <CheckCircle2 size={19} /> : String(index + 1).padStart(2, "0")}</div>
                          <div className="action-task-main">
                            <div className="action-task-title-row"><h3>{task.title}</h3><span className={`action-priority ${String(task.priority).toLowerCase()}`}>{task.priority} priority</span></div>
                            <p>{task.description}</p>
                            <div className="action-task-meta"><span>{task.category}</span><span className={`action-status ${String(task.status).toLowerCase().replaceAll(" ", "-")}`}>{task.status}</span></div>
                          </div>
                          <div className="action-task-actions">
                            {task.status !== "Completed" ? (
                              <button disabled={updatingTaskId === task.id} onClick={() => updateActionTask(task.id, task.status === "Pending" ? "In Progress" : "Completed")}>
                                {updatingTaskId === task.id ? <LoaderCircle className="spin" size={15} /> : task.status === "Pending" ? "Start task" : "Complete"}
                              </button>
                            ) : <span className="task-done-label"><CheckCircle2 size={15} /> Done</span>}
                          </div>
                        </article>
                      ))}
                    </div>
                  </div>

                  <aside className="student-table-panel action-insight-panel">
                    <div className="action-insight-icon"><BrainCircuit size={23} /></div>
                    <p className="eyebrow">SUPPORT INSIGHT</p>
                    <h2>Progress is a process, not a prediction.</h2>
                    <p className="action-insight-copy">{currentActionPlan.summary}</p>
                    <div className="action-insight-divider"></div>
                    <h3>How to use this plan</h3>
                    <ul>
                      <li>Start with high-priority academic tasks.</li>
                      <li>Update each task as progress is made.</li>
                      <li>Discuss difficult tasks with a faculty mentor.</li>
                    </ul>
                    <button className="action-refresh-button" onClick={() => fetchActionPlans(actionStudentId)}><RefreshCw size={15} /> Refresh saved plan</button>
                  </aside>
                </div>
              </>
            ) : (
              <div className="student-table-panel action-empty-state">
                <div className="action-empty-icon"><Target size={30} /></div>
                <h2>No success plan generated yet</h2>
                <p>Select a student and generate a personalized action roadmap. Your tasks will be saved and can be updated over time.</p>
                <button className="primary-button" onClick={generateStudentActionPlan} disabled={!actionStudentId || actionGenerating}>
                  {actionGenerating ? "Generating..." : "Create first success plan"}
                </button>
              </div>
            )}
            <div className="admin-prototype-notice"><AlertCircle size={18} /><p>Recommendations are generated from recorded attendance, internal marks and backlog information. They are supportive suggestions, not automated academic decisions. Review them with the student and faculty mentor.</p></div>
          </section>
        )}

        {/* ACADEMIC ALERTS */}
        {activePage === "Academic Alerts" && (
          <section className="students-page alerts-page">
            <div className="page-heading">
              <div>
                <p className="eyebrow">STUDENT SUPPORT Â· EARLY FOLLOW-UP</p>
                <h1>Academic Alerts</h1>
                <p className="subheading">Review students who may benefit from timely academic support.</p>
              </div>
              <button className="refresh-btn" onClick={fetchFacultyStudents} disabled={facultyLoading}>
                <RefreshCw size={16} className={facultyLoading ? "spin" : ""} /> Refresh alerts
              </button>
            </div>

            <div className="alerts-summary-grid">
              <article className="alerts-summary-card">
                <span className="alerts-summary-icon"><Bell size={20} /></span>
                <small>Total support alerts</small>
                <strong>{academicAlerts.length}</strong>
              </article>
              <article className="alerts-summary-card">
                <span className="alerts-summary-icon"><Users size={20} /></span>
                <small>Students needing follow-up</small>
                <strong>{new Set(academicAlerts.map((alert) => alert.student.id)).size}</strong>
              </article>
              <article className="alerts-summary-card">
                <span className="alerts-summary-icon"><GraduationCap size={20} /></span>
                <small>Students reviewed</small>
                <strong>{facultyStudents.length}</strong>
              </article>
            </div>

            {facultyError && <div className="error-message student-notice"><AlertCircle size={18} /> {facultyError}</div>}

            {facultyLoading ? (
              <div className="student-table-panel alerts-empty">
                <LoaderCircle className="spin" size={30} />
                <h3>Checking academic records</h3>
                <p>Loading the latest student information from the database.</p>
              </div>
            ) : academicAlerts.length === 0 ? (
              <div className="student-table-panel alerts-empty">
                <CheckCircle2 size={32} />
                <h3>No academic alerts found</h3>
                <p>There are no recorded attendance, marks or backlog alerts in the currently loaded student records.</p>
              </div>
            ) : (
              <div className="alerts-list">
                {academicAlerts.map((alert) => (
                  <article className="alerts-card" key={alert.id}>
                    <div className="alerts-card-icon"><AlertCircle size={20} /></div>
                    <div className="alerts-card-content">
                      <div className="alerts-card-top">
                        <div>
                          <span className="alerts-type">{alert.type}</span>
                          <h3>{alert.student.name}</h3>
                          <p className="alerts-student-meta">{alert.student.student_id} Â· {alert.student.department} Â· Semester {alert.student.semester}</p>
                        </div>
                        <span className="alerts-status">{alert.level}</span>
                      </div>
                      <p className="alerts-message">{alert.message}</p>
                      <div className="alerts-suggestion"><strong>Suggested follow-up:</strong> {alert.suggestion}</div>
                      <button className="alerts-action-button" onClick={() => {
                        setFacultySelectedId(String(alert.student.id));
                        setActivePage("Faculty Dashboard");
                      }}>
                        Open faculty record <ArrowUpRight size={15} />
                      </button>
                    </div>
                  </article>
                ))}
              </div>
            )}

            <div className="admin-prototype-notice">
              <AlertCircle size={18} />
              <p>These alerts are generated from recorded academic values using simple reference thresholds (attendance below 75%, internal marks below 40/100, or one or more backlogs). They are prompts for supportive review, not proof of dropout risk or automated decisions. Thresholds may need adjustment to match your institution's rules.</p>
            </div>
          </section>
        )}

        {/* Other modules are coming next */}
        {activePage === "Student Portal" && <StudentPortal />}
        {activePage === "Confidential Inbox" && <ConfidentialSupportDesk role={auth?.role} />}
        {activePage === "Forwarded Support" && <ConfidentialSupportDesk role={auth?.role} />}
        {activePage !== "Dashboard" &&
         activePage !== "Admin Dashboard" &&
         activePage !== "Students" &&
         activePage !== "Academic Performance" &&
         activePage !== "AI Risk Analysis" &&
         activePage !== "Faculty Dashboard" &&
         activePage !== "Internships" &&
         activePage !== "Career Guidance" &&
         activePage !== "Scholarships" &&
         activePage !== "Student Success Plan" &&
         activePage !== "AI Copilot" &&
         activePage !== "Academic Alerts" &&
         activePage !== "Student Portal" &&
         activePage !== "Confidential Inbox" &&
         activePage !== "Forwarded Support" && (
          <section className="page-heading">
            <div>
              <p className="eyebrow">EDUGUARD AI MODULE</p>
              <h1>{activePage}</h1>
              <p className="subheading">
                This module will be connected in the next development milestone.
              </p>
            </div>
          </section>
        )}

        <footer>Â© 2026 EduGuard AI Â· Student Success & Career Guidance Platform</footer>
      </main>
    </div>
  );
}

export default App;



