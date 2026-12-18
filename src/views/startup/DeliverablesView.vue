<template>
  <main class="page">
    <div class="page-head">
      <div>
        <h1 class="page-title">📁 산출물 보관함</h1>
        <p class="page-desc">사업계획서·발표자료·커리큘럼 등 완성한 자료를 파일째 보관합니다.</p>
      </div>
      <button class="btn-primary" @click="formOpen = !formOpen">{{ formOpen ? '닫기' : '+ 산출물 추가' }}</button>
    </div>

    <form v-if="formOpen" class="form" @submit.prevent="onCreate">
      <div class="field">
        <label>제목</label>
        <input v-model="form.title" type="text" placeholder="예: 모두의 창업 오디션 스토리 사업계획서" required />
      </div>
      <div class="field-row">
        <div class="field">
          <label>분류</label>
          <select v-model="form.category">
            <option v-for="c in CATEGORIES" :key="c" :value="c">{{ c }}</option>
          </select>
        </div>
        <div class="field">
          <label>버전 (선택)</label>
          <input v-model="form.version" type="text" placeholder="예: v1, 최종" />
        </div>
        <div class="field">
          <label>날짜</label>
          <input v-model="form.date" type="date" required />
        </div>
      </div>
      <div class="field">
        <label>파일 (10MB까지)</label>
        <input type="file" @change="onFileChange" />
      </div>
      <div class="field">
        <label>메모 (선택)</label>
        <textarea v-model="form.memo" rows="3" placeholder="어디에 제출할 자료인지, 무엇이 바뀌었는지"></textarea>
      </div>
      <div class="form-actions">
        <button type="submit" class="btn-primary" :disabled="saving">{{ saving ? '저장 중...' : '저장' }}</button>
      </div>
      <p v-if="saveError" class="save-error">{{ saveError }}</p>
    </form>

    <div class="filter-row">
      <button class="filter-chip" :class="{ active: categoryFilter === '' }" @click="setFilter('')">전체</button>
      <button
        v-for="c in CATEGORIES"
        :key="c"
        class="filter-chip"
        :class="{ active: categoryFilter === c }"
        @click="setFilter(c)"
      >
        {{ c }}
      </button>
    </div>

    <div v-if="store.loading" class="state-msg">불러오는 중...</div>
    <div v-else-if="store.error" class="state-msg error">{{ store.error }}</div>
    <div v-else-if="store.items.length === 0" class="state-msg">아직 보관한 산출물이 없습니다.</div>

    <ul v-else class="item-list">
      <li v-for="item in store.items" :key="item.id" class="item-card">
        <div class="item-head">
          <span class="tag">{{ item.category }}</span>
          <span v-if="item.version" class="version">{{ item.version }}</span>
          <span class="item-date">{{ item.date }}</span>
          <button class="delete-btn" @click="onDelete(item.id)" aria-label="삭제">삭제</button>
        </div>
        <p class="item-title">{{ item.title }}</p>
        <p v-if="item.memo" class="item-memo">{{ item.memo }}</p>
        <div v-if="item.file_name" class="item-meta">
          <a :href="deliverableFileUrl(item.id)">⬇ {{ item.file_name }}</a>
          <span>{{ formatSize(item.file_size) }}</span>
        </div>
      </li>
    </ul>
  </main>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useDeliverablesStore } from '../../stores/startup/deliverables'
import { deliverableFileUrl } from '../../api/startup'

const CATEGORIES = ['사업계획서', '발표자료', '커리큘럼', '기타']
const MAX_BYTES = 10 * 1024 * 1024

const store = useDeliverablesStore()
const categoryFilter = ref('')
const formOpen = ref(false)
const saving = ref(false)
const saveError = ref('')
const file = ref(null)

const form = reactive({
  title: '',
  category: '사업계획서',
  version: '',
  date: new Date().toISOString().slice(0, 10),
  memo: '',
})

onMounted(() => {
  store.load()
})

function setFilter(category) {
  categoryFilter.value = category
  store.load(category || undefined)
}

function onFileChange(e) {
  file.value = e.target.files?.[0] || null
  if (file.value && !form.title) form.title = file.value.name.replace(/\.[^.]+$/, '')
}

function readAsBase64(f) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(String(reader.result).split(',')[1] || '')
    reader.onerror = () => reject(new Error('파일을 읽지 못했습니다'))
    reader.readAsDataURL(f)
  })
}

function formatSize(bytes) {
  if (!bytes) return ''
  if (bytes < 1024 * 1024) return `${Math.round(bytes / 1024)}KB`
  return `${(bytes / 1024 / 1024).toFixed(1)}MB`
}

async function onCreate() {
  saveError.value = ''
  if (file.value && file.value.size > MAX_BYTES) {
    saveError.value = '파일은 10MB까지 올릴 수 있습니다.'
    return
  }
  saving.value = true
  try {
    const payload = { ...form }
    if (file.value) {
      payload.file_name = file.value.name
      payload.file_type = file.value.type
      payload.file_base64 = await readAsBase64(file.value)
    }
    await store.createItem(payload)
    form.title = ''
    form.version = ''
    form.memo = ''
    file.value = null
    formOpen.value = false
    if (categoryFilter.value && categoryFilter.value !== payload.category) setFilter('')
  } catch (e) {
    saveError.value = e.message
  } finally {
    saving.value = false
  }
}

async function onDelete(id) {
  if (!confirm('이 산출물을 삭제할까요? 파일도 함께 지워집니다.')) return
  await store.deleteItem(id)
}
</script>

<style scoped>
.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  flex-wrap: wrap;
}

.btn-primary {
  background: #f59e0b;
  color: #fff;
  border: none;
  padding: 0.6rem 1.1rem;
  border-radius: 8px;
  font-weight: 700;
  font-size: 0.9rem;
  cursor: pointer;
  white-space: nowrap;
}

.btn-primary:hover {
  background: #d97706;
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: default;
}

.form {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  padding: 1.5rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin: 1.25rem 0;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  flex: 1;
}

.field-row {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.field label {
  font-size: 0.85rem;
  font-weight: 600;
  color: #374151;
}

.field input,
.field select,
.field textarea {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 0.6rem 0.75rem;
  font-size: 0.9rem;
  font-family: inherit;
  box-sizing: border-box;
  width: 100%;
}

.field input:focus,
.field select:focus,
.field textarea:focus {
  outline: none;
  border-color: #f59e0b;
}

.form-actions {
  display: flex;
}

.save-error {
  color: #b91c1c;
  font-size: 0.85rem;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1.25rem 0;
}

.filter-chip {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 20px;
  padding: 0.35rem 0.9rem;
  font-size: 0.85rem;
  color: #6b7280;
  cursor: pointer;
}

.filter-chip:hover {
  border-color: #f59e0b;
  color: #d97706;
}

.filter-chip.active {
  background: #fef3c7;
  border-color: #fde68a;
  color: #d97706;
  font-weight: 700;
}

.state-msg {
  padding: 2rem;
  text-align: center;
  color: #6b7280;
}

.state-msg.error {
  color: #b91c1c;
}

.item-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.item-card {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 1.1rem 1.3rem;
}

.item-head {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  margin-bottom: 0.5rem;
}

.version {
  font-size: 0.78rem;
  color: #6b7280;
  border: 1px solid #e5e7eb;
  border-radius: 6px;
  padding: 0.05rem 0.4rem;
}

.item-date {
  font-size: 0.78rem;
  color: #9ca3af;
}

.delete-btn {
  margin-left: auto;
  background: none;
  border: none;
  color: #9ca3af;
  font-size: 0.78rem;
  cursor: pointer;
  padding: 0.2rem 0.4rem;
}

.delete-btn:hover {
  color: #b91c1c;
}

.item-title {
  margin: 0 0 0.4rem;
  font-size: 1rem;
  font-weight: 700;
  color: #111;
}

.item-memo {
  margin: 0 0 0.6rem;
  font-size: 0.88rem;
  color: #374151;
  line-height: 1.6;
  white-space: pre-wrap;
}

.item-meta {
  display: flex;
  gap: 1rem;
  align-items: center;
  font-size: 0.82rem;
  color: #6b7280;
  flex-wrap: wrap;
}

.item-meta a {
  color: #d97706;
  font-weight: 600;
  text-decoration: underline;
  word-break: break-all;
}

@media (max-width: 640px) {
  .field-row {
    flex-direction: column;
  }
}
</style>
