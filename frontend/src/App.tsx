import {Routes,Route,Navigate,useLocation} from 'react-router-dom'
import AppLayout from './components/layout/AppLayout'
import ProtectedRoute from './components/layout/ProtectedRoute'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import {Home,Explore,ReportForm,Details,MyItems,Inbox,Notifications,Account,Admin} from './pages/SimplePages'
function RoutedExplore(){const l=useLocation();return <Explore key={l.pathname+l.search}/>}
function RoutedReport(){const l=useLocation();return <ReportForm key={l.search}/>}
function RoutedDetails(){const l=useLocation();return <Details key={l.pathname+l.search}/>}
export default function App(){return <Routes><Route path="/" element={<Landing/>}/><Route path="/login" element={<Login/>}/><Route path="/register" element={<Register/>}/><Route element={<ProtectedRoute/>}><Route element={<AppLayout/>}><Route path="/dashboard" element={<Home/>}/><Route path="/browse" element={<RoutedExplore/>}/><Route path="/search" element={<RoutedExplore/>}/><Route path="/report" element={<RoutedReport/>}/><Route path="/reports/:reportId" element={<RoutedDetails/>}/><Route path="/my-reports" element={<MyItems/>}/><Route path="/matches" element={<Navigate to="/my-reports?tab=matches" replace/>}/><Route path="/claims" element={<Navigate to="/my-reports?tab=claims" replace/>}/><Route path="/messages" element={<Inbox/>}/><Route path="/notifications" element={<Notifications/>}/><Route path="/settings" element={<Account/>}/><Route element={<ProtectedRoute adminOnly/>}><Route path="/admin" element={<Admin/>}/></Route></Route></Route><Route path="*" element={<Navigate to="/" replace/>}/></Routes>}
