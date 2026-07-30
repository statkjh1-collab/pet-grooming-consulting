import { ref } from 'vue'
import { defineStore } from 'pinia'
import {
  fetchSupportPrograms,
  fetchSupportProgram,
  createSupportProgram as apiCreateProgram,
  updateSupportProgram as apiUpdateProgram,
  deleteSupportProgram as apiDeleteProgram,
  addProgramSchedule as apiAddSchedule,
  updateProgramSchedule as apiUpdateSchedule,
  deleteProgramSchedule as apiDeleteSchedule,
  fetchEligibilityChecks,
  updateEligibilityCheck as apiUpdateEligibilityCheck,
} from '../../api/startup'

export const useSupportProgramStore = defineStore('startupSupportPrograms', () => {
  const programs = ref([])
  const eligibilityChecks = ref([])
  const loading = ref(false)
  const error = ref('')

  async function loadAll() {
    loading.value = true
    error.value = ''
    try {
      const [programList, checks] = await Promise.all([fetchSupportPrograms(), fetchEligibilityChecks()])
      programs.value = programList
      eligibilityChecks.value = checks
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function loadProgram(id) {
    return fetchSupportProgram(id)
  }

  async function createProgram(payload) {
    const created = await apiCreateProgram(payload)
    programs.value.unshift(created)
    return created
  }

  async function updateProgram(id, payload) {
    const updated = await apiUpdateProgram(id, payload)
    const idx = programs.value.findIndex((p) => p.id === id)
    if (idx !== -1) programs.value[idx] = { ...programs.value[idx], ...updated }
    return updated
  }

  async function deleteProgram(id) {
    await apiDeleteProgram(id)
    programs.value = programs.value.filter((p) => p.id !== id)
  }

  async function addSchedule(programId, payload) {
    return apiAddSchedule(programId, payload)
  }

  async function updateSchedule(scheduleId, payload) {
    return apiUpdateSchedule(scheduleId, payload)
  }

  async function deleteSchedule(scheduleId) {
    return apiDeleteSchedule(scheduleId)
  }

  async function toggleEligibilityCheck(id, checked) {
    const updated = await apiUpdateEligibilityCheck(id, { checked })
    const idx = eligibilityChecks.value.findIndex((c) => c.id === id)
    if (idx !== -1) eligibilityChecks.value[idx] = updated
  }

  return {
    programs,
    eligibilityChecks,
    loading,
    error,
    loadAll,
    loadProgram,
    createProgram,
    updateProgram,
    deleteProgram,
    addSchedule,
    updateSchedule,
    deleteSchedule,
    toggleEligibilityCheck,
  }
})
