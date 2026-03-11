import { useRef, useState, useCallback } from 'react'

const ACCEPTED_TYPES = ['.csv', '.xlsx']
const MAX_SIZE_MB = 10

function formatFileSize(bytes) {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

function FileUpload({ file, setFile, disabled }) {
  const inputRef = useRef(null)
  const [isDragActive, setIsDragActive] = useState(false)

  const handleFile = useCallback((selectedFile) => {
    if (!selectedFile) return

    const ext = '.' + selectedFile.name.split('.').pop().toLowerCase()
    if (!ACCEPTED_TYPES.includes(ext)) {
      alert('Please upload a .csv or .xlsx file')
      return
    }

    if (selectedFile.size > MAX_SIZE_MB * 1024 * 1024) {
      alert(`File too large. Maximum size is ${MAX_SIZE_MB}MB.`)
      return
    }

    setFile(selectedFile)
  }, [setFile])

  const handleDragEnter = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (!disabled) setIsDragActive(true)
  }

  const handleDragLeave = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)
  }

  const handleDragOver = (e) => {
    e.preventDefault()
    e.stopPropagation()
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setIsDragActive(false)
    if (!disabled && e.dataTransfer.files?.[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleClick = () => {
    if (!disabled) inputRef.current?.click()
  }

  const handleInputChange = (e) => {
    handleFile(e.target.files?.[0])
    e.target.value = '' // reset so same file can be re-selected
  }

  const removeFile = (e) => {
    e.stopPropagation()
    setFile(null)
  }

  return (
    <div>
      <div
        id="file-dropzone"
        className={`dropzone ${isDragActive ? 'dropzone--active' : ''} ${file ? 'dropzone--has-file' : ''}`}
        onClick={handleClick}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        role="button"
        tabIndex={0}
        aria-label="Upload file"
      >
        <input
          ref={inputRef}
          type="file"
          accept=".csv,.xlsx"
          onChange={handleInputChange}
          style={{ display: 'none' }}
          aria-hidden="true"
        />

        {!file ? (
          <>
            <span className="dropzone__icon">📁</span>
            <p className="dropzone__text">
              Drag & drop your file here, or <strong>click to browse</strong>
            </p>
            <p className="dropzone__hint">Supports .csv and .xlsx files • Max {MAX_SIZE_MB}MB</p>
          </>
        ) : (
          <>
            <span className="dropzone__icon">✅</span>
            <p className="dropzone__text">File selected</p>
          </>
        )}
      </div>

      {file && (
        <div className="file-info">
          <span className="file-info__icon">
            {file.name.endsWith('.csv') ? '📊' : '📗'}
          </span>
          <div className="file-info__details">
            <div className="file-info__name">{file.name}</div>
            <div className="file-info__size">{formatFileSize(file.size)}</div>
          </div>
          <button
            className="file-info__remove"
            onClick={removeFile}
            title="Remove file"
            aria-label="Remove selected file"
          >
            ✕
          </button>
        </div>
      )}
    </div>
  )
}

export default FileUpload
