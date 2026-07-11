import { Navigate, Route, Routes } from "react-router-dom";

import Layout from "./components/Layout.jsx";
import ProtectedRoute from "./components/ProtectedRoute.jsx";
import { useAuth } from "./contexts/AuthContext.jsx";
import AppointmentDetail from "./pages/AppointmentDetail.jsx";
import AuditLog from "./pages/AuditLog.jsx";
import BookAppointment from "./pages/BookAppointment.jsx";
import ConsultationResult from "./pages/ConsultationResult.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import DoctorAppointments from "./pages/DoctorAppointments.jsx";
import DoctorAvailabilityManager from "./pages/DoctorAvailabilityManager.jsx";
import Family from "./pages/Family.jsx";
import Login from "./pages/Login.jsx";
import MyAppointments from "./pages/MyAppointments.jsx";
import MyPrescriptions from "./pages/MyPrescriptions.jsx";
import NewConsultation from "./pages/NewConsultation.jsx";
import PatientDetail from "./pages/PatientDetail.jsx";
import PatientList from "./pages/PatientList.jsx";
import PatientRegister from "./pages/PatientRegister.jsx";
import PatientSelfCheck from "./pages/PatientSelfCheck.jsx";
import PatientSelfCheckResult from "./pages/PatientSelfCheckResult.jsx";
import PharmacyFinder from "./pages/PharmacyFinder.jsx";
import StaffManagement from "./pages/StaffManagement.jsx";

function RoleHome() {
  const { role } = useAuth();
  if (role === "PATIENT") return <Navigate to="/self-check" replace />;
  return <Dashboard />;
}

function AppointmentsHome() {
  const { role } = useAuth();
  return role === "PATIENT" ? <MyAppointments /> : <DoctorAppointments />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<PatientRegister />} />

      <Route element={<ProtectedRoute />}>
        <Route element={<Layout />}>
          <Route index element={<RoleHome />} />

          <Route element={<ProtectedRoute allowedRoles={["DOCTOR", "NURSE", "ADMIN"]} />}>
            <Route path="/patients" element={<PatientList />} />
            <Route path="/patients/:patientId" element={<PatientDetail />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["DOCTOR", "ADMIN"]} />}>
            <Route path="/patients/:patientId/new-consultation" element={<NewConsultation />} />
            <Route path="/consultations/:recordId" element={<ConsultationResult />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["ADMIN"]} />}>
            <Route path="/audit" element={<AuditLog />} />
            <Route path="/admin/staff" element={<StaffManagement />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["PATIENT"]} />}>
            <Route path="/self-check" element={<PatientSelfCheck />} />
            <Route path="/self-check/:recordId" element={<PatientSelfCheckResult />} />
            <Route path="/book-appointment" element={<BookAppointment />} />
            <Route path="/pharmacies" element={<PharmacyFinder />} />
            <Route path="/family" element={<Family />} />
            <Route path="/prescriptions" element={<MyPrescriptions />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["DOCTOR"]} />}>
            <Route path="/availability" element={<DoctorAvailabilityManager />} />
          </Route>

          <Route element={<ProtectedRoute allowedRoles={["PATIENT", "DOCTOR", "ADMIN"]} />}>
            <Route path="/appointments" element={<AppointmentsHome />} />
            <Route path="/appointments/:appointmentId" element={<AppointmentDetail />} />
          </Route>
        </Route>
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
