import { useState, useRef, useMemo, useEffect, useCallback } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

function formatTime(seconds) {
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

function getObjectEmoji(name) {
  const map = {
    person: '🧑', car: '🚗', dog: '🐕', cat: '🐱', bus: '🚌',
    truck: '🚛', bicycle: '🚲', motorcycle: '🏍️', bird: '🐦',
    horse: '🐴', chair: '🪑', bottle: '🍾', tv: '📺', laptop: '💻',
    phone: '📱', book: '📖', cup: '☕', clock: '🕐', umbrella: '☂️',
    backpack: '🎒', handbag: '👜', knife: '🔪', fork: '🍴',
    airplane: '✈️', boat: '⛵', train: '🚆', bed: '🛏️',
  }
  return map[name?.toLowerCase()] || '📦'
}

function App() {
  const [tab, setTab] = useState('upload') // 'upload' | 'library'

  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [analysis, setAnalysis] = useState(null)
  const [statusMessage, setStatusMessage] = useState(null)
  const [analysisSummary, setAnalysisSummary] = useState(null)
  const [videoName, setVideoName] = useState('')
  const [canPlay, setCanPlay] = useState(false)

  const [searchQuery, setSearchQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [searchResults, setSearchResults] = useState(null)
  const [searchMeta, setSearchMeta] = useState(null)

  const [videoLibrary, setVideoLibrary] = useState([])
  const [libraryLoading, setLibraryLoading] = useState(false)

  const [dragging, setDragging] = useState(false)
  const fileInputRef = useRef(null)
  const videoRef = useRef(null)

  const summarizedAnalysis = useMemo(() => {
    if (!analysis || analysis.length === 0) return null

    const map = new Map()
    analysis.forEach((item) => {
      if (!item?.object) return
      const key = item.object.toLowerCase()
      const existing = map.get(key)
      if (!existing) {
        map.set(key, { object: item.object, firstTime: item.time ?? 0, count: 1 })
      } else {
        existing.count += 1
        if (typeof item.time === 'number' && item.time < existing.firstTime) {
          existing.firstTime = item.time
        }
      }
    })

    if (map.size === 0) return null
    return Array.from(map.values()).sort((a, b) => a.firstTime - b.firstTime)
  }, [analysis])

  const fetchLibrary = useCallback(async () => {
    setLibraryLoading(true)
    try {
      const res = await fetch(`${API_URL}/video-list`)
      const data = await res.json()
      setVideoLibrary(data.videos || [])
    } catch {
      // silently ignore
    } finally {
      setLibraryLoading(false)
    }
  }, [])

  useEffect(() => {
    if (tab === 'library') fetchLibrary()
  }, [tab, fetchLibrary])

  const handleFileSelect = (e) => {
    const selected = e.target.files[0]
    if (selected) {
      setFile(selected)
      setStatusMessage(null)
      setAnalysis(null)
      setAnalysisSummary(null)
      setVideoName('')
      setCanPlay(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragging(false)
    const dropped = e.dataTransfer.files[0]
    if (dropped && dropped.type.startsWith('video/')) {
      setFile(dropped)
      setStatusMessage(null)
      setAnalysis(null)
      setAnalysisSummary(null)
      setVideoName('')
      setCanPlay(false)
    }
  }

  const handleUpload = async () => {
    if (!file) return

    setUploading(true)
    setUploadProgress(0)
    setStatusMessage({ type: 'loading', text: 'מעלה ומנתח את הסרטון... זה עשוי לקחת כמה רגעים ⏳' })
    setAnalysis(null)
    setAnalysisSummary(null)

    const progressInterval = setInterval(() => {
      setUploadProgress(prev => {
        if (prev >= 90) { clearInterval(progressInterval); return 90 }
        return prev + Math.random() * 15
      })
    }, 500)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await fetch(`${API_URL}/upload-video`, {
        method: 'POST',
        body: formData,
      })

      clearInterval(progressInterval)
      setUploadProgress(100)

      if (!response.ok) throw new Error('Upload failed')

      const data = await response.json()

      const analysisResults = data.analysis || []
      const summaryInfo = data.summary || null
      setAnalysis(analysisResults)
      setAnalysisSummary(summaryInfo)
      setVideoName(data.filename || '')
      setCanPlay(false)

      const uniqueObjects = summaryInfo?.unique_count ?? new Set(
        analysisResults.filter(i => i?.object).map(i => i.object.toLowerCase())
      ).size

      setStatusMessage({
        type: 'success',
        text: `✅ הניתוח הושלם! נמצאו ${uniqueObjects} אובייקטים ייחודיים`,
      })
    } catch {
      clearInterval(progressInterval)
      setStatusMessage({ type: 'error', text: '❌ שגיאה בהעלאת הסרטון. ודא שהשרת פעיל.' })
    } finally {
      setUploading(false)
      setTimeout(() => setUploadProgress(0), 1000)
    }
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) return

    setSearching(true)
    setSearchResults(null)
    setSearchMeta(null)

    try {
      const response = await fetch(`${API_URL}/search?object=${encodeURIComponent(searchQuery.trim())}`)
      if (!response.ok) throw new Error('Search failed')

      const data = await response.json()
      setSearchResults(data.results || [])
      setSearchMeta({
        query: data.query || searchQuery.trim(),
        translated: data.translated_query || '',
      })
    } catch {
      setStatusMessage({ type: 'error', text: '❌ שגיאה בחיפוש. ודא שהשרת פעיל.' })
    } finally {
      setSearching(false)
    }
  }

  const handleSearchKeyDown = (e) => {
    if (e.key === 'Enter') handleSearch()
  }

  const loadVideoFromLibrary = (name) => {
    setVideoName(name)
    setCanPlay(false)
    setTab('upload')
    setAnalysis(null)
    setAnalysisSummary(null)
    setStatusMessage(null)
  }

  return (
    <div className="app">
      <header className="header">
        <span className="header-icon">🎬</span>
        <h1>Video Search AI</h1>
      </header>

      <nav className="tab-nav">
        <button
          className={`tab-btn ${tab === 'upload' ? 'active' : ''}`}
          onClick={() => setTab('upload')}
        >
          📤 העלאה וניתוח
        </button>
        <button
          className={`tab-btn ${tab === 'library' ? 'active' : ''}`}
          onClick={() => setTab('library')}
        >
          🎞️ ספריית סרטונים
        </button>
      </nav>

      <main className="main-content">

        {tab === 'upload' && (
          <>
            {videoName && (
              <section className="upload-section" style={{ marginTop: '1rem' }}>
                <h3 style={{ color: '#c4b5fd', marginTop: 0 }}>נגן וידאו</h3>
                <video
                  ref={videoRef}
                  width={600}
                  controls
                  src={`${API_URL}/videos/${encodeURIComponent(videoName)}`}
                  onLoadedMetadata={() => setCanPlay(true)}
                  onError={() => {
                    setCanPlay(false)
                    setStatusMessage({ type: 'error', text: '❌ לא ניתן לטעון את הוידאו.' })
                  }}
                  style={{ maxWidth: '100%', borderRadius: 12, border: '1px solid rgba(255,255,255,0.08)' }}
                />
              </section>
            )}

            <section className="upload-section">
              <div
                className={`upload-zone ${dragging ? 'dragging' : ''}`}
                onClick={() => fileInputRef.current?.click()}
                onDragOver={(e) => { e.preventDefault(); setDragging(true) }}
                onDragLeave={() => setDragging(false)}
                onDrop={handleDrop}
              >
                <span className="upload-icon">🎥</span>
                <h3>גרור סרטון לכאן או לחץ לבחירה</h3>
                <p>MP4, AVI, MOV — עד 500MB</p>
                <input ref={fileInputRef} type="file" accept="video/*" onChange={handleFileSelect} />
              </div>

              {file && (
                <div className="file-info">
                  <span>🎞️ {file.name}</span>
                  <button className="remove-btn" onClick={(e) => { e.stopPropagation(); setFile(null) }}>✕</button>
                </div>
              )}

              <button className="upload-btn" onClick={handleUpload} disabled={!file || uploading}>
                {uploading ? <><span className="spinner"></span>מנתח...</> : <>🚀 העלה ונתח סרטון</>}
              </button>

              {uploading && (
                <div className="progress-container">
                  <div className="progress-bar-bg">
                    <div className="progress-bar-fill" style={{ width: `${uploadProgress}%` }} />
                  </div>
                  <div className="progress-text">{Math.round(uploadProgress)}% הושלם</div>
                </div>
              )}

              {statusMessage && (
                <div className={`status-message ${statusMessage.type}`}>
                  {statusMessage.type === 'loading' && <span className="spinner"></span>}
                  {statusMessage.text}
                </div>
              )}

              {(analysisSummary?.ai_text || analysisSummary?.text) && (
                <div className="analysis-summary">
                  <div className="summary-header">
                    <h3>🧠 תובנות מהירות</h3>
                    {analysisSummary?.ai_text && <span className="summary-badge">AI</span>}
                  </div>
                  <p>{analysisSummary?.ai_text || analysisSummary?.text}</p>
                  {analysisSummary.top_objects?.length > 0 && (
                    <div className="summary-tags">
                      {analysisSummary.top_objects.map((item, i) => (
                        <span className="summary-tag" key={`${item.object}-${i}`}>
                          {getObjectEmoji(item.object)} {item.object}
                          <span className="tag-time">×{item.count}</span>
                          <span className="tag-time">{item.first_time_label}</span>
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {summarizedAnalysis && summarizedAnalysis.length > 0 && (
                <div className="analysis-section">
                  <h3>🔍 אובייקטים שזוהו בסרטון</h3>
                  <div className="analysis-tags">
                    {summarizedAnalysis.map((item, i) => (
                      <span className="analysis-tag" key={`${item.object}-${i}`}>
                        {getObjectEmoji(item.object)} {item.object}
                        <span className="tag-time">{formatTime(item.firstTime)}</span>
                        {item.count > 1 && <span className="tag-time">×{item.count}</span>}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </section>

            <div className="divider"><span>חיפוש במאגר</span></div>

            <section className="search-section">
              <div className="search-box">
                <input
                  type="text"
                  placeholder='חפש אובייקט... לדוגמה: "person", "car", "כלב"'
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onKeyDown={handleSearchKeyDown}
                />
                <button
                  className="search-btn"
                  onClick={handleSearch}
                  disabled={!searchQuery.trim() || searching}
                >
                  {searching ? <span className="spinner"></span> : '🔎'}
                  חפש
                </button>
              </div>
            </section>

            {searchResults !== null && (
              searchResults.length > 0 ? (
                <section className="results-section">
                  <div className="results-header">
                    <h2>
                      תוצאות: &ldquo;{searchMeta?.query || searchQuery}&rdquo;
                      {searchMeta?.translated && searchMeta.translated !== searchMeta.query && (
                        <span className="translated"> · ({searchMeta.translated})</span>
                      )}
                    </h2>
                    <span className="results-count">{searchResults.length} תוצאות</span>
                  </div>
                  <div className="results-grid">
                    {searchResults.map((result, i) => (
                      <div className="result-card" key={i}>
                        <div className="object-name">
                          <span className="emoji">{getObjectEmoji(result.object)}</span>
                          {result.object}
                        </div>
                        {result.video_name && (
                          <div className="result-video-name">🎞️ {result.video_name}</div>
                        )}
                        <div className="timestamp">
                          🕐 זמן: <span className="time-value">{formatTime(result.time)}</span>
                        </div>
                        {videoRef.current && canPlay && videoName === result.video_name ? (
                          <div style={{ marginTop: '0.5rem' }}>
                            <button
                              className="search-btn"
                              onClick={() => {
                                videoRef.current.currentTime = result.time
                                videoRef.current.play()
                              }}
                            >
                              קפוץ לזמן
                            </button>
                          </div>
                        ) : result.video_name ? (
                          <div style={{ marginTop: '0.5rem' }}>
                            <button
                              className="search-btn"
                              onClick={() => loadVideoFromLibrary(result.video_name)}
                            >
                              טען סרטון
                            </button>
                          </div>
                        ) : null}
                      </div>
                    ))}
                  </div>
                </section>
              ) : (
                <div className="no-results">
                  <div className="icon">🔍</div>
                  <h3>
                    לא נמצאו תוצאות עבור &ldquo;{searchMeta?.query || searchQuery}&rdquo;
                    {searchMeta?.translated && searchMeta.translated !== searchMeta.query && (
                      <> · ({searchMeta.translated})</>
                    )}
                  </h3>
                  <p>נסה לחפש אובייקט אחר, או העלה סרטון קודם</p>
                </div>
              )
            )}
          </>
        )}

        {tab === 'library' && (
          <section className="library-section">
            <div className="library-header">
              <h2>🎞️ סרטונים שנותחו</h2>
              <button className="refresh-btn" onClick={fetchLibrary} disabled={libraryLoading}>
                {libraryLoading ? <span className="spinner"></span> : '🔄'} רענן
              </button>
            </div>

            {libraryLoading && (
              <div className="status-message loading">
                <span className="spinner"></span> טוען רשימה...
              </div>
            )}

            {!libraryLoading && videoLibrary.length === 0 && (
              <div className="no-results">
                <div className="icon">📭</div>
                <h3>אין סרטונים במאגר עדיין</h3>
                <p>העלה סרטון מהטאב הראשון כדי להתחיל</p>
              </div>
            )}

            {videoLibrary.length > 0 && (
              <div className="library-grid">
                {videoLibrary.map((v, i) => (
                  <div className="library-card" key={i}>
                    <div className="library-card-name">🎬 {v.video_name}</div>
                    <div className="library-card-meta">
                      <span>🔍 {v.detection_count} זיהויים</span>
                    </div>
                    <button
                      className="upload-btn"
                      style={{ marginTop: '0.75rem', padding: '0.55rem 1rem', fontSize: '0.85rem' }}
                      onClick={() => loadVideoFromLibrary(v.video_name)}
                    >
                      ▶ פתח סרטון
                    </button>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}

      </main>
    </div>
  )
}

export default App
