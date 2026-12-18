// 로컬 개발: Vite 프록시가 /api를 8000번 포트로 넘겨줌.
// 배포: VITE_API_BASE_URL(Vercel 환경변수)이 Render 백엔드 주소를 가리킴.
const BASE = `${import.meta.env.VITE_API_BASE_URL ?? ''}/api`

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) {
    const body = await res.text()
    throw new Error(`API 요청 실패 (${res.status}): ${body}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export function fetchChecklist() {
  return request('/checklist')
}

export function updateChecklistItem(itemId, payload) {
  return request(`/checklist/items/${itemId}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function fetchProperties(status) {
  const qs = status ? `?status=${encodeURIComponent(status)}` : ''
  return request(`/properties${qs}`)
}

export function fetchPropertySummary() {
  return request('/properties/summary')
}

export function fetchProperty(id) {
  return request(`/properties/${id}`)
}

export function createProperty(payload) {
  return request('/properties', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateProperty(id, payload) {
  return request(`/properties/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteProperty(id) {
  return request(`/properties/${id}`, { method: 'DELETE' })
}

export function addPriceHistory(propertyId, payload) {
  return request(`/properties/${propertyId}/price-history`, {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function fetchPois(relation) {
  const qs = relation ? `?relation=${encodeURIComponent(relation)}` : ''
  return request(`/pois${qs}`)
}

export function fetchMarketLatest() {
  return request('/market/latest')
}

export function fetchMarketTrend() {
  return request('/market/trend')
}

export function fetchMarketChanges() {
  return request('/market/changes')
}

export function fetchEvidence(type) {
  const qs = type ? `?type=${encodeURIComponent(type)}` : ''
  return request(`/evidence${qs}`)
}

export function createEvidence(payload) {
  return request('/evidence', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateEvidence(id, payload) {
  return request(`/evidence/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteEvidence(id) {
  return request(`/evidence/${id}`, { method: 'DELETE' })
}

export function fetchSupportPrograms(status) {
  const qs = status ? `?status=${encodeURIComponent(status)}` : ''
  return request(`/support-programs${qs}`)
}

export function fetchSupportProgram(id) {
  return request(`/support-programs/${id}`)
}

export function createSupportProgram(payload) {
  return request('/support-programs', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateSupportProgram(id, payload) {
  return request(`/support-programs/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteSupportProgram(id) {
  return request(`/support-programs/${id}`, { method: 'DELETE' })
}

export function addProgramSchedule(programId, payload) {
  return request(`/support-programs/${programId}/schedules`, {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function updateProgramSchedule(scheduleId, payload) {
  return request(`/support-programs/schedules/${scheduleId}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function deleteProgramSchedule(scheduleId) {
  return request(`/support-programs/schedules/${scheduleId}`, { method: 'DELETE' })
}

export function fetchEligibilityChecks() {
  return request('/eligibility-checks')
}

export function updateEligibilityCheck(id, payload) {
  return request(`/eligibility-checks/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(payload),
  })
}

export function fetchDeliverables(category) {
  const qs = category ? `?category=${encodeURIComponent(category)}` : ''
  return request(`/deliverables${qs}`)
}

export function createDeliverable(payload) {
  return request('/deliverables', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function deleteDeliverable(id) {
  return request(`/deliverables/${id}`, { method: 'DELETE' })
}

export function deliverableFileUrl(id) {
  return `${BASE}/deliverables/${id}/file`
}
