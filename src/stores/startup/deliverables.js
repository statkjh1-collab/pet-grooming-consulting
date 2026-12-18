import { ref } from 'vue'
import { defineStore } from 'pinia'
import {
  fetchDeliverables,
  createDeliverable as apiCreateDeliverable,
  deleteDeliverable as apiDeleteDeliverable,
} from '../../api/startup'

export const useDeliverablesStore = defineStore('startupDeliverables', () => {
  const items = ref([])
  const loading = ref(false)
  const error = ref('')

  async function load(category) {
    loading.value = true
    error.value = ''
    try {
      items.value = await fetchDeliverables(category)
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function createItem(payload) {
    const created = await apiCreateDeliverable(payload)
    items.value.unshift(created)
    return created
  }

  async function deleteItem(id) {
    await apiDeleteDeliverable(id)
    items.value = items.value.filter((i) => i.id !== id)
  }

  return { items, loading, error, load, createItem, deleteItem }
})
