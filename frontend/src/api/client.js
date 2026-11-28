export class ApiError extends Error {
  constructor(message, status, detail) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

const baseUrl = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${baseUrl}${path}`, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new ApiError(payload.error?.message ?? "Request failed", response.status, payload.error);
  }
  return payload;
}

const jsonOptions = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  health: () => request("/api/health"),
  activeDataset: () => request("/api/datasets/active"),
  loadSample: () => request("/api/datasets/sample/load", { method: "POST" }),
  importDataset: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/api/datasets/import", { method: "POST", body: form });
  },
  generate: (body) => request("/api/schedules/generate", jsonOptions("POST", body)),
  schedule: (version) => request(`/api/schedules/${version}`),
  timetable: (version) => request(`/api/schedules/${version}/timetable`),
  conflicts: (version) => request(`/api/schedules/${version}/conflicts`),
  whatIf: (version, body) => request(`/api/schedules/${version}/what-if`, jsonOptions("POST", body)),
  repairs: (version, body) => request(`/api/schedules/${version}/repairs`, jsonOptions("POST", body)),
  applyRepair: (version, repair) => request(`/api/schedules/${version}/repairs/${repair}/apply`, { method: "POST" }),
  versions: () => request("/api/versions"),
  compare: (left, right) => request(`/api/versions/compare?left=${left}&right=${right}`),
  restore: (version) => request(`/api/versions/${version}/restore`, { method: "POST" }),
  review: (version) => request(`/api/review/${version}`),
  studentSchedule: (student, version) => request(`/api/students/${student}/schedule?version=${version}`),
  facultySchedule: (faculty, version) => request(`/api/faculty/${faculty}/schedule?version=${version}`),
};

