import { useEffect, useMemo, useState } from "react";
import axios from "axios";
import { motion, AnimatePresence } from "framer-motion";
import {
  Activity,
  Plus,
  Trash2,
  Moon,
  Sun,
  Download,
  AlertTriangle,
  ArrowRight,
  CheckCircle2,
  User,
  RefreshCw,
  FileText,
  Clock,
  Check,
  Stethoscope,
  ShieldAlert,
  HelpCircle,
  FileCheck,
  Sparkles
} from "lucide-react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const emptyPatient = {
  patient_name: "",
  patient_age: "",
  patient_context: "",
};

function App() {
  const [screen, setScreen] = useState("home"); // home, questions, thinking, review, report
  const [darkMode, setDarkMode] = useState(() => {
    return localStorage.getItem("theme") === "dark" || 
      (!("theme" in localStorage) && window.matchMedia("(prefers-color-scheme: dark)").matches);
  });
  
  const [patient, setPatient] = useState(emptyPatient);
  const [consultation, setConsultation] = useState(null);
  const [answers, setAnswers] = useState(["", "", "", "", ""]);
  const [review, setReview] = useState({
    physician_name: "",
    physician_treatment: "",
    physician_notes: "",
  });
  
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [notification, setNotification] = useState(null);
  
  // Custom states for thinking logs
  const [thinkingLogs, setThinkingLogs] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  
  // Suggestions IA status
  const [generatingSuggestions, setGeneratingSuggestions] = useState(false);

  const questions = useMemo(() => consultation?.questions || [
    "Quel est votre age ?",
    "Quel symptome principal vous amene a consulter aujourd'hui ?",
    "Depuis combien de temps ce symptome est-il present ?",
    "Avez-vous de la fievre, une douleur intense, un essoufflement ou un malaise important ?",
    "Avez-vous des antecedents medicaux, traitements en cours, allergies ou grossesse a signaler ?"
  ], [consultation]);

  // Apply dark mode class
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add("dark");
      localStorage.setItem("theme", "dark");
    } else {
      document.documentElement.classList.remove("dark");
      localStorage.setItem("theme", "dark-light");
    }
  }, [darkMode]);

  useEffect(() => {
    loadHistory();
  }, []);

  // Display notification helper
  function triggerNotification(message, type = "success") {
    setNotification({ message, type });
    setTimeout(() => {
      setNotification(null);
    }, 4000);
  }

  async function loadHistory() {
    try {
      const response = await axios.get(`${API_URL}/consultations`);
      setHistory(response.data.items || []);
    } catch (err) {
      setHistory([]);
    }
  }

  async function startConsultation(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/consultation/start`, patient);
      setConsultation(response.data);
      setAnswers(["", "", "", "", ""]);
      setCurrentQuestionIndex(0);
      setScreen("questions");
      triggerNotification("Dossier d'admission patient initialisé.");
      await loadHistory();
    } catch (err) {
      setError(readError(err, "Impossible de démarrer la consultation."));
    } finally {
      setLoading(false);
    }
  }

  // Simulate agent workflow thinking logs for professional academic visual feedback
  function runThinkingLogs(onComplete) {
    const logs = [
      "Initialisation du superviseur LangGraph...",
      "Analyse syntaxique des réponses du patient...",
      "Appel de l'outil MCP [evaluate_urgency_level]...",
      "Calcul de la sévérité clinique préliminaire...",
      "Consultation de l'outil MCP [get_symptom_guidance_advice]...",
      "Récupération des conseils généraux d'éducation pour la santé...",
      "Appel de l'outil MCP [get_interim_care_advice]...",
      "Génération des consignes de sécurité d'attente...",
      "DiagnosticAgent : Analyse par LLM en cours...",
      "Formatage de la synthèse clinique...",
      "Mise en pause du graphe. Attente de la validation du médecin traitant."
    ];

    setThinkingLogs([]);
    let index = 0;
    const interval = setInterval(() => {
      if (index < logs.length) {
        setThinkingLogs(prev => [...prev, `[${new Date().toLocaleTimeString()}] ${logs[index]}`]);
        index++;
      } else {
        clearInterval(interval);
        setTimeout(onComplete, 500);
      }
    }, 280);
  }

  async function submitAnswers(event) {
    if (event) event.preventDefault();
    setError("");
    setScreen("thinking");
    
    runThinkingLogs(async () => {
      setLoading(true);
      try {
        const response = await axios.post(
          `${API_URL}/consultation/${consultation.consultation_id}/answers`,
          { answers },
        );
        const data = response.data;
        setConsultation(data);

        const defaultTreatment = data.physician_treatment || (
          data.suggested_treatment ? 
          `[Prescription symptomatique] :\n${data.suggested_treatment}\n\n[Actions et orientation] :\n${data.recommended_action}\n\n[Critères de surveillance] :\n${data.follow_up}` : 
          ""
        );
        const defaultNotes = data.physician_notes || data.clinical_notes || "";

        setReview({
          physician_name: data.physician_name || "",
          physician_treatment: defaultTreatment,
          physician_notes: defaultNotes,
        });

        setScreen("review");
        triggerNotification("Analyse IA terminée. Suggestions cliniques prêtes.");
        await loadHistory();
      } catch (err) {
        setScreen("questions");
        setError(readError(err, "Impossible de soumettre les réponses patient."));
      } finally {
        setLoading(false);
      }
    });
  }

  async function submitReview(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const response = await axios.post(
        `${API_URL}/consultation/${consultation.consultation_id}/review`,
        review,
      );
      setConsultation(response.data);
      setScreen("report");
      triggerNotification("Rapport final généré et signé.");
      await loadHistory();
    } catch (err) {
      setError(readError(err, "Impossible de valider la revue médecin."));
    } finally {
      setLoading(false);
    }
  }

  async function deleteHistoryItem(id, event) {
    event.stopPropagation();
    if (!confirm("Voulez-vous supprimer cette consultation de l'historique ?")) return;
    try {
      await axios.delete(`${API_URL}/consultation/${id}`);
      triggerNotification("Consultation supprimée.");
      if (consultation?.consultation_id === id) {
        resetFlow();
      }
      await loadHistory();
    } catch (err) {
      setError("Impossible de supprimer la consultation.");
    }
  }

  function updateAnswer(index, value) {
    const next = [...answers];
    next[index] = value;
    setAnswers(next);
  }

  function resetFlow() {
    setPatient(emptyPatient);
    setConsultation(null);
    setAnswers(["", "", "", "", ""]);
    setReview({ physician_name: "", physician_treatment: "", physician_notes: "" });
    setCurrentQuestionIndex(0);
    setScreen("home");
    setError("");
  }

  function exportPdf() {
    if (!consultation?.consultation_id) return;
    window.open(`${API_URL}/consultation/${consultation.consultation_id}/report.pdf`, "_blank");
  }

  async function openHistoryItem(id) {
    setError("");
    setLoading(true);
    try {
      const response = await axios.get(`${API_URL}/consultation/${id}`);
      const data = response.data;
      setConsultation(data);
      setPatient({
        patient_name: data.patient_name || "",
        patient_age: data.patient_age || "",
        patient_context: data.patient_context || "",
      });
      setAnswers(data.patient_answers || ["", "", "", "", ""]);
      
      const defaultTreatment = data.physician_treatment || (
        data.suggested_treatment ? 
        `[Prescription symptomatique] :\n${data.suggested_treatment}\n\n[Actions et orientation] :\n${data.recommended_action}\n\n[Critères de surveillance] :\n${data.follow_up}` : 
        ""
      );
      const defaultNotes = data.physician_notes || data.clinical_notes || "";

      setReview({
        physician_name: data.physician_name || "",
        physician_treatment: defaultTreatment,
        physician_notes: defaultNotes,
      });

      if (data.final_report) {
        setScreen("report");
      } else if (data.diagnostic_summary) {
        setScreen("review");
      } else {
        setScreen("questions");
        setCurrentQuestionIndex(0);
      }
    } catch (err) {
      setError(readError(err, "Impossible de charger cette consultation."));
    } finally {
      setLoading(false);
    }
  }

  async function generateAISuggestions() {
    if (!consultation?.consultation_id) return;
    setGeneratingSuggestions(true);
    setError("");
    try {
      const response = await axios.post(`${API_URL}/consultation/${consultation.consultation_id}/suggest-review`);
      const { suggested_treatment, recommended_action, clinical_notes, follow_up } = response.data;
      
      const treatmentText = `[Prescription symptomatique] :\n${suggested_treatment}\n\n[Actions et orientation] :\n${recommended_action}\n\n[Critères de surveillance] :\n${follow_up}`;
      
      setReview(prev => ({
        ...prev,
        physician_treatment: treatmentText,
        physician_notes: clinical_notes || ""
      }));
      
      setConsultation(prev => ({
        ...prev,
        suggested_treatment,
        recommended_action,
        clinical_notes,
        follow_up
      }));
      
      triggerNotification("Suggestions cliniques IA générées.");
    } catch (err) {
      setError(readError(err, "Échec de la génération des suggestions IA."));
    } finally {
      setGeneratingSuggestions(false);
    }
  }

  // Formatting helpers for final report markdown in frontend
  const renderedMarkdown = useMemo(() => {
    if (!consultation?.final_report) return "";
    let html = consultation.final_report;
    // Basic Markdown parser for preview
    html = html
      .replace(/# (.*)/g, "<h1>$1</h1>")
      .replace(/## (.*)/g, "<h2>$1</h2>")
      .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/> \[\!CAUTION\]\s*(.*)/g, "<blockquote>⚠️ <strong>Avertissement:</strong> $1</blockquote>")
      .replace(/> (.*)/g, "<blockquote>$1</blockquote>")
      .replace(/- (.*)/g, "<li>$1</li>");
    return html;
  }, [consultation]);

  return (
    <main className="app-shell">
      {/* Topbar Header */}
      <header className="topbar">
        <div className="topbar-branding">
          <div className="medical-logo">
            <Activity size={22} className="animate-pulse" />
          </div>
          <div>
            <p className="eyebrow">Clinique Universitaire LangGraph</p>
            <h1>Diagnostic Médical Multi-Agents</h1>
          </div>
        </div>
        
        <div className="topbar-actions">
          <button className="theme-toggle" onClick={() => setDarkMode(!darkMode)}>
            {darkMode ? <Sun size={18} /> : <Moon size={18} />}
          </button>
          
          <button className="btn btn-secondary" onClick={resetFlow} style={{ fontSize: '13px', padding: '8px 16px' }}>
            <Plus size={16} /> Nouvelle consultation
          </button>
        </div>
      </header>

      {/* Main layout */}
      <div className="layout">
        {/* Sidebar Nav */}
        <aside className="sidebar">
          {/* Navigation Steps */}
          <div className="steps-timeline">
            <div className={`step ${screen === "home" ? "active" : ""} ${consultation ? "done" : ""}`}>
              <div className="step-indicator">
                {consultation ? <Check size={12} /> : 1}
              </div>
              Admission Patient
            </div>
            
            <div className={`step ${screen === "questions" || screen === "thinking" ? "active" : ""} ${consultation?.diagnostic_summary ? "done" : ""}`}>
              <div className="step-indicator">
                {consultation?.diagnostic_summary ? <Check size={12} /> : 2}
              </div>
              Interrogatoire (5 Questions)
            </div>
            
            <div className={`step ${screen === "review" ? "active" : ""} ${consultation?.review_status === "approved" ? "done" : ""}`}>
              <div className="step-indicator">
                {consultation?.review_status === "approved" ? <Check size={12} /> : 3}
              </div>
              Revue Clinique Humaine
            </div>
            
            <div className={`step ${screen === "report" ? "active" : ""} ${consultation?.final_report ? "done" : ""}`}>
              <div className="step-indicator">
                {consultation?.final_report ? <Check size={12} /> : 4}
              </div>
              Rapport Médical Signé
            </div>
          </div>

          {/* Persistent SQLite History */}
          <div className="history">
            <h2>Historique Consultations</h2>
            <div className="history-container">
              {history.length === 0 ? (
                <div style={{ textAlign: "center", color: "var(--text-muted)", fontSize: "13px", padding: "16px 0" }}>
                  Aucun dossier enregistré.
                </div>
              ) : (
                <ul className="history-list">
                  {history.map((item) => (
                    <li key={item.consultation_id}>
                      <button
                        type="button"
                        className={`history-card ${consultation?.consultation_id === item.consultation_id ? "active-item" : ""}`}
                        onClick={() => openHistoryItem(item.consultation_id)}
                      >
                        <div className="history-info">
                          <span className="history-patient">{item.patient_name}</span>
                          <div className="history-meta">
                            <span className="history-date">
                              {new Date(item.created_at).toLocaleDateString()}
                            </span>
                            <span className={`status-badge ${item.status}`}>
                              {item.status === "awaiting_physician_review" ? "A valider" : 
                               item.status === "completed" ? "Rapport" : "Nouveau"}
                            </span>
                          </div>
                        </div>
                        <div className="history-actions">
                          <button
                            type="button"
                            className="btn-danger-light"
                            onClick={(e) => deleteHistoryItem(item.consultation_id, e)}
                          >
                            <Trash2 size={12} />
                          </button>
                        </div>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </div>
        </aside>

        {/* Workspace workspace */}
        <section className="workspace">
          <div style={{ width: "100%", display: "flex", flexDirection: "column", alignItems: "center" }}>
            {error && (
              <div className="notification-banner error" style={{ position: "static", marginBottom: "20px", width: "100%", maxWidth: "900px" }}>
                <AlertTriangle size={20} className="text-red-500" />
                <div>
                  <h4 style={{ fontWeight: 700, fontSize: "14px", margin: 0 }}>Une erreur est survenue</h4>
                  <p style={{ fontSize: "13px", color: "var(--text-secondary)", margin: 0 }}>{error}</p>
                </div>
              </div>
            )}

            <AnimatePresence mode="wait">
              {/* Screen 1: Home admission */}
              {screen === "home" && (
                <motion.div
                  key="home"
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -15 }}
                  className="glass-panel panel"
                >
                  <div className="panel-head">
                    <span className="eyebrow">Étape 1 — Admission</span>
                    <h2 className="panel-title">Dossier Clinique Patient</h2>
                    <p className="panel-subtitle">Veuillez renseigner les informations démographiques du patient pour initier le diagnostic multi-agents.</p>
                  </div>
                  
                  <form onSubmit={startConsultation}>
                    <div className="form-group">
                      <label><User size={16} /> Nom Complet du Patient</label>
                      <input
                        required
                        className="form-input"
                        value={patient.patient_name}
                        onChange={(e) => setPatient({ ...patient, patient_name: e.target.value })}
                        placeholder="Ex. Sara Patient"
                      />
                    </div>

                    <div className="form-group">
                      <label><Clock size={16} /> Âge (en années)</label>
                      <input
                        required
                        type="number"
                        min="1"
                        max="120"
                        className="form-input"
                        value={patient.patient_age}
                        onChange={(e) => setPatient({ ...patient, patient_age: e.target.value })}
                        placeholder="Ex. 25"
                      />
                    </div>

                    <div className="form-group">
                      <label><FileText size={16} /> Contexte Clinique Initial (Facultatif)</label>
                      <textarea
                        className="form-textarea"
                        value={patient.patient_context}
                        onChange={(e) => setPatient({ ...patient, patient_context: e.target.value })}
                        placeholder="Renseignez tout antécédent notable, allergies connues ou motif secondaire..."
                      />
                    </div>

                    <div style={{ marginTop: "24px", padding: "16px", backgroundColor: "var(--bg-tertiary)", borderRadius: "10px", fontSize: "12.5px", color: "var(--text-secondary)", display: "flex", gap: "10px" }}>
                      <AlertTriangle size={18} className="text-yellow-500" style={{ flexShrink: 0 }} />
                      <div>
                        <strong>Avertissement Académique :</strong> Ce système est une simulation de diagnostic clinique assistée par agents IA. Il n'a aucunement pour but d'établir des diagnostics médicaux définitifs ou de prescrire des traitements en l'absence de validation par un clinicien humain qualifié.
                      </div>
                    </div>

                    <div style={{ display: "flex", justifyContent: "flex-end", marginTop: "28px" }}>
                      <button className="btn btn-primary" type="submit" disabled={loading}>
                        {loading ? "Création du dossier..." : "Démarrer l'interrogatoire"} <ArrowRight size={16} />
                      </button>
                    </div>
                  </form>
                </motion.div>
              )}

              {/* Screen 2: Question Chat UI */}
              {screen === "questions" && (
                <motion.div
                  key="questions"
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -15 }}
                  className="glass-panel panel"
                >
                  <div className="panel-head" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <span className="eyebrow">Étape 2 — Interrogatoire</span>
                      <h2 className="panel-title">Symptomatologie Clinique</h2>
                      <p className="panel-subtitle">Patient : <strong>{patient.patient_name}</strong> ({patient.patient_age} ans)</p>
                    </div>
                    <div style={{ fontSize: "14px", fontWeight: 700, color: "var(--primary)" }}>
                      Question {currentQuestionIndex + 1} / 5
                    </div>
                  </div>

                  {/* Chat flow representation */}
                  <div className="chat-container">
                    {/* Previous answered questions */}
                    {answers.slice(0, currentQuestionIndex).map((ans, idx) => (
                      <div key={idx} style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                        <div className="chat-bubble agent">
                          <div className="chat-avatar agent">IA</div>
                          <div className="chat-content">{questions[idx]}</div>
                        </div>
                        <div className="chat-bubble patient">
                          <div className="chat-avatar patient">PA</div>
                          <div className="chat-content">{ans}</div>
                        </div>
                      </div>
                    ))}

                    {/* Active Question */}
                    <div className="chat-bubble agent">
                      <div className="chat-avatar agent">IA</div>
                      <div className="chat-content" style={{ fontWeight: 600, borderLeft: "3px solid var(--primary)" }}>
                        {questions[currentQuestionIndex]}
                      </div>
                    </div>
                  </div>

                  <form onSubmit={(e) => {
                    e.preventDefault();
                    if (currentQuestionIndex < 4) {
                      setCurrentQuestionIndex(prev => prev + 1);
                    } else {
                      submitAnswers();
                    }
                  }}>
                    <div className="form-group">
                      <textarea
                        required
                        autoFocus
                        className="form-textarea"
                        value={answers[currentQuestionIndex]}
                        onChange={(e) => updateAnswer(currentQuestionIndex, e.target.value)}
                        placeholder="Rédigez votre réponse ici de manière détaillée..."
                        onKeyDown={(e) => {
                          if (e.key === "Enter" && !e.shiftKey) {
                            e.preventDefault();
                            if (answers[currentQuestionIndex].trim()) {
                              if (currentQuestionIndex < 4) {
                                setCurrentQuestionIndex(prev => prev + 1);
                              } else {
                                submitAnswers();
                              }
                            }
                          }
                        }}
                      />
                    </div>

                    <div style={{ display: "flex", justifyContent: "space-between", marginTop: "24px" }}>
                      <button
                        type="button"
                        className="btn btn-secondary"
                        disabled={currentQuestionIndex === 0}
                        onClick={() => setCurrentQuestionIndex(prev => prev - 1)}
                      >
                        Précédent
                      </button>
                      <button className="btn btn-primary" type="submit" disabled={!answers[currentQuestionIndex].trim()}>
                        {currentQuestionIndex === 4 ? "Lancer l'analyse IA" : "Suivant"} <ArrowRight size={16} />
                      </button>
                    </div>
                  </form>
                </motion.div>
              )}

              {/* Screen 3: Thinking Agent deliberative logs */}
              {screen === "thinking" && (
                <motion.div
                  key="thinking"
                  initial={{ opacity: 0, scale: 0.98 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.98 }}
                  className="glass-panel panel"
                  style={{ minHeight: "450px", display: "flex", alignItems: "center", justifyContent: "center" }}
                >
                  <div className="thinking-container">
                    <div className="thinking-orb">
                      <Stethoscope size={36} className="text-sky-500 animate-pulse" />
                    </div>
                    <h3 style={{ fontSize: "20px", fontWeight: 700 }}>Analyse Clinique IA Multi-Agents</h3>
                    <p style={{ color: "var(--text-secondary)", fontSize: "14px", maxWidth: "450px" }}>
                      Les agents LangGraph interrogent le serveur MCP de diagnostic et modélisent l'état clinique...
                    </p>

                    {/* Console simulation lines */}
                    <div className="thinking-logs">
                      {thinkingLogs.map((log, index) => (
                        <div key={index} className="thinking-log-line">
                          {log}
                        </div>
                      ))}
                      <div className="animate-pulse" style={{ color: "var(--text-muted)", fontSize: "11px", marginTop: "4px" }}>
                        ▶ Exécution en cours...
                      </div>
                    </div>
                  </div>
                </motion.div>
              )}

              {/* Screen 4: Physician Review Panel */}
              {screen === "review" && (
                <motion.div
                  key="review"
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -15 }}
                  className="glass-panel panel"
                  style={{ maxWidth: "1000px" }}
                >
                  <div className="panel-head" style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: "16px" }}>
                    <div>
                      <span className="eyebrow">Étape 3 — Human-in-the-Loop</span>
                      <h2 className="panel-title">Validation et Supervision Clinique</h2>
                      <p className="panel-subtitle">
                        Dossier patient en attente de la signature du médecin. L'IA a généré une synthèse préliminaire.
                      </p>
                    </div>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      onClick={generateAISuggestions}
                      disabled={generatingSuggestions || loading}
                      style={{ flexShrink: 0, gap: "8px", border: "1px solid var(--primary)", background: "var(--primary-light)", color: "var(--primary)" }}
                    >
                      <Sparkles size={16} className={generatingSuggestions ? "animate-spin" : ""} />
                      {generatingSuggestions ? "Génération..." : "Générer recommandations IA"}
                    </button>
                  </div>

                  {/* Urgency Badge Alert */}
                  <div className={`urgency-banner ${consultation?.urgency_level || "routine"}`}>
                    <ShieldAlert size={20} />
                    <span>Niveau d'Urgence Estimé : {String(consultation?.urgency_level).toUpperCase()}</span>
                  </div>

                  <div className="split-panel">
                    {/* Left: AI suggestions */}
                    <div className="preview-section">
                      <div className="preview-block">
                        <h4>Synthèse Clinique Préliminaire (IA)</h4>
                        <p className="preview-text">{consultation?.diagnostic_summary}</p>
                      </div>
                      
                      <div className="preview-block">
                        <h4>Orientation d'Attente Recommandée (MCP)</h4>
                        <p className="preview-text">{consultation?.interim_care}</p>
                      </div>

                      <div className="preview-block">
                        <h4>Conseils d'Éducation Générale (MCP)</h4>
                        <p className="preview-text">{consultation?.general_advice}</p>
                      </div>
                    </div>

                    {/* Right: Doctor human actions */}
                    {generatingSuggestions ? (
                      <div style={{ display: "flex", flexDirection: "column", gap: "16px", padding: "20px", border: "1px dashed var(--primary)", borderRadius: "10px", background: "var(--primary-light)", justifyContent: "center", alignItems: "center", minHeight: "340px" }}>
                        <div style={{ display: "flex", alignItems: "center", justifyContent: "center", width: "64px", height: "64px", borderRadius: "50%", background: "radial-gradient(circle, var(--primary) 0%, rgba(14,165,233,0.1) 70%)", marginBottom: "8px" }}>
                          <Sparkles size={32} className="text-primary animate-pulse" />
                        </div>
                        <div style={{ textAlign: "center" }}>
                          <h4 style={{ margin: 0, fontWeight: 700, color: "var(--text-primary)" }}>AI generating recommendations...</h4>
                          <p style={{ margin: "6px 0 0 0", fontSize: "13px", color: "var(--text-secondary)" }}>
                            Analyse approfondie des réponses cliniques et modélisation de la conduite à tenir...
                          </p>
                        </div>
                        <div style={{ width: "80%", height: "6px", backgroundColor: "var(--border-color)", borderRadius: "3px", overflow: "hidden", marginTop: "10px" }}>
                          <motion.div 
                            initial={{ width: "0%" }}
                            animate={{ width: "100%" }}
                            transition={{ duration: 2, repeat: Infinity, ease: "easeInOut" }}
                            style={{ height: "100%", backgroundColor: "var(--primary)" }}
                          />
                        </div>
                      </div>
                    ) : (
                      <form onSubmit={submitReview} style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
                        <h3 style={{ fontSize: "16px", fontWeight: 700, margin: "0 0 8px 0" }}>
                          Avis du Clinicien Humain
                        </h3>

                        <div className="form-group">
                          <label><User size={15} /> Nom du Médecin Référent</label>
                          <input
                            required
                            className="form-input"
                            value={review.physician_name}
                            onChange={(e) => setReview({ ...review, physician_name: e.target.value })}
                            placeholder="Ex. Dr Sarah Durand"
                          />
                        </div>

                        <div className="form-group">
                          <label><Stethoscope size={15} /> Conduite à tenir / Prescription Proposée</label>
                          <textarea
                            required
                            className="form-textarea"
                            value={review.physician_treatment}
                            onChange={(e) => setReview({ ...review, physician_treatment: e.target.value })}
                            placeholder="Ex. Repos strict, hydratation par voie orale (2L d'eau par jour). Consultation physique chez le médecin traitant sous 48 heures si les symptômes persistent..."
                            style={{ minHeight: "140px" }}
                          />
                        </div>

                        <div className="form-group">
                          <label><FileText size={15} /> Notes cliniques & Observations (Optionnel)</label>
                          <textarea
                            className="form-textarea"
                            value={review.physician_notes}
                            onChange={(e) => setReview({ ...review, physician_notes: e.target.value })}
                            placeholder="Notes internes pour le suivi..."
                            style={{ minHeight: "80px" }}
                          />
                        </div>

                        <div style={{ padding: "12px", border: "1px dashed var(--border-color)", borderRadius: "8px", fontSize: "12px", color: "var(--text-muted)", display: "flex", gap: "8px", alignItems: "center" }}>
                          <input type="checkbox" required id="signCheck" style={{ cursor: "pointer", width: "16px", height: "16px" }} />
                          <label htmlFor="signCheck" style={{ cursor: "pointer", fontSize: "12px", color: "var(--text-secondary)", fontWeight: 400 }}>
                            Je certifie avoir analysé la synthèse de l'IA et validé la conduite à tenir.
                          </label>
                        </div>

                        <div style={{ display: "flex", justifyContent: "flex-end", marginTop: "12px" }}>
                          <button className="btn btn-primary" type="submit" disabled={loading}>
                            {loading ? "Génération du rapport..." : "Signer et Générer le Rapport Final"} <FileCheck size={16} />
                          </button>
                        </div>
                      </form>
                    )}
                  </div>
                </motion.div>
              )}

              {/* Screen 5: Final Medical Report */}
              {screen === "report" && (
                <motion.div
                  key="report"
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -15 }}
                  className="glass-panel panel"
                >
                  <div className="panel-head" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <div>
                      <span className="eyebrow">Étape 4 — Clôture du dossier</span>
                      <h2 className="panel-title">Rapport Clinique Structuré</h2>
                      <p className="panel-subtitle">Dossier médical finalisé et contresigné.</p>
                    </div>
                    <div style={{ display: "flex", gap: "12px" }}>
                      <button className="btn btn-secondary" onClick={exportPdf}>
                        <Download size={16} /> Exporter PDF
                      </button>
                      <button className="btn btn-primary" onClick={resetFlow}>
                        <RefreshCw size={16} /> Nouveau Patient
                      </button>
                    </div>
                  </div>

                  {/* Rendered markdown content */}
                  <div className="report-viewer" dangerouslySetInnerHTML={{ __html: renderedMarkdown }} />

                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", padding: "16px", backgroundColor: "var(--danger-light)", border: "1px solid rgba(239,68,68,0.2)", borderRadius: "10px", marginTop: "24px" }}>
                    <div style={{ display: "flex", gap: "10px", alignItems: "center" }}>
                      <ShieldAlert size={20} className="text-red-500" style={{ flexShrink: 0 }} />
                      <span style={{ fontSize: "13px", fontWeight: 700, color: "var(--danger)" }}>
                        Ce système ne remplace pas une consultation médicale.
                      </span>
                    </div>
                    <span style={{ fontSize: "11px", color: "var(--text-muted)" }}>
                      Réf : {consultation?.consultation_id}
                    </span>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </section>
      </div>

      {/* Floating Notification banners */}
      <AnimatePresence>
        {notification && (
          <motion.div
            initial={{ opacity: 0, y: 50, scale: 0.95 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 20, scale: 0.95 }}
            className={`notification-banner ${notification.type}`}
          >
            <CheckCircle2 size={18} className="text-emerald-500" />
            <div style={{ fontSize: "13.5px", fontWeight: 600 }}>{notification.message}</div>
          </motion.div>
        )}
      </AnimatePresence>
    </main>
  );
}

function readError(err, fallback) {
  return err?.response?.data?.detail || err?.message || fallback;
}

export default App;
