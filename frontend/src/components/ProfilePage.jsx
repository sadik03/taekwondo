import { Moon, Sun, Bell, Shield, HelpCircle, Info, ChevronRight, LogOut } from 'lucide-react'
import './ProfilePage.css'

function ProfilePage({ darkMode, setDarkMode }) {
  const settings = [
    {
      category: 'Preferences',
      items: [
        {
          icon: darkMode ? Moon : Sun,
          label: 'Dark Mode',
          type: 'toggle',
          value: darkMode,
          onChange: setDarkMode,
        },
        {
          icon: Bell,
          label: 'Notifications',
          type: 'toggle',
          value: true,
        },
      ],
    },
    {
      category: 'Account',
      items: [
        {
          icon: Shield,
          label: 'Privacy & Security',
          type: 'link',
        },
        {
          icon: HelpCircle,
          label: 'Help & Support',
          type: 'link',
        },
        {
          icon: Info,
          label: 'About',
          type: 'link',
        },
      ],
    },
  ]

  const stats = [
    { label: 'Videos Analyzed', value: 127 },
    { label: 'Total Sessions', value: 45 },
    { label: 'Best Score', value: 95 },
  ]

  return (
    <div className="profile-page">
      {/* Profile Header */}
      <div className="profile-header">
        <div className="profile-avatar-large">
          <span>TK</span>
        </div>
        <h2 className="profile-name">Taekwondo Athlete</h2>
        <p className="profile-email">athlete@tkdanalysis.com</p>
      </div>

      {/* Stats */}
      <div className="profile-stats">
        {stats.map((stat, index) => (
          <div key={index} className="profile-stat">
            <div className="profile-stat-value">{stat.value}</div>
            <div className="profile-stat-label">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Settings */}
      {settings.map((section, index) => (
        <div key={index} className="settings-section">
          <h3 className="settings-category">{section.category}</h3>
          <div className="settings-list">
            {section.items.map((item, itemIndex) => {
              const Icon = item.icon
              return (
                <div key={itemIndex} className="setting-item">
                  <div className="setting-left">
                    <div className="setting-icon">
                      <Icon size={20} />
                    </div>
                    <span className="setting-label">{item.label}</span>
                  </div>
                  <div className="setting-right">
                    {item.type === 'toggle' ? (
                      <label className="toggle">
                        <input
                          type="checkbox"
                          checked={item.value}
                          onChange={(e) => item.onChange?.(e.target.checked)}
                        />
                        <span className="toggle-slider" />
                      </label>
                    ) : (
                      <ChevronRight size={20} className="setting-chevron" />
                    )}
                  </div>
                </div>
              )
            })}
          </div>
        </div>
      ))}

      {/* Logout */}
      <div className="logout-section">
        <button className="btn btn-secondary logout-btn">
          <LogOut size={20} />
          Log Out
        </button>
      </div>

      {/* Version */}
      <div className="version-info">
        <p>TKD Analysis v1.0.0</p>
        <p>© 2026 All rights reserved</p>
      </div>
    </div>
  )
}

export default ProfilePage
