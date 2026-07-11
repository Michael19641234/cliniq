import apiClient from "./client";

export const authApi = {
  login: (email, password) => apiClient.post("/auth/login/", { email, password }),
  registerPatient: (data) => apiClient.post("/auth/register/", data),
};

export const patientsApi = {
  list: () => apiClient.get("/patients/"),
  get: (id) => apiClient.get(`/patients/${id}/`),
  create: (data) => apiClient.post("/patients/", data),
  update: (id, data) => apiClient.put(`/patients/${id}/`, data),
  remove: (id) => apiClient.delete(`/patients/${id}/`),
  history: (id) => apiClient.get(`/patients/${id}/records/`),
  mine: () => apiClient.get("/patients/mine/"),
  addDependent: (data) => apiClient.post("/patients/dependents/", data),
  downloadBooklet: (id) => apiClient.get(`/patients/${id}/booklet/`, { responseType: "blob" }),
};

export const clinicalApi = {
  createRecord: (data) => apiClient.post("/clinical/records/", data),
  getRecord: (id) => apiClient.get(`/clinical/records/${id}/`),
  patchAudit: (auditId, data) => apiClient.patch(`/audit/${auditId}/`, data),
  listAuditLogs: () => apiClient.get("/audit/"),
  issuePrescription: (recordId, data) => apiClient.post(`/clinical/records/${recordId}/prescriptions/`, data),
  listPrescriptions: () => apiClient.get("/prescriptions/"),
  analytics: () => apiClient.get("/clinical/analytics/"),
};

export const notificationsApi = {
  list: () => apiClient.get("/notifications/"),
  markRead: (id) => apiClient.patch(`/notifications/${id}/`, { is_read: true }),
};

export const fhirApi = {
  patient: (id) => apiClient.get(`/fhir/Patient/${id}/`),
  observations: (id) => apiClient.get(`/fhir/Patient/${id}/Observation/`),
  condition: (id) => apiClient.get(`/fhir/Patient/${id}/Condition/`),
};

export const staffApi = {
  list: () => apiClient.get("/accounts/staff/"),
  create: (data) => apiClient.post("/accounts/staff/", data),
};

export const doctorsApi = {
  list: () => apiClient.get("/accounts/doctors/"),
};

export const appointmentsApi = {
  list: () => apiClient.get("/appointments/"),
  create: (data) => apiClient.post("/appointments/", data),
  updateStatus: (id, status) => apiClient.patch(`/appointments/${id}/`, { status }),
  listMessages: (appointmentId) => apiClient.get(`/appointments/${appointmentId}/messages/`),
  sendMessage: (appointmentId, body) => apiClient.post(`/appointments/${appointmentId}/messages/`, { body }),
  listAvailability: (doctorId) => apiClient.get(`/doctors/${doctorId}/availability/`),
  addAvailability: (doctorId, data) => apiClient.post(`/doctors/${doctorId}/availability/`, data),
  removeAvailability: (id) => apiClient.delete(`/availability/${id}/`),
  slots: (doctorId, date) => apiClient.get(`/doctors/${doctorId}/slots/`, { params: { date } }),
  notifyVideoCallStart: (id) => apiClient.post(`/appointments/${id}/video-call/`),
};

export const pharmaciesApi = {
  nearby: (params) => apiClient.get("/pharmacies/nearby/", { params }),
};

export const paymentsApi = {
  create: (data) => apiClient.post("/payments/", data),
  list: () => apiClient.get("/payments/"),
};
