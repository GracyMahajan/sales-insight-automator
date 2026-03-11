import { useState, useCallback } from 'react'
import FileUpload from './components/FileUpload'
import StatusFeedback from './components/StatusFeedback'
import Header from './components/Header'

const API_URL = import.meta.env.VITE_API_URL || ''

function App() {
  const [file, setFile] = useState(null)
  const [email, setEmail] = useState('')
  const [emailError, setEmailError] = useState('')
  const [status, setStatus] = useState('idle') // idle | uploading | success | error
  const [result, setResult] = useState(null)
  const [step, setStep] = useState(0) // 0=idle, 1=parsing, 2=analyzing, 3=emailing

  const validateEmail = (value) => {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    return re.test(value)
  }

  const handleEmailChange = (e) => {
    const value = e.target.value
    setEmail(value)
    if (value && !validateEmail(value)) {
      setEmailError('Please enter a valid email address')
    } else {
      setEmailError('')
    }
  }

  const handleSubmit = useCallback(async () => {
    if (!file || !email) return
    if (!validateEmail(email)) {
      setEmailError('Please enter a valid email address')
      return
    }

    setStatus('uploading')
    setResult(null)
    setStep(1)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('email', email)

    // Simulate step progression for UX
    const stepTimer1 = setTimeout(() => setStep(2), 2000)
    const stepTimer2 = setTimeout(() => setStep(3), 6000)

    try {
      const response = await fetch(`${API_URL}/api/v1/analyze`, {
        method: 'POST',
        body: formData,
      })

      clearTimeout(stepTimer1)
      clearTimeout(stepTimer2)

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong')
      }

      setStep(3)
      setStatus('success')
      setResult(data)
    } catch (err) {
      clearTimeout(stepTimer1)
      clearTimeout(stepTimer2)
      setStatus('error')
      setResult({ message: err.message || 'Failed to process the file. Please try again.' })
    }
  }, [file, email])

  const handleReset = () => {
    setFile(null)
    setEmail('')
    setEmailError('')
    setStatus('idle')
    setResult(null)
    setStep(0)
  }

  const isSubmitDisabled = !file || !email || !validateEmail(email) || status === 'uploading'

  return (
    <div className="app">
      <Header />

      <div className="upload-card">
        <FileUpload file={file} setFile={setFile} disabled={status === 'uploading'} />

        <div className="form-group">
          <label htmlFor="email-input">📬 Recipient Email</label>
          <input
            id="email-input"
            type="email"
            className={`email-input ${emailError ? 'email-input--error' : ''}`}
            placeholder="e.g. manager@company.com"
            value={email}
            onChange={handleEmailChange}
            disabled={status === 'uploading'}
          />
          {emailError && (
            <span style={{ color: 'var(--error)', fontSize: '0.8rem', marginTop: '4px', display: 'block' }}>
              {emailError}
            </span>
          )}
        </div>

        <button
          id="submit-btn"
          className="submit-btn"
          onClick={handleSubmit}
          disabled={isSubmitDisabled}
        >
          {status === 'uploading' ? '⏳ Processing...' : '🚀 Analyze & Send Report'}
        </button>
      </div>

      <StatusFeedback
        status={status}
        result={result}
        step={step}
        onReset={handleReset}
      />

      <footer className="footer">
        <p className="footer__text">
          Built with ❤️ by{' '}
          <a href="#" className="footer__link">Rabbitt AI</a>
          {' '}• Powered by Groq &amp; Llama 3.3
        </p>
      </footer>
    </div>
  )
}

export default App
