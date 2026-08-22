import { useState, useEffect } from 'react'
import { Home, Upload, BarChart3, Settings, Menu, X } from 'lucide-react'
import './App.css'
import HomePage from './components/HomePage'
import UploadPage from './components/UploadPage'
import AnalysisPage from './components/AnalysisPage'
import ProfilePage from './components/ProfilePage'
import VisualizationsPage from './components/VisualizationsPage'

function App() {
  const [currentPage, setCurrentPage] = useState('home')
  const [uploadedVideo, setUploadedVideo] = useState(null)
  const [analysisResults, setAnalysisResults] = useState(null)
  const [currentJobId, setCurrentJobId] = useState(null)
  const [pageParams, setPageParams] = useState({})
  const [sidebarOpen, setSidebarOpen] = useState(true)

  const navigation = [
    { id: 'home', label: 'Dashboard', icon: Home },
    { id: 'upload', label: 'Upload', icon: Upload },
    { id: 'analysis', label: 'Analysis', icon: BarChart3 },
    { id: 'profile', label: 'Settings', icon: Settings },
  ]

  const handleNavigate = (page, params = {}) => {
    setCurrentPage(page)
    setPageParams(params)
  }

  const getPageTitle = () => {
    switch (currentPage) {
      case 'home': return 'Dashboard'
      case 'upload': return 'Upload Video'
      case 'analysis': return 'Analysis Results'
      case 'visualizations': return 'Visualizations'
      case 'profile': return 'Settings'
      default: return 'Dashboard'
    }
  }

  const renderPage = () => {
    switch (currentPage) {
      case 'home':
        return <HomePage onNavigate={handleNavigate} />
      case 'upload':
        return (
          <UploadPage
            onVideoUploaded={setUploadedVideo}
            onNavigate={handleNavigate}
            onAnalysisComplete={(results, jobId) => {
              setAnalysisResults(results)
              setCurrentJobId(jobId)
            }}
          />
        )
      case 'analysis':
        return (
          <AnalysisPage
            results={analysisResults}
            video={uploadedVideo}
            onNavigate={handleNavigate}
            jobId={currentJobId}
          />
        )
      case 'visualizations':
        return (
          <VisualizationsPage
            jobId={pageParams.jobId || currentJobId}
            onBack={() => handleNavigate('analysis')}
          />
        )
      case 'profile':
        return <ProfilePage />
      default:
        return <HomePage onNavigate={handleNavigate} />
    }
  }

  return (
    <div className="app-container">
      {/* Sidebar */}
      <aside className={`sidebar ${sidebarOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <div className="logo">TKD Analysis</div>
        </div>

        <nav className="sidebar-nav">
          {navigation.map((item) => {
            const Icon = item.icon
            const isActive = currentPage === item.id
            return (
              <button
                key={item.id}
                className={`nav-item ${isActive ? 'active' : ''}`}
                onClick={() => handleNavigate(item.id)}
              >
                <Icon size={20} />
                <span>{item.label}</span>
              </button>
            )
          })}
        </nav>
      </aside>

      {/* Main Content */}
      <div className="main-content">
        {/* Top Header */}
        <header className="top-header">
          <button 
            className="toggle-btn"
            onClick={() => setSidebarOpen(!sidebarOpen)}
          >
            {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
          <h1 className="page-title">{getPageTitle()}</h1>
        </header>

        {/* Main Page Content */}
        <main className="app-main">
          {renderPage()}
        </main>
      </div>
    </div>
  )
}

export default App
