import { Routes, Route, Link, useLocation } from 'react-router-dom';
import { Dashboard } from './pages/Dashboard';
import { TxnDetail } from './pages/TxnDetail';
import { Review } from './pages/Review';
import { RedTeam } from './pages/RedTeam';

function NavLink({ to, children }: { to: string; children: React.ReactNode }) {
  const location = useLocation();
  const active = location.pathname === to;
  return (
    <Link
      to={to}
      className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
        active
          ? 'bg-indigo-600 text-white'
          : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800'
      }`}
    >
      {children}
    </Link>
  );
}

function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-slate-800 border-b border-slate-700/50 px-6 py-4">
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <Link to="/" className="text-xl font-bold text-slate-100">
            Fast Anti Fraud
          </Link>
          <nav className="flex items-center gap-2">
            <NavLink to="/">监控台</NavLink>
            <NavLink to="/review">复盘</NavLink>
            <NavLink to="/redteam">红队</NavLink>
          </nav>
        </div>
      </header>
      <main className="flex-1 max-w-7xl mx-auto w-full">{children}</main>
    </div>
  );
}

export default function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/txn/:id" element={<TxnDetail />} />
        <Route path="/review" element={<Review />} />
        <Route path="/redteam" element={<RedTeam />} />
      </Routes>
    </Layout>
  );
}
