
import { useEffect, useState } from "react";
import {
  Sparkles,
  FileText,
  CheckCircle2,
  AlertCircle,
  CircleHelp,
  ClipboardCheck,
  Copy,
  MessageCircleQuestion,
  LoaderCircle,
  ArrowRight,
  ShieldCheck,
  RotateCcw,
} from "lucide-react";
import "./App.css";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const SAMPLE_REQUEST =
  "I need a modern website for my fitness business. It should have a homepage, membership plans and a contact page. Make it mobile friendly. I want it done ASAP.";

const SAMPLE_RESULT = {
  original_request: SAMPLE_REQUEST,

  confirmed: [
    {
      item: "Website for a fitness business",
      evidence_quote: "website for my fitness business",
      explanation: "The client explicitly requested a website for their fitness business."
    },
    {
      item: "Homepage",
      evidence_quote: "homepage",
      explanation: "A homepage is explicitly requested."
    },
    {
      item: "Membership plans",
      evidence_quote: "membership plans",
      explanation: "The website must include membership plans."
    },
    {
      item: "Contact page",
      evidence_quote: "contact page",
      explanation: "A contact page is explicitly requested."
    },
    {
      item: "Mobile-friendly design",
      evidence_quote: "Make it mobile friendly",
      explanation: "Mobile responsiveness is explicitly requested."
    }
  ],

  unclear: [
    {
      item: "Membership plan functionality",
      evidence_quote: "membership plans",
      explanation: "The client has not specified whether plans are informational or interactive."
    },
    {
      item: "Project timeline",
      evidence_quote: "ASAP",
      explanation: "A specific deadline has not been provided."
    }
  ],

  missing: [
    {
      item: "Website content and images",
      why_it_matters: "The developer needs to know whether the client will supply content and images."
    },
    {
      item: "Domain and hosting",
      why_it_matters: "Deployment requirements and hosting preferences have not been discussed."
    }
  ],

  deliverables: [
    {
      item: "Homepage",
      evidence_quote: "homepage",
      status: "confirmed"
    },
    {
      item: "Membership plans section",
      evidence_quote: "membership plans",
      status: "confirmed"
    },
    {
      item: "Contact page",
      evidence_quote: "contact page",
      status: "confirmed"
    },
    {
      item: "Mobile-responsive website",
      evidence_quote: "Make it mobile friendly",
      status: "confirmed"
    }
  ],

  client_questions: [
    {
      question: "Should customers be able to purchase memberships online?",
      priority: "high",
      reason: "Payment functionality could significantly affect the website's scope."
    },
    {
      question: "Will you provide the website content, images and branding?",
      priority: "medium",
      reason: "These materials are needed to complete the website."
    },
    {
      question: "What is your preferred launch date?",
      priority: "medium",
      reason: "ASAP needs to be converted into a specific deadline."
    }
  ],

  draft_brief: `PROJECT BRIEF: FITNESS BUSINESS WEBSITE

PROJECT OVERVIEW
Develop a modern, mobile-friendly website for a fitness business.

CONFIRMED REQUIREMENTS
- Homepage
- Membership plans section
- Contact page
- Mobile-responsive design

ITEMS REQUIRING CLARIFICATION
- Whether membership plans require online purchasing or payment functionality.
- Specific project deadline.

ADDITIONAL DECISIONS TO CONFIRM
- Website content, images and branding.
- Domain and hosting preferences.

DELIVERABLES
1. Homepage
2. Membership plans section
3. Contact page
4. Mobile-responsive website

NEXT STEPS
Confirm the outstanding decisions with the client before finalising the project scope.`,

  validation_warnings: []
};

const LOADING_MESSAGES = [
  "Reading your project request...",
  "Identifying confirmed requirements...",
  "Finding unclear details and missing decisions...",
  "Preparing your draft project brief...",
];

function App() {
  const [request, setRequest] = useState("");
  const [result, setResult] = useState(null);
  const [brief, setBrief] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [checked, setChecked] = useState([]);
  const [loadingStep, setLoadingStep] = useState(0);
  const [isDemo, setIsDemo] = useState(false);

  useEffect(() => {
  if (!loading) return;

  const intervalId = setInterval(() => {
    setLoadingStep((current) => (current + 1) % LOADING_MESSAGES.length);
  }, 2200);

  return () => clearInterval(intervalId);
}, [loading]);

  async function analyzeRequest(e) {
    e.preventDefault();

    if (request.trim().length < 20) {
      setError("Please enter a request with at least 20 characters.");
      return;
    }

    setLoading(true);
    setIsDemo(false);
    setLoadingStep(0);
    setError("");
    setResult(null);
    setChecked([]);

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ request: request.trim() }),
      });

      const data = await response.json();

      if (!response.ok) {
  if (response.status === 429) {
    throw new Error(
      "AI request limit reached. Please wait a little before trying again."
    );
  }

  if (response.status === 503) {
    throw new Error(
      "AI service is temporarily unavailable. Please try again shortly."
    );
  }

  throw new Error(data.detail || "Analysis failed. Please try again.");
}

      setResult(data);
      setBrief(data.draft_brief || "");
    } catch (err) {
      setError(
        err.message ||
          "Could not connect to BriefReady. Check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      setError("Clipboard access failed. Please copy the text manually.");
    }
  }

  function toggleCheck(index) {
    setChecked((previous) =>
      previous.includes(index)
        ? previous.filter((item) => item !== index)
        : [...previous, index]
    );
  }

  function loadDemo() {
  setRequest(SAMPLE_REQUEST);
  setResult(SAMPLE_RESULT);
  setBrief(SAMPLE_RESULT.draft_brief);
  setChecked([]);
  setError("");
  setIsDemo(true);
}

  function startNewAnalysis() {
    setRequest("");
    setResult(null);
    setBrief("");
    setError("");
    setChecked([]);
    setIsDemo(false);
  }

  // Keep questions grouped by urgency while preserving their original order
  // within each priority level.
  const priorityRank = { high: 0, medium: 1, low: 2 };
  const allQuestions = (result?.client_questions || [])
    .map((question, originalIndex) => ({ question, originalIndex }))
    .sort((a, b) => {
      const rankA = priorityRank[a.question.priority?.toLowerCase()] ?? 3;
      const rankB = priorityRank[b.question.priority?.toLowerCase()] ?? 3;
      return rankA - rankB || a.originalIndex - b.originalIndex;
    })
    .map(({ question }) => question);

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#">
          <div className="brand-icon">
            <Sparkles size={21} />
          </div>
          <span>Brief<span className="brand-light">Ready</span></span>
        </a>

        <div className="topbar-right">
          <span className="privacy-label">
            <ShieldCheck size={15} />
            Your workspace
          </span>
          <span className="version-label">BETA</span>
        </div>
      </header>

      <main className="main-container">
        <section className="hero">
          <div className="eyebrow">
            <Sparkles size={14} />
            FROM VAGUE TO CLEAR
          </div>
          <h1>Every great project<br />starts with a <span>clear brief.</span></h1>
          <p>
            Turn scattered client requests into structured project briefs.
            Know what's confirmed, what's unclear, and what's still missing.
          </p>
        </section>

        <section className="workspace">
          <div className="section-heading">
            <div>
              <span className="step-label">STEP 01</span>
              <h2>Paste your project request</h2>
            </div>
            {result && (
              <button className="text-button" onClick={startNewAnalysis}>
                <RotateCcw size={15} /> New analysis
              </button>
            )}
          </div>

          <form onSubmit={analyzeRequest}>
            <textarea
              className="request-input"
              value={request}
              onChange={(e) => setRequest(e.target.value)}
              placeholder="Paste the client's message, email, or project request here..."
              maxLength={12000}
            />

            <div className="input-footer">
              <span>{request.length.toLocaleString()} / 12,000 characters</span>
              <div className="sample-actions">
  <button
    type="button"
    className="sample-button"
    onClick={() => setRequest(SAMPLE_REQUEST)}
  >
    Try sample request
  </button>

  <button
    type="button"
    className="demo-button"
    onClick={loadDemo}
  >
    <Sparkles size={13} />
    Preview demo
  </button>
</div>
            </div>

            <button className="analyze-button" type="submit" disabled={loading}>
              {loading ? (
                <>
                  <LoaderCircle className="spin" size={18} />
                  Analyzing your request...
                </>
              ) : (
                <>
                  <Sparkles size={18} />
                  Analyze project request
                  <ArrowRight size={17} />
                </>
              )}
            </button>
          </form>

          {loading && (
  <div className="loading-panel" aria-live="polite">
    <div className="loading-icon">
      <LoaderCircle className="spin" size={24} />
    </div>

    <div className="loading-content">
      <strong>BriefReady is working on your request</strong>
      <p key={loadingStep}>
        {LOADING_MESSAGES[loadingStep]}
      </p>

      <div className="loading-track">
        <div className="loading-progress" />
      </div>

      <span>This may take a few moments. Please don't close this page.</span>
    </div>
  </div>
)}

{error && (
  <div className="error-message">
    <AlertCircle size={18} />
    {error}
  </div>
)}
        </section>

        {result && (
          <section className="results-section">
            <div className="results-heading">
              <div>
                <span className="step-label">STEP 02</span>
                <h2>Your requirement analysis</h2>
                <p>Review the findings before sharing the brief with anyone.</p>
              </div>
              <span className={`analysis-status ${isDemo ? "demo-status" : ""}`}>
  {isDemo ? (
    <>
      <Sparkles size={15} /> Demo preview
    </>
  ) : (
    <>
      <CheckCircle2 size={15} /> Analysis complete
    </>
  )}
</span>
            </div>

            {isDemo && (
  <div className="demo-notice">
    <Sparkles size={16} />
    <span>
      You're viewing sample results. No AI API request was made.
    </span>
  </div>
)}

            <div className={`quality-card ${
  result.validation_warnings?.length > 0 ? "has-warnings" : "is-clean"
}`}>
  <div className="quality-icon">
    {result.validation_warnings?.length > 0 ? (
      <AlertCircle size={21} />
    ) : (
      <ShieldCheck size={21} />
    )}
  </div>

  <div className="quality-content">
    <h3>Brief Quality Check</h3>

    {result.validation_warnings?.length > 0 ? (
      <>
        <p>Some consistency issues need your attention.</p>

        <ul>
          {result.validation_warnings.map((warning, index) => (
            <li key={index}>{warning}</li>
          ))}
        </ul>
      </>
    ) : (
      <p>No consistency issues detected in the automated checks. Human review is still recommended.</p>
    )}
  </div>
</div>

            <div className="summary-grid">
              <SummaryCard
                icon={<CheckCircle2 />}
                title="Confirmed"
                count={result.confirmed?.length || 0}
                description="Explicitly stated"
                color="green"
              />
              <SummaryCard
                icon={<AlertCircle />}
                title="Unclear"
                count={result.unclear?.length || 0}
                description="Needs clarification"
                color="amber"
              />
              <SummaryCard
                icon={<CircleHelp />}
                title="Missing"
                count={result.missing?.length || 0}
                description="Not provided"
                color="red"
              />
            </div>

            <div className="results-grid">
              <div className="analysis-column">
                <AnalysisGroup
                  title="Confirmed requirements"
                  subtitle="These details were explicitly mentioned."
                  icon={<CheckCircle2 />}
                  color="green"
                  items={result.confirmed}
                  type="requirement"
                />

                <AnalysisGroup
                  title="Needs clarification"
                  subtitle="These details need more precise definitions."
                  icon={<AlertCircle />}
                  color="amber"
                  items={result.unclear}
                  type="requirement"
                />

                <AnalysisGroup
                  title="Missing decisions"
                  subtitle="Important information the client hasn't provided."
                  icon={<CircleHelp />}
                  color="red"
                  items={result.missing}
                  type="missing"
                />
              </div>

              <div className="side-column">
                <div className="result-card">
                  <div className="card-heading">
                    <div className="card-title">
                      <ClipboardCheck size={19} />
                      <h3>Deliverables checklist</h3>
                    </div>
                    <span className="count-pill">
                      {checked.length}/{result.deliverables?.length || 0} completed
                    </span>
                  </div>

                  <div className="checklist-progress">
  <div className="progress-info">
    <span>Completion progress</span>
    <strong>
      {result.deliverables?.length
        ? Math.round(
            (checked.length / result.deliverables.length) * 100
          )
        : 0}%
    </strong>
  </div>

  <div className="progress-track">
    <div
      className="progress-fill"
      style={{
        width: `${
          result.deliverables?.length
            ? (checked.length / result.deliverables.length) * 100
            : 0
        }%`,
      }}
    />
  </div>
</div>

                  <div className="checklist">
                    {result.deliverables?.length ? (
                      result.deliverables.map((item, index) => (
                        <label className="check-item" key={index}>
                          <input
                            type="checkbox"
                            checked={checked.includes(index)}
                            onChange={() => toggleCheck(index)}
                          />
                          <span className={checked.includes(index) ? "completed" : ""}>
                            {item.item}
                          </span>
                          {item.status === "to_confirm" && (
                            <small>To confirm</small>
                          )}
                        </label>
                      ))
                    ) : (
                      <p className="empty-state">No explicit deliverables identified.</p>
                    )}
                  </div>

                  <button
                    className="copy-button"
                    onClick={() =>
                      copyText(
                        (result.deliverables || [])
                          .map((item) => `- ${item.item} (${item.status})`)
                          .join("\n")
                      )
                    }
                  >
                    <Copy size={15} /> Copy checklist
                  </button>
                </div>

                <div className="result-card">
                  <div className="card-heading">
                    <div className="card-title">
                      <MessageCircleQuestion size={19} />
                      <h3>Ask your client</h3>
                    </div>
                  </div>

                  <div className="questions-list">
                    {allQuestions.map((item, index) => (
                      <div className="question-item" key={index}>
                        <div className="question-top">
                          <span className={`priority ${item.priority}`}>
                            {item.priority} priority
                          </span>
                        </div>
                        <p>{item.question}</p>
                        <span className="question-reason">{item.reason}</span>
                      </div>
                    ))}
                  </div>

                  <button
                    className="copy-button"
                    onClick={() =>
                      copyText(allQuestions.map((q) => q.question).join("\n\n"))
                    }
                  >
                    <Copy size={15} /> Copy questions
                  </button>
                </div>
              </div>
            </div>

            <div className="result-card brief-card">
              <div className="card-heading">
                <div className="card-title">
                  <FileText size={20} />
                  <div>
                    <h3>Your draft project brief</h3>
                    <p>Edit this brief before sharing it with your client.</p>
                  </div>
                </div>
                <button className="copy-button compact" onClick={() => copyText(brief)}>
                  <Copy size={15} /> Copy brief
                </button>
              </div>

              <textarea
                className="brief-editor"
                value={brief}
                onChange={(e) => setBrief(e.target.value)}
                rows={9}
              />

              <div className="brief-footer">
                <ShieldCheck size={15} />
                Human review recommended before final approval.
              </div>
            </div>

            <div className="original-card">
              <span className="step-label">SOURCE MATERIAL</span>
              <h3>Original client request</h3>
              <blockquote>{result.original_request}</blockquote>
            </div>
          </section>
        )}

        <footer className="footer">
          <span>BriefReady © 2026</span>
          <span>Clearer projects. Better conversations.</span>
        </footer>
      </main>
    </div>
  );
}

function SummaryCard({ icon, title, count, description, color }) {
  return (
    <div className={`summary-card ${color}`}>
      <div className="summary-icon">{icon}</div>
      <div>
        <span className="summary-count">{count}</span>
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  );
}

function AnalysisGroup({ title, subtitle, icon, color, items, type }) {
  return (
    <div className={`result-card analysis-card ${color}`}>
      <div className="card-heading">
        <div className="card-title">
          {icon}
          <div>
            <h3>{title}</h3>
            <p>{subtitle}</p>
          </div>
        </div>
        <span className="count-pill">{items?.length || 0}</span>
      </div>

      <div className="requirement-list">
        {items?.length ? (
          items.map((item, index) => (
            <div className="requirement-item" key={index}>
              <strong>{item.item}</strong>

              {item.evidence_quote && (
                <blockquote className="evidence-quote">
                  "{item.evidence_quote}"
                </blockquote>
              )}

              <p>
                {type === "missing" ? item.why_it_matters : item.explanation}
              </p>
            </div>
          ))
        ) : (
          <p className="empty-state">No items identified in this category.</p>
        )}
      </div>
    </div>
  );
}

export default App;
