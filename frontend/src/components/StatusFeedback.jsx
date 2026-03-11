function StatusFeedback({ status, result, step, onReset }) {
  if (status === 'idle') return null

  if (status === 'uploading') {
    const steps = [
      { label: 'Parsing', active: step >= 1, done: step > 1 },
      { label: 'AI Analysis', active: step >= 2, done: step > 2 },
      { label: 'Sending Email', active: step >= 3, done: false },
    ]

    return (
      <div className="status status--loading" id="status-loading">
        <div className="spinner"></div>
        <p className="loading-text">Processing your data...</p>
        <p className="loading-subtext">This may take a few seconds</p>

        <div className="progress-steps">
          {steps.map((s, i) => (
            <div
              key={i}
              className={`progress-step ${s.done ? 'progress-step--done' : s.active ? 'progress-step--active' : ''}`}
            >
              <span className="progress-step__dot"></span>
              {s.label}
            </div>
          ))}
        </div>
      </div>
    )
  }

  if (status === 'success') {
    return (
      <div className="status status--success" id="status-success">
        <span className="status__icon">🎉</span>
        <p className="status__title">Analysis Complete!</p>
        <p className="status__message">
          Your AI-generated sales insight has been sent to{' '}
          <strong>{result?.email_sent_to}</strong>.
          Check your inbox!
        </p>

        {result?.summary && (
          <div className="summary-preview">
            <h4>📋 Summary Preview</h4>
            <div className="summary-preview__content">{result.summary}</div>
          </div>
        )}

        <button
          className="submit-btn"
          onClick={onReset}
          style={{ marginTop: '20px' }}
        >
          🔄 Analyze Another File
        </button>
      </div>
    )
  }

  if (status === 'error') {
    return (
      <div className="status status--error" id="status-error">
        <span className="status__icon">⚠️</span>
        <p className="status__title">Something went wrong</p>
        <p className="status__message">
          {result?.message || 'An unexpected error occurred. Please try again.'}
        </p>
        <button
          className="submit-btn"
          onClick={onReset}
          style={{ marginTop: '20px', background: 'linear-gradient(135deg, #6366f1, #8b5cf6)' }}
        >
          🔄 Try Again
        </button>
      </div>
    )
  }

  return null
}

export default StatusFeedback
