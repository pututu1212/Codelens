import { useEffect, useState } from "react";
import Editor from "@monaco-editor/react";
import "./App.css";

const starterCode = `#include <vector>
using namespace std;

int binarySearch(vector<int>& a, int target) {
    int left = 0;
    int right = a.size();

    while (left <= right) {
        int mid = (left + right) / 2;

        if (a[mid] == target)
            return mid;

        if (a[mid] < target)
            left = mid + 1;
        else
            right = mid - 1;
    }

    return -1;
}`;

// Local Docker backend.
// The browser must access the backend through the host-mapped port.
const LOCAL_BACKEND_URL = "http://127.0.0.1:8000";

// Deployed backend for the live website.
const DEPLOYED_BACKEND_URL =
    "https://codelens-api-1s4q.onrender.com";

// Use an explicitly supplied backend URL if one exists.
// Otherwise use the local backend while developing and the
// deployed backend for the production website.
const BACKEND_URL =
    import.meta.env.VITE_BACKEND_URL ||
    (window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1"
        ? LOCAL_BACKEND_URL
        : DEPLOYED_BACKEND_URL);

function App() {
    const [code, setCode] = useState(starterCode);
    const [analysis, setAnalysis] = useState(null);
    const [loading, setLoading] = useState(false);
    const [backendOnline, setBackendOnline] = useState(false);

    useEffect(() => {
        const checkBackend = async () => {
            try {
                const response = await fetch(`${BACKEND_URL}/health`);
                setBackendOnline(response.ok);
            } catch {
                setBackendOnline(false);
            }
        };

        checkBackend();

        const interval = setInterval(checkBackend, 5000);

        return () => clearInterval(interval);
    }, []);

    const showError = (title, message) => {
        setAnalysis({
            error: true,
            errorTitle: title,
            errorMessage: message,
        });
    };

    const analyzeCode = async () => {
        if (!code.trim()) {
            showError(
                "No code to analyze",
                "Paste or write some C++ code in the editor first."
            );
            return;
        }

        if (!backendOnline) {
            showError(
                "Backend is offline",
                "Start the CodeLens backend, then try analyzing again."
            );
            return;
        }

        setLoading(true);
        setAnalysis(null);

        try {
            const response = await fetch(`${BACKEND_URL}/analyze`, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ code }),
            });

            if (!response.ok) {
                let message =
                    "The analyzer could not process this request.";

                try {
                    const errorData = await response.json();
                    message = errorData.detail || message;
                } catch {
                    // Keep fallback message.
                }

                throw new Error(message);
            }

            const data = await response.json();

            setAnalysis({
                issue_count: data.issue_count ?? 0,
                issues: Array.isArray(data.issues)
                    ? data.issues
                    : [],
                complexity: data.complexity ?? {
                    time: "Unknown",
                    space: "Unknown",
                    explanation:
                        "Complexity could not be determined.",
                },
                counterexamples: Array.isArray(
                    data.counterexamples
                )
                    ? data.counterexamples
                    : [],
            });
        } catch (error) {
            showError(
                "Analysis failed",
                error.message ||
                    "Could not connect to the CodeLens backend."
            );
        } finally {
            setLoading(false);
        }
    };

    const clearCode = () => {
        setCode("");
        setAnalysis(null);
    };

    const loadExample = () => {
        setCode(starterCode);
        setAnalysis(null);
    };

    return (
        <div className="app">
            <header className="topbar">
                <div>
                    <h1>CodeLens</h1>
                    <p>
                        Understand your C++ code before it breaks.
                    </p>
                </div>

                <div className="status">
                    <span
                        className={`status-dot ${
                            backendOnline
                                ? "online"
                                : "offline"
                        }`}
                    ></span>

                    {backendOnline
                        ? "Analyzer Ready"
                        : "Backend Offline"}
                </div>
            </header>

            <main className="workspace">
                <section className="editor-panel">
                    <div className="panel-header">
                        <div>
                            <h2>C++ Code</h2>
                            <span>
                                Paste or write your solution
                            </span>
                        </div>

                        <div className="editor-actions">
                            <button
                                className="secondary-button"
                                onClick={loadExample}
                                disabled={loading}
                            >
                                Load Example
                            </button>

                            <button
                                className="secondary-button"
                                onClick={clearCode}
                                disabled={loading}
                            >
                                Clear
                            </button>

                            <button
                                className="analyze-button"
                                onClick={analyzeCode}
                                disabled={
                                    loading ||
                                    !backendOnline
                                }
                            >
                                {loading
                                    ? "Analyzing..."
                                    : "Analyze Code"}
                            </button>
                        </div>
                    </div>

                    <div className="editor">
                        <Editor
                            height="calc(100vh - 190px)"
                            defaultLanguage="cpp"
                            theme="vs-dark"
                            value={code}
                            onChange={(value) =>
                                setCode(value || "")
                            }
                            options={{
                                minimap: {
                                    enabled: false,
                                },
                                fontSize: 15,
                                padding: {
                                    top: 16,
                                },
                                automaticLayout: true,
                                scrollBeyondLastLine: false,
                            }}
                        />
                    </div>
                </section>

                <section className="analysis-panel">
                    <div className="panel-header">
                        <div>
                            <h2>Analysis</h2>
                            <span>
                                What CodeLens sees
                            </span>
                        </div>
                    </div>

                    {!analysis && !loading && (
                        <div className="empty-state">
                            <div className="empty-icon">
                                ⌕
                            </div>

                            <h3>
                                Ready to inspect your code
                            </h3>

                            <p>
                                Run the analyzer to find bugs,
                                estimate complexity and generate
                                counterexamples.
                            </p>
                        </div>
                    )}

                    {loading && (
                        <div className="empty-state">
                            <div className="empty-icon">
                                ◷
                            </div>

                            <h3>
                                Analyzing your code
                            </h3>

                            <p>
                                Checking for common C++ issues.
                            </p>
                        </div>
                    )}

                    {analysis?.error && (
                        <div className="error-card">
                            <h3>
                                {analysis.errorTitle}
                            </h3>

                            <p>
                                {analysis.errorMessage}
                            </p>
                        </div>
                    )}

                    {analysis && !analysis.error && (
                        <div className="results">
                            <div className="summary-card">
                                <span>Issues Found</span>

                                <strong>
                                    {analysis.issue_count}
                                </strong>
                            </div>

                            <div className="result-section">
                                <h3>Complexity</h3>

                                <div className="complexity-card">
                                    <div>
                                        <span>Time</span>

                                        <strong>
                                            {
                                                analysis
                                                    .complexity
                                                    .time
                                            }
                                        </strong>
                                    </div>

                                    <div>
                                        <span>Space</span>

                                        <strong>
                                            {
                                                analysis
                                                    .complexity
                                                    .space
                                            }
                                        </strong>
                                    </div>
                                </div>

                                <p>
                                    {
                                        analysis.complexity
                                            .explanation
                                    }
                                </p>
                            </div>

                            <div className="result-section">
                                <h3>Issues</h3>

                                {analysis.issues.length === 0 ? (
                                    <div className="success-card">
                                        No obvious issues
                                        detected.
                                    </div>
                                ) : (
                                    analysis.issues.map(
                                        (issue, index) => (
                                            <div
                                                className="issue-card"
                                                key={`${issue.type}-${issue.line}-${index}`}
                                            >
                                                <div className="issue-top">
                                                    <strong>
                                                        {
                                                            issue.type
                                                        }
                                                    </strong>

                                                    <span
                                                        className={`severity ${issue.severity}`}
                                                    >
                                                        {
                                                            issue.severity
                                                        }
                                                    </span>
                                                </div>

                                                <p>
                                                    {
                                                        issue.message
                                                    }
                                                </p>

                                                <code>
                                                    Line{" "}
                                                    {
                                                        issue.line
                                                    }
                                                    :{" "}
                                                    {
                                                        issue.evidence
                                                    }
                                                </code>
                                            </div>
                                        )
                                    )
                                )}
                            </div>

                            <div className="result-section">
                                <h3>Counterexamples</h3>

                                {analysis.counterexamples
                                    .length === 0 ? (
                                    <p>
                                        No counterexamples were
                                        generated.
                                    </p>
                                ) : (
                                    analysis.counterexamples.map(
                                        (
                                            example,
                                            index
                                        ) => (
                                            <div
                                                className="counterexample-card"
                                                key={`${example.issue}-${index}`}
                                            >
                                                <strong>
                                                    {
                                                        example.issue
                                                    }
                                                </strong>

                                                <p>
                                                    <b>
                                                        Input:
                                                    </b>{" "}
                                                    {
                                                        example.input
                                                    }
                                                </p>

                                                <p>
                                                    <b>
                                                        Target:
                                                    </b>{" "}
                                                    {
                                                        example.target
                                                    }
                                                </p>

                                                <p>
                                                    <b>
                                                        Expected:
                                                    </b>{" "}
                                                    {
                                                        example.expected
                                                    }
                                                </p>

                                                <p>
                                                    <b>
                                                        Risk:
                                                    </b>{" "}
                                                    {
                                                        example.risk
                                                    }
                                                </p>
                                            </div>
                                        )
                                    )
                                )}
                            </div>
                        </div>
                    )}
                </section>
            </main>
        </div>
    );
}

export default App;