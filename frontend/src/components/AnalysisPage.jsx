import { useState, useEffect } from 'react'
import './AnalysisPage.css'

function AnalysisPage({ results, video, onNavigate, jobId }) {
  const [analysisData, setAnalysisData] = useState(results)
  const [loading, setLoading] = useState(!results)
  const [visualizations, setVisualizations] = useState([])
  const [selectedVideo, setSelectedVideo] = useState(null)

  useEffect(() => {
    if (!results && jobId) {
      fetchResults()
    } else if (jobId) {
      // If results exist but no video selected, try to set annotated video
      const annotatedVideoName = `${jobId}_annotated.mp4`
      setSelectedVideo(annotatedVideoName)
      setVisualizations([annotatedVideoName])
    }
  }, [jobId, results])

  const fetchResults = async () => {
    try {
      setLoading(true)
      const response = await fetch(`http://localhost:8000/api/results/${jobId}`)
      if (!response.ok) throw new Error('Failed')
      
      const data = await response.json()
      setAnalysisData(data)
      
      // Always set the annotated video (it's always created)
      const annotatedVideoName = `${jobId}_annotated.mp4`
      setSelectedVideo(annotatedVideoName)
      
      // Get visualizations from response
      let vizList = []
      if (data.visualization_files && data.visualization_files.length > 0) {
        vizList = data.visualization_files
        
        // Find pose video - look for pose, skeleton, or annotated
        const poseVideo = data.visualization_files.find(v => 
          v.toLowerCase().includes('pose') || 
          v.toLowerCase().includes('skeleton') ||
          v.toLowerCase().includes('annotated')
        )
        
        if (poseVideo) {
          setSelectedVideo(poseVideo)
        }
      } else {
        // If no visualizations in response, add annotated video
        vizList = [annotatedVideoName]
      }
      
      setVisualizations(vizList)
      console.log('Video set to:', selectedVideo || annotatedVideoName)
      console.log('Visualizations:', vizList)
      
      setLoading(false)
    } catch (error) {
      console.error('Fetch error:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="analysis-page">
        <div className="loading">
          <div className="spinner" />
          <p>Loading analysis...</p>
        </div>
      </div>
    )
  }

  // Extract athlete data from API response
  const athlete1Data = analysisData?.athlete1 || {
    name: 'ATHLETE 1',
    age: 24,
    weight: '68kg',
    country: 'IND'
  }

  const athlete2Data = analysisData?.athlete2 || {
    name: 'ATHLETE 2',
    age: 26,
    weight: '68kg',
    country: 'IND'
  }

  // Generate initials for avatars
  const getInitials = (name) => {
    const parts = name.split(' ')
    if (parts.length >= 2) {
      return parts[0][0] + parts[1][0]
    }
    return name.substring(0, 2)
  }

  const athlete1Initials = getInitials(athlete1Data.name)
  const athlete2Initials = getInitials(athlete2Data.name)

  return (
    <div className="vyan-dashboard">
      {/* Top Bar */}
      <div className="vyan-topbar">
        <div className="vyan-live-match">
          LIVE MATCH <span className="vyan-live-dot">● LIVE</span>
        </div>
        <div className="vyan-coach">
          <span className="vyan-coach-avatar">👤</span>
          <div>
            <div className="vyan-coach-name">Coach Arjun</div>
            <div className="vyan-coach-title">Head Coach</div>
          </div>
        </div>
      </div>

      {/* Match Score Header */}
      <div className="vyan-match-header">
        <div className="vyan-athlete left">
          <img 
            src={`https://ui-avatars.com/api/?name=${encodeURIComponent(athlete1Initials)}&background=3b82f6&color=fff&size=70`} 
            alt={athlete1Data.name} 
          />
          <div className="vyan-athlete-info">
            <div className="vyan-athlete-label">MY ATHLETE</div>
            <div className="vyan-athlete-name">{athlete1Data.name.toUpperCase()}</div>
            <div className="vyan-athlete-meta">
              {athlete1Data.country} • Age {athlete1Data.age} • {athlete1Data.weight}
            </div>
          </div>
        </div>

        <div className="vyan-score-center">
          <div className="vyan-score-left">14</div>
          <div className="vyan-round-info">
            <div className="vyan-round">ROUND 2</div>
            <div className="vyan-timer">00:48</div>
          </div>
          <div className="vyan-score-right">12</div>
        </div>

        <div className="vyan-athlete right">
          <div className="vyan-athlete-info">
            <div className="vyan-athlete-label opponent">OPPONENT</div>
            <div className="vyan-athlete-name">{athlete2Data.name.toUpperCase()}</div>
            <div className="vyan-athlete-meta">
              {athlete2Data.country} • Age {athlete2Data.age} • {athlete2Data.weight}
            </div>
          </div>
          <img 
            src={`https://ui-avatars.com/api/?name=${encodeURIComponent(athlete2Initials)}&background=ef4444&color=fff&size=70`} 
            alt={athlete2Data.name} 
          />
        </div>
      </div>

      {/* Video Pose Analysis Section */}
      {selectedVideo && (
        <div className="vyan-video-section">
          <div className="vyan-video-header">
            <div className="vyan-video-title">
              <span className="vyan-video-icon">🎥</span>
              VIDEO POSE ANALYSIS
            </div>
            <div className="vyan-video-controls">
              <a 
                href={`http://localhost:8000/results/${selectedVideo}`}
                download={selectedVideo}
                className="vyan-video-btn"
              >
                💾 Download Video
              </a>
              <button className="vyan-video-btn" onClick={() => onNavigate('visualizations', { jobId })}>
                📊 View All Visualizations
              </button>
            </div>
          </div>
          <div className="vyan-video-container">
            <video 
              key={selectedVideo}
              controls
              className="vyan-video-player"
              crossOrigin="anonymous"
              onError={(e) => {
                console.error('❌ Video load error:', e);
                console.log('🔗 Video source:', e.target.src);
                if (e.target.error) {
                  console.log('📛 Error code:', e.target.error.code);
                  console.log('📛 Error message:', e.target.error.message);
                }
                // Try fallback URL
                if (!e.target.src.includes('/results/')) {
                  console.log('🔄 Trying fallback URL...');
                  e.target.src = `http://localhost:8000/results/${selectedVideo}`;
                }
              }}
              onLoadedMetadata={(e) => {
                console.log('✅ Video metadata loaded!');
                console.log('⏱️ Duration:', e.target.duration, 'seconds');
                console.log('📐 Size:', e.target.videoWidth, 'x', e.target.videoHeight);
              }}
              onCanPlay={() => {
                console.log('✅ Video ready to play!');
              }}
              onLoadStart={() => {
                console.log('🔄 Video loading started...');
              }}
            >
              <source 
                src={`http://localhost:8000/results/${selectedVideo}`} 
                type="video/mp4"
              />
              <p style={{color: '#f59e0b', padding: '1rem'}}>
                Your browser does not support video playback. 
                <a href={`http://localhost:8000/results/${selectedVideo}`} download style={{color: '#34d399'}}>
                  Download the video instead.
                </a>
              </p>
            </video>
            <div className="vyan-video-info">
              <div className="vyan-video-badge skeleton">🦴 Skeleton Tracking</div>
              <div className="vyan-video-badge pose">🎯 Pose Detection</div>
              <div className="vyan-video-badge analysis">📈 Real-time Analysis</div>
            </div>
            <div className="vyan-video-debug">
              <small>URL: {`http://localhost:8000/results/${selectedVideo}`}</small>
            </div>
          </div>
          <div className="vyan-video-filename">
            📁 {selectedVideo}
          </div>
        </div>
      )}

      {/* Debug: Show if no video found */}
      {!loading && !selectedVideo && visualizations.length > 0 && (
        <div className="vyan-video-section">
          <div className="vyan-video-header">
            <div className="vyan-video-title">
              <span className="vyan-video-icon">⚠️</span>
              NO POSE VIDEO FOUND
            </div>
          </div>
          <div className="vyan-debug-info">
            <p>Job ID: {jobId}</p>
            <p>Available visualizations ({visualizations.length}):</p>
            <ul>
              {visualizations.map((viz, idx) => (
                <li key={idx}>{viz}</li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {/* Debug: Show if no visualizations at all */}
      {!loading && !selectedVideo && visualizations.length === 0 && (
        <div className="vyan-video-section">
          <div className="vyan-video-header">
            <div className="vyan-video-title">
              <span className="vyan-video-icon">⚠️</span>
              NO VISUALIZATIONS AVAILABLE
            </div>
          </div>
          <div className="vyan-debug-info">
            <p>Job ID: {jobId}</p>
            <p>Expected video: {jobId}_annotated.mp4</p>
            <p>Check backend console for processing errors.</p>
            <button 
              className="vyan-video-btn" 
              onClick={() => {
                const testUrl = `http://localhost:8000/results/${jobId}_annotated.mp4`
                window.open(testUrl, '_blank')
              }}
            >
              🔗 Try Direct Video Link
            </button>
          </div>
        </div>
      )}

      {/* Content Grid */}
      <div className="vyan-content-grid">
        {/* Left Sidebar */}
        <div className="vyan-sidebar-left">
          <div className="vyan-panel">
            <div className="vyan-panel-header">🟢 OPPONENT DNA</div>
            <div className="vyan-dna-list">
              <div className="vyan-dna-item">
                <div className="vyan-dna-label">Fighting Style</div>
                <div className="vyan-dna-value">Aggressive Counter</div>
              </div>
              <div className="vyan-dna-item">
                <div className="vyan-dna-label">Stance</div>
                <div className="vyan-dna-value">Right Leg Forward</div>
              </div>
              <div className="vyan-dna-item">
                <div className="vyan-dna-label">Preferred Distance</div>
                <div className="vyan-dna-value">Mid-Range</div>
              </div>
              <div className="vyan-dna-item">
                <div className="vyan-dna-label">Preferred Attack</div>
                <div className="vyan-dna-value">Roundhouse Kick</div>
              </div>
              <div className="vyan-dna-item">
                <div className="vyan-dna-label">Threat Score</div>
                <div className="vyan-dna-value threat">8/100</div>
              </div>
            </div>
          </div>
          
          {/* Pose Insights */}
          <div className="vyan-panel pose-insights">
            <div className="vyan-panel-header">🦴 POSE INSIGHTS</div>
            <div className="vyan-insights-grid">
              <div className="vyan-insight-card">
                <div className="vyan-insight-icon">📐</div>
                <div className="vyan-insight-label">Body Angle</div>
                <div className="vyan-insight-value">45°</div>
              </div>
              <div className="vyan-insight-card">
                <div className="vyan-insight-icon">⚖️</div>
                <div className="vyan-insight-label">Balance</div>
                <div className="vyan-insight-value">92%</div>
              </div>
              <div className="vyan-insight-card">
                <div className="vyan-insight-icon">📏</div>
                <div className="vyan-insight-label">Reach</div>
                <div className="vyan-insight-value">180cm</div>
              </div>
              <div className="vyan-insight-card">
                <div className="vyan-insight-icon">🔄</div>
                <div className="vyan-insight-label">Rotation</div>
                <div className="vyan-insight-value">85°</div>
              </div>
            </div>
          </div>
        </div>

        {/* Main Center Content */}
        <div className="vyan-main-content">
          {/* Attack Pattern */}
          <div className="vyan-panel attack-panel">
            <div className="vyan-panel-title">ATTACK PATTERN <span className="vyan-subtitle">(THIS MATCH)</span></div>
            <div className="vyan-donut-container">
              <svg viewBox="0 0 200 200" className="vyan-donut">
                <circle cx="100" cy="100" r="75" fill="none" stroke="#1a1f2e" strokeWidth="35" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#ef4444" strokeWidth="35" 
                  strokeDasharray="197 470" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#f59e0b" strokeWidth="35" 
                  strokeDasharray="85 470" strokeDashoffset="-197" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#3b82f6" strokeWidth="35" 
                  strokeDasharray="71 470" strokeDashoffset="-282" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#10b981" strokeWidth="35" 
                  strokeDasharray="47 470" strokeDashoffset="-353" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#8b5cf6" strokeWidth="35" 
                  strokeDasharray="24 470" strokeDashoffset="-400" transform="rotate(-90 100 100)" />
                <circle cx="100" cy="100" r="75" fill="none" stroke="#6b7280" strokeWidth="35" 
                  strokeDasharray="14 470" strokeDashoffset="-424" transform="rotate(-90 100 100)" />
                <text x="100" y="88" textAnchor="middle" fill="#64748b" fontSize="12">TOTAL</text>
                <text x="100" y="104" textAnchor="middle" fill="#64748b" fontSize="12">ATTACKS</text>
                <text x="100" y="126" textAnchor="middle" fill="#fff" fontSize="26" fontWeight="bold">56</text>
              </svg>
            </div>
            <div className="vyan-legend">
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#ef4444'}}></span>
                <span className="vyan-legend-text">Roundhouse Kick 42% (24)</span>
              </div>
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#f59e0b'}}></span>
                <span className="vyan-legend-text">Back Kick 18% (10)</span>
              </div>
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#3b82f6'}}></span>
                <span className="vyan-legend-text">Front Kick 15% (8)</span>
              </div>
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#10b981'}}></span>
                <span className="vyan-legend-text">Cut Kick 10% (6)</span>
              </div>
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#8b5cf6'}}></span>
                <span className="vyan-legend-text">Punch 5% (3)</span>
              </div>
              <div className="vyan-legend-item">
                <span className="vyan-legend-dot" style={{background: '#6b7280'}}></span>
                <span className="vyan-legend-text">Others 3% (1)</span>
              </div>
            </div>
          </div>

          {/* Direction Usage */}
          <div className="vyan-panel direction-panel">
            <div className="vyan-panel-title">DIRECTION USAGE</div>
            <div className="vyan-direction-container">
              <div className="vyan-direction-item">
                <div className="vyan-direction-label">LEFT</div>
                <svg viewBox="0 0 100 100" className="vyan-direction-circle">
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#1a1f2e" strokeWidth="8" />
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#34d399" strokeWidth="8"
                    strokeDasharray="153 251" strokeDashoffset="63" transform="rotate(-90 50 50)" />
                </svg>
                <div className="vyan-direction-percent">61%</div>
              </div>
              <div className="vyan-direction-item">
                <div className="vyan-direction-label">RIGHT</div>
                <svg viewBox="0 0 100 100" className="vyan-direction-circle">
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#1a1f2e" strokeWidth="8" />
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#3b82f6" strokeWidth="8"
                    strokeDasharray="60 251" strokeDashoffset="63" transform="rotate(-90 50 50)" />
                </svg>
                <div className="vyan-direction-percent">24%</div>
              </div>
              <div className="vyan-direction-item">
                <div className="vyan-direction-label">BACK</div>
                <svg viewBox="0 0 100 100" className="vyan-direction-circle">
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#1a1f2e" strokeWidth="8" />
                  <circle cx="50" cy="50" r="40" fill="none" stroke="#8b5cf6" strokeWidth="8"
                    strokeDasharray="38 251" strokeDashoffset="63" transform="rotate(-90 50 50)" />
                </svg>
                <div className="vyan-direction-percent">15%</div>
              </div>
            </div>
          </div>
        </div>

        {/* Right Sidebar */}
        <div className="vyan-sidebar-right">
          {/* AI Predictions */}
          <div className="vyan-panel prediction-panel">
            <div className="vyan-panel-header">🎯 AI NEXT MOVE PREDICTION</div>
            <div className="vyan-predictions">
              <div className="vyan-pred-item">
                <span className="vyan-pred-name">Roundhouse Kick</span>
                <div className="vyan-pred-bar">
                  <div className="vyan-pred-fill" style={{width: '48%'}}></div>
                </div>
                <span className="vyan-pred-value">48%</span>
              </div>
              <div className="vyan-pred-item">
                <span className="vyan-pred-name">Back Kick</span>
                <div className="vyan-pred-bar">
                  <div className="vyan-pred-fill" style={{width: '27%'}}></div>
                </div>
                <span className="vyan-pred-value">27%</span>
              </div>
              <div className="vyan-pred-item">
                <span className="vyan-pred-name">Front Kick</span>
                <div className="vyan-pred-bar">
                  <div className="vyan-pred-fill" style={{width: '15%'}}></div>
                </div>
                <span className="vyan-pred-value">15%</span>
              </div>
              <div className="vyan-pred-item">
                <span className="vyan-pred-name">Cut Kick</span>
                <div className="vyan-pred-bar">
                  <div className="vyan-pred-fill" style={{width: '6%'}}></div>
                </div>
                <span className="vyan-pred-value">6%</span>
              </div>
              <div className="vyan-pred-item">
                <span className="vyan-pred-name">Others</span>
                <div className="vyan-pred-bar">
                  <div className="vyan-pred-fill" style={{width: '4%'}}></div>
                </div>
                <span className="vyan-pred-value">4%</span>
              </div>
            </div>
          </div>

          {/* Recommended Counter */}
          <div className="vyan-panel counter-panel">
            <div className="vyan-panel-header">🛡️ RECOMMENDED COUNTER</div>
            <div className="vyan-counter-main">
              If Roundhouse Kick → Back Kick Counter
            </div>
            <div className="vyan-confidence">Confidence: 82%</div>
            <div className="vyan-weaknesses">
              <div className="vyan-weakness-title">KEY WEAKNESSES</div>
              <div className="vyan-weakness-item">⚠️ Guard drops after 2nd roundhouse</div>
              <div className="vyan-weakness-item">⚠️ Slow recovery after missed kick</div>
              <div className="vyan-weakness-item">⚠️ Weak against left side movement</div>
              <div className="vyan-weakness-item">⚠️ Reaches boundary under pressure</div>
              <div className="vyan-weakness-item">⚠️ Fatigue visible in round 2</div>
            </div>
          </div>

          {/* Attack Heatmap */}
          <div className="vyan-panel heatmap-panel">
            <div className="vyan-panel-header">🔥 ATTACK HEATMAP</div>
            <div className="vyan-heatmap">
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#ef4444'}}></span>
                <span className="vyan-heat-name">Head</span>
                <span className="vyan-heat-value">30%</span>
              </div>
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#f59e0b'}}></span>
                <span className="vyan-heat-name">Body</span>
                <span className="vyan-heat-value">40%</span>
              </div>
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#10b981'}}></span>
                <span className="vyan-heat-name">Left Side</span>
                <span className="vyan-heat-value">45%</span>
              </div>
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#3b82f6'}}></span>
                <span className="vyan-heat-name">Right Side</span>
                <span className="vyan-heat-value">20%</span>
              </div>
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#a78bfa'}}></span>
                <span className="vyan-heat-name">Centre</span>
                <span className="vyan-heat-value">25%</span>
              </div>
              <div className="vyan-heat-item">
                <span className="vyan-heat-dot" style={{background: '#6b7280'}}></span>
                <span className="vyan-heat-name">Boundary</span>
                <span className="vyan-heat-value">35%</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Live Event Capture */}
      <div className="vyan-live-events">
        <div className="vyan-events-header">
          🔴 LIVE EVENT CAPTURE <span className="vyan-tap-info">(TAP TO RECORD)</span>
        </div>
        <div className="vyan-event-btns">
          <button className="vyan-event-btn roundhouse">⚡ ROUNDHOUSE</button>
          <button className="vyan-event-btn front">⚡ FRONT KICK</button>
          <button className="vyan-event-btn back">⚡ BACK KICK</button>
          <button className="vyan-event-btn turning">⚡ TURNING KICK</button>
          <button className="vyan-event-btn punch">👊 PUNCH</button>
          <button className="vyan-event-btn combo">🔥 COMBINATION</button>
        </div>
        <div className="vyan-action-btns">
          <button className="vyan-action-btn">🛡️ BLOCK</button>
          <button className="vyan-action-btn">💨 EVADE</button>
          <button className="vyan-action-btn">⚔️ COUNTER</button>
          <button className="vyan-action-btn">👣 MOVEMENT</button>
          <button className="vyan-action-btn">🤝 CLINCH</button>
          <button className="vyan-action-btn">❌ ERROR</button>
          <button className="vyan-action-btn">😓 FATIGUE</button>
        </div>
      </div>

      {/* Bottom Section */}
      <div className="vyan-bottom-section">
        {/* Match Momentum */}
        <div className="vyan-momentum">
          <div className="vyan-panel-title">MATCH MOMENTUM</div>
          <svg viewBox="0 0 400 100" className="vyan-momentum-graph">
            <line x1="0" y1="50" x2="400" y2="50" stroke="#2a2f3e" strokeWidth="1" strokeDasharray="5,5" />
            <polyline points="0,70 50,65 100,60 150,40 200,35 250,50 300,45 350,40 400,35" 
              fill="none" stroke="#34d399" strokeWidth="2.5" />
            <polyline points="0,30 50,35 100,40 150,60 200,65 250,50 300,55 350,60 400,65" 
              fill="none" stroke="#ef4444" strokeWidth="2.5" />
          </svg>
          <div className="vyan-momentum-legend">
            <span><span className="vyan-legend-dot green"></span> Arjun</span>
            <span><span className="vyan-legend-dot red"></span> Rahul</span>
          </div>
          <div className="vyan-time-labels">
            <span>R1 Start</span>
            <span>R1 End</span>
            <span>R2 Start</span>
            <span>Now</span>
            <span>R3</span>
          </div>
        </div>

        {/* Tactical Instruction */}
        <div className="vyan-tactical">
          <div className="vyan-panel-title">TACTICAL INSTRUCTION <span className="vyan-send-info">(SEND TO ATHLETE)</span></div>
          <div className="vyan-tactical-cards">
            <div className="vyan-tactical-card force">
              <div className="vyan-card-header">FORCE LEFT SIDE</div>
              <div className="vyan-card-body">
                → DRAW ROUNDHOUSE<br/>
                → COUNTER BACK KICK
              </div>
            </div>
            <div className="vyan-tactical-card avoid">
              <div className="vyan-card-header">AVOID</div>
              <div className="vyan-card-body">
                • Don't chase backward movement<br/>
                • Don't attack after 1st front kick<br/>
                • Avoid close range exchange
              </div>
            </div>
            <div className="vyan-tactical-card best">
              <div className="vyan-card-header">BEST COMBINATION</div>
              <div className="vyan-card-body">
                Front kick → Roundhouse<br/>
                → Back Kick
              </div>
              <div className="vyan-opportunity">
                KEY OPPORTUNITY<br/>
                Guard drops after 2nd roundhouse
              </div>
            </div>
          </div>
          <button className="vyan-send-btn">📤 SEND TO ATHLETE</button>
        </div>
      </div>

      {/* Live Stats */}
      <div className="vyan-live-stats">
        <div className="vyan-stat">
          <div className="vyan-stat-icon">⚔️</div>
          <div className="vyan-stat-value">56</div>
          <div className="vyan-stat-label">Total Attacks</div>
        </div>
        <div className="vyan-stat">
          <div className="vyan-stat-icon">✓</div>
          <div className="vyan-stat-value">24</div>
          <div className="vyan-stat-label">Successful</div>
        </div>
        <div className="vyan-stat">
          <div className="vyan-stat-icon">⭐</div>
          <div className="vyan-stat-value">6</div>
          <div className="vyan-stat-label">Scoring Actions</div>
        </div>
        <div className="vyan-stat">
          <div className="vyan-stat-icon">🎯</div>
          <div className="vyan-stat-value">10</div>
          <div className="vyan-stat-label">Counters</div>
        </div>
        <div className="vyan-stat">
          <div className="vyan-stat-icon">❌</div>
          <div className="vyan-stat-value">8</div>
          <div className="vyan-stat-label">Errors</div>
        </div>
        <div className="vyan-stat">
          <div className="vyan-stat-icon">⚠️</div>
          <div className="vyan-stat-value">3</div>
          <div className="vyan-stat-label">Warnings</div>
        </div>
      </div>

      {/* Full Report Button */}
      <div className="vyan-full-report">
        <button className="vyan-report-btn">VIEW FULL OPPONENT REPORT →</button>
      </div>
    </div>
  )
}

export default AnalysisPage
