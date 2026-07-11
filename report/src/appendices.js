const { h1, h2, body, simpleTable, caption, code, pageBreak } = require("./styles");

function appendices() {
  return [
    h1("Appendices"),

    h2("Appendix A: Selected API Endpoints"),
    body("A representative subset of the ClinIQ REST API, illustrating its organisation by domain app:"),
    simpleTable(
      ["Endpoint", "Method", "Purpose"],
      [
        ["/api/auth/login/", "POST", "Authenticate and receive access/refresh JWTs"],
        ["/api/auth/register/", "POST", "Register a new patient account"],
        ["/api/patients/mine/", "GET", "List patients managed by the authenticated user"],
        ["/api/patients/dependents/", "POST", "Add a dependent family member"],
        ["/api/clinical/self-check/", "POST", "Submit a patient self-triage check"],
        ["/api/clinical/records/<id>/prescriptions/", "POST", "Issue a prescription for a clinical record"],
        ["/api/prescriptions/", "GET", "List prescriptions (role-scoped)"],
        ["/api/appointments/", "GET / POST", "List or request appointments"],
        ["/api/doctors/<id>/slots/", "GET", "Compute a doctor's open booking slots"],
        ["/api/doctors/<id>/availability/", "GET / POST", "View or configure a doctor's weekly calendar"],
        ["/api/pharmacies/nearby/", "GET", "Locate nearby / on-duty pharmacies"],
        ["/api/payments/", "GET / POST", "List or simulate a consultation payment"],
        ["/api/notifications/push-subscribe/", "POST", "Register a Web Push subscription"],
      ],
      [3300, 1200, 4200]
    ),
    caption("Table A.1: Selected API Endpoints"),

    h2("Appendix B: Demonstration Account Credentials"),
    body("The following seeded accounts were used throughout functional validation (Section 5.2) and may be used to explore the platform during evaluation."),
    simpleTable(
      ["Role", "Email"],
      [
        ["Administrator", "admin@cliniq.test"],
        ["Doctor (calendar configured)", "doctor@cliniq.test"],
        ["Doctor (freeform booking)", "nkeng@cliniq.test"],
        ["Nurse", "nurse@cliniq.test"],
        ["Patient", "amara@cliniq.test"],
      ],
      [4350, 4350]
    ),
    caption("Table A.2: Demonstration Account Credentials"),

    h2("Appendix C: Illustrative Code Excerpt — Doctor Calendar Slot Computation"),
    body("A simplified illustration of the pure function used to compute a doctor's open appointment slots, subtracting already-booked appointments and past times from configured weekly availability windows:"),
    ...code([
      "def compute_open_slots(for_date, availability_qs, booked_datetimes):",
      "    slots = []",
      "    for window in availability_qs.filter(weekday=for_date.weekday()):",
      "        for slot_start in window.iter_slots(for_date):",
      "            if slot_start in booked_datetimes:",
      "                continue",
      "            if slot_start < timezone.now():",
      "                continue",
      "            slots.append(slot_start)",
      "    return sorted(slots)",
    ]),

    pageBreak(),
  ];
}

module.exports = { appendices };
