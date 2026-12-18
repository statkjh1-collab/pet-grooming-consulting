<template>
  <main class="page">
    <div class="page-head">
      <div>
        <h1 class="page-title">📋 정부지원사업</h1>
        <p class="page-desc">모두의 창업을 1순위로 준비하면서 후보 사업을 비교하고 일정을 놓치지 않습니다.</p>
      </div>
    </div>

    <div class="reminder">
      📌 아직 사업자등록을 하지 않아 예비창업자 자격을 유지하는 것이 모든 지원사업의 공통 전제입니다.
      임대차 계약·사업자등록은 지원사업 선정(협약) 이후 진행하세요.
    </div>

    <div v-if="store.loading" class="state-msg">불러오는 중...</div>
    <div v-else-if="store.error" class="state-msg error">{{ store.error }}</div>

    <template v-else>
      <section v-if="nextDeadline" class="dday-widget" :class="{ ongoing: nextDeadline.ongoing }">
        <span class="dday-badge">{{ nextDeadline.days === 0 ? 'D-Day' : 'D-' + nextDeadline.days }}</span>
        <div class="dday-body">
          <strong>{{ nextDeadline.programName }}</strong>
          <span v-if="nextDeadline.ongoing">
            {{ nextDeadline.phase }} · 진행 중, {{ formatDate(nextDeadline.endDate) }} 마감
          </span>
          <span v-else>{{ nextDeadline.phase }} · {{ formatDate(nextDeadline.startDate) }} 시작</span>
          <span v-if="nextDeadline.isEstimated" class="tag estimated">추정</span>
        </div>
      </section>

      <div class="layout">
        <section class="main-col">
          <div class="filter-row">
            <button class="filter-chip" :class="{ active: statusFilter === '' }" @click="statusFilter = ''">
              전체
            </button>
            <button
              v-for="s in STATUSES"
              :key="s"
              class="filter-chip"
              :class="{ active: statusFilter === s }"
              @click="statusFilter = s"
            >
              {{ s }}
            </button>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>사업명</th>
                  <th>유형</th>
                  <th>선발규모</th>
                  <th>초기지원</th>
                  <th>최대지원</th>
                  <th>해당여부</th>
                  <th class="sortable" @click="toggleSort">적합도 {{ sortDir === 'desc' ? '▼' : '▲' }}</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="p in sortedPrograms"
                  :key="p.id"
                  class="row-link"
                  :class="{ excluded: p.status === '제외' }"
                  @click="goDetail(p.id)"
                >
                  <td>
                    <strong>{{ p.name }}</strong>
                    <span class="tag status" :class="'status-' + p.status">{{ p.status }}</span>
                  </td>
                  <td>{{ p.type }}</td>
                  <td class="wrap-cell">{{ p.selection_size }}</td>
                  <td class="wrap-cell">{{ p.initial_support }}</td>
                  <td class="wrap-cell">{{ p.max_support }}</td>
                  <td>
                    <span class="tag" :class="eligibilityClass(p.is_eligible)">{{ p.is_eligible }}</span>
                  </td>
                  <td class="stars">{{ '★'.repeat(p.fit_score) }}{{ '☆'.repeat(5 - p.fit_score) }}</td>
                </tr>
                <tr v-if="sortedPrograms.length === 0">
                  <td colspan="7" class="empty-row">해당 상태의 지원사업이 없습니다.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <aside class="side-col">
          <h2>공통 자격 체크</h2>
          <ul class="eligibility-list">
            <li v-for="check in store.eligibilityChecks" :key="check.id" class="eligibility-item">
              <label>
                <input
                  type="checkbox"
                  :checked="check.checked"
                  @change="onToggleCheck(check.id, $event.target.checked)"
                />
                <span :class="{ done: check.checked }">{{ check.label }}</span>
              </label>
            </li>
          </ul>
        </aside>
      </div>
    </template>
  </main>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useSupportProgramStore } from '../../stores/startup/supportPrograms'

const store = useSupportProgramStore()
const router = useRouter()

const STATUSES = ['관심', '지원예정', '지원함', '제외']
const statusFilter = ref('')
const sortDir = ref('desc')

onMounted(() => {
  store.loadAll()
})

const filteredPrograms = computed(() => {
  if (!statusFilter.value) return store.programs
  return store.programs.filter((p) => p.status === statusFilter.value)
})

const sortedPrograms = computed(() => {
  const list = [...filteredPrograms.value]
  list.sort((a, b) => {
    // '제외' 상태는 정렬 방향과 상관없이 항상 맨 아래
    const ex = (a.status === '제외') - (b.status === '제외')
    if (ex !== 0) return ex
    return sortDir.value === 'desc' ? b.fit_score - a.fit_score : a.fit_score - b.fit_score
  })
  return list
})

function toggleSort() {
  sortDir.value = sortDir.value === 'desc' ? 'asc' : 'desc'
}

function eligibilityClass(status) {
  if (status === '해당') return 'badge-ok'
  if (status === '비해당') return 'badge-danger'
  return 'badge-unknown'
}

function goDetail(id) {
  router.push(`/startup/support-programs/${id}`)
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('ko-KR', { month: 'long', day: 'numeric' })
}

async function onToggleCheck(id, checked) {
  await store.toggleEligibilityCheck(id, checked)
}

const nextDeadline = computed(() => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  let best = null
  for (const p of store.programs) {
    for (const s of p.schedules) {
      if (!s.alert) continue
      const start = new Date(s.start_date)
      const end = new Date(s.end_date)
      start.setHours(0, 0, 0, 0)
      end.setHours(0, 0, 0, 0)
      if (end < today) continue
      // 접수 기간 중이면 마감일을, 아직 시작 전이면 시작일을 기준으로 센다
      const ongoing = start <= today
      const target = ongoing ? end : start
      if (!best || target < best.target) {
        best = {
          target,
          startDate: start,
          endDate: end,
          ongoing,
          programName: p.name,
          phase: s.phase,
          isEstimated: s.is_estimated,
        }
      }
    }
  }
  if (!best) return null
  const days = Math.round((best.target - today) / 86400000)
  return { ...best, days }
})
</script>

<style scoped>
.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  flex-wrap: wrap;
}

.reminder {
  background: #fffbeb;
  border: 1px solid #fde68a;
  border-radius: 10px;
  padding: 0.85rem 1.1rem;
  font-size: 0.85rem;
  color: #713f12;
  line-height: 1.6;
  margin: 1.25rem 0 1.5rem;
}

.state-msg {
  padding: 2rem;
  text-align: center;
  color: #6b7280;
}

.state-msg.error {
  color: #b91c1c;
}

.dday-widget {
  display: flex;
  align-items: center;
  gap: 1rem;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 14px;
  padding: 1.1rem 1.4rem;
  margin-bottom: 1.5rem;
}

.dday-widget.ongoing .dday-badge {
  background: #dc2626;
}

tr.excluded td {
  opacity: 0.5;
}

.dday-badge {
  background: #f59e0b;
  color: #fff;
  font-weight: 800;
  font-size: 1.2rem;
  padding: 0.5rem 1rem;
  border-radius: 10px;
  white-space: nowrap;
}

.dday-body {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  font-size: 0.85rem;
  color: #6b7280;
}

.dday-body strong {
  font-size: 1rem;
  color: #111;
}

.tag.estimated {
  background: #e0e7ff;
  color: #4338ca;
  width: fit-content;
}

.layout {
  display: grid;
  grid-template-columns: 1fr 260px;
  gap: 1.5rem;
  align-items: start;
}

.filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-bottom: 1rem;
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

.table-wrap {
  overflow-x: auto;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: #fff;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.85rem;
}

thead {
  background: #fef3c7;
}

th {
  padding: 0.75rem 0.9rem;
  text-align: left;
  font-weight: 700;
  color: #92400e;
  white-space: nowrap;
}

th.sortable {
  cursor: pointer;
  user-select: none;
}

td {
  padding: 0.7rem 0.9rem;
  border-top: 1px solid #f3f4f6;
  color: #374151;
  vertical-align: top;
}

.wrap-cell {
  max-width: 220px;
  white-space: normal;
}

.row-link {
  cursor: pointer;
}

.row-link:hover {
  background: #fffbeb;
}

.row-link td:first-child {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  align-items: flex-start;
}

.stars {
  color: #f59e0b;
  white-space: nowrap;
}

.empty-row {
  text-align: center;
  color: #9ca3af;
  padding: 1.5rem;
}

.tag {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 700;
  padding: 0.15rem 0.55rem;
  border-radius: 20px;
}

.tag.status-관심 {
  background: #f3f4f6;
  color: #6b7280;
}

.tag.status-지원예정 {
  background: #fef3c7;
  color: #d97706;
}

.tag.status-지원함 {
  background: #dcfce7;
  color: #15803d;
}

.tag.status-제외 {
  background: #f3f4f6;
  color: #9ca3af;
}

.badge-ok {
  background: #dcfce7;
  color: #15803d;
}

.badge-danger {
  background: #fee2e2;
  color: #b91c1c;
}

.badge-unknown {
  background: #f3f4f6;
  color: #6b7280;
}

.side-col {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 1.25rem;
  position: sticky;
  top: 80px;
}

.side-col h2 {
  font-size: 0.9rem;
  font-weight: 700;
  margin: 0 0 0.9rem;
}

.eligibility-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
}

.eligibility-item label {
  display: flex;
  align-items: flex-start;
  gap: 0.5rem;
  font-size: 0.82rem;
  color: #374151;
  cursor: pointer;
  line-height: 1.5;
}

.eligibility-item input {
  margin-top: 0.15rem;
  width: 16px;
  height: 16px;
  accent-color: #f59e0b;
  flex-shrink: 0;
}

.eligibility-item span.done {
  text-decoration: line-through;
  color: #9ca3af;
}

@media (max-width: 768px) {
  .layout {
    grid-template-columns: 1fr;
  }

  .side-col {
    position: static;
  }
}
</style>
