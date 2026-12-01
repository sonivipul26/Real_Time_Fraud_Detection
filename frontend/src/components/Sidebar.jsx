import { NavLink } from 'react-router-dom'
import { 
  MdDashboard, 
  MdSecurity, 
  MdHistory, 
  MdShield 
} from 'react-icons/md'

function Sidebar() {
  return (
    <aside className="sidebar">

      {/* Logo */}
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <div className="logo-icon">
            <MdShield />
          </div>
          <div>
            <h1>FraudGuard</h1>
            <p>Real-Time Detection</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="sidebar-nav">
        <NavLink 
          to="/" 
          end
          className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
        >
          <MdDashboard className="nav-icon" />
          Dashboard
        </NavLink>

        <NavLink 
          to="/predict" 
          className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
        >
          <MdSecurity className="nav-icon" />
          Predict
        </NavLink>

        <NavLink 
          to="/history" 
          className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}
        >
          <MdHistory className="nav-icon" />
          History
        </NavLink>
      </nav>

      {/* Footer */}
      <div className="sidebar-footer">
        <div className="sidebar-status">
          <span className="status-dot"></span>
          <span>XGBoost Model Active</span>
        </div>
      </div>

    </aside>
  )
}

export default Sidebar
