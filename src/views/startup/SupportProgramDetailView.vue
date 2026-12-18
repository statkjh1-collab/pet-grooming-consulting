<template>
  <main class="page">
    <RouterLink to="/startup/support-programs" class="back-link">← 지원사업 목록으로</RouterLink>

    <div v-if="loading" class="state-msg">불러오는 중...</div>
    <div v-else-if="loadError" class="state-msg error">{{ loadError }}</div>

    <template v-else-if="program">
      <div class="page-head">
        <div>
          <h1 class="page-title">{{ program.name }}</h1>
          <p class="page-desc">{{ program.agency }}</p>
        </div>
        <div class="stars big">{{ '★'.repeat(program.fit_score) }}{{ '☆'.repeat(5 - program.fit_score) }}</div>
      </div>

      <section class="section">
        <h2>기본 정보</h2>
        <dl class="info-grid">
          <dt>유형</dt>
          <dd>{{ program.type }}</dd>
          <dt>선발 규모</dt>
          <dd>{{ program.selection_size }}</dd>
          <dt>초기 지원</dt>
          <dd>{{ program.initial_support }}</dd>
          <dt>최대 지원</dt>
          <dd>{{ program.max_support }}</dd>
          <dt>평가 방식</dt>
          <dd>{{ program.evaluation }}</dd>
          <dt>지역 유·불리</dt>
          <dd>{{ program.region_note }}</dd>
          <dt>공고 링크</dt>
          <dd>
            <a v-if="program.apply_url" :href="program.apply_url" target="_blank" rel="noopener noreferrer">{{
              program.apply_url
            }}</a>
            <span v-else>-</span>
          </dd>
        </dl>
      </section>

      <section class="section" :class="{ highlight: program.is_eligible === '확인필요' }">
        <h2>
          신청 자격
          <span class="tag" :class="eligibilityClass(program.is_eligible)">{{ program.is_eligible }}</span>
        </h2>
        <p class="desc-text">{{ program.eligibility }}</p>
      </section>

      <section class="section">
        <h2>나의 적합도 평가</h2>
        <p class="desc-text">{{ program.fit_reason }}</p>
        <p v-if="program.memo" class="desc-text memo">{{ program.memo }}</p>
      </section>

      <section class="section">
        <h2>📅 일정 타임라인</h2>
        <ul v-if="program.schedules.length" class="timeline">
          <li v-for="s in program.schedules" :key="s.id" class="timeline-item">
            <div class="timeline-dot" :class="{ alert: s.alert }"></div>
            <div class="timeline-body">
              <div class="timeline-head">
                <strong>{{ s.phase }}</strong>
                <span v-if="s.is_estimated" class="tag estimated">추정</span>
                <button
                  type="button"
                  class="tag alert-toggle"
                  :class="s.alert ? 'alert-tag' : 'alert-off'"
                  :title="s.alert ? 'D-Day 알림 끄기' : 'D-Day 알림 켜기'"
                  @click="onToggleAlert(s)"
                >
                  {{ s.alert ? '🔔 알림' : '🔕 알림 꺼짐' }}
                </button>
              </div>
              <p class="timeline-date">{{ formatDate(s.start_date) }} ~ {{ formatDate(s.end_date) }}</p>
              <p v-if="s.note" class="timeline-note">{{ s.note }}</p>
            </div>
          </li>
        </ul>
        <p v-else class="desc-text">등록된 일정이 없습니다.</p>

        <form class="schedule-form" @submit.prevent="onAddSchedule">
          <input v-model="scheduleForm.phase" type="text" placeholder="단계명 (예: 공고)" required />
          <input v-model="scheduleForm.start_date" type="date" required />
          <input v-model="scheduleForm.end_date" type="date" required />
          <label class="checkbox-field">
            <input v-model="scheduleForm.is_estimated" type="checkbox" />
            추정
          </label>
          <label class="checkbox-field">
            <input v-model="scheduleForm.alert" type="checkbox" />
            알림
          </label>
          <input v-model="scheduleForm.note" type="text" placeholder="메모" />
          <button type="submit" class="btn-secondary">일정 추가</button>
        </form>
      </section>

      <section class="section summary">
        <h2>🧭 판단 요약</h2>
        <ul class="summary-list">
          <li>
            <strong>1순위: 모두의 창업, 일반/기술트랙</strong> — 예창패가 예산 80% 삭감·선발 축소로 줄어드는 흐름이라
            모두의 창업에 집중한다. '애견매장용 AI 운영 플랫폼'으로 신청하고, 대표 명의로 낸다. 핵심이 AI 운영
            모델이라 기술트랙에 맞고 후속 사업화 자금도 로컬보다 크다.
          </li>
          <li>
            <strong>기회는 1년에 두 번일 가능성</strong> — 2026년은 1차(3/26~5/15)·2차(8/20~)로 열렸고, 1차 탈락자는
            다음 회차에 가점을 받았다. 2027년 공고가 나오면 일정·업력 기준부터 확인한다.
          </li>
          <li>
            <strong>오디션 무기</strong> — 직접 매장을 운영하며 검증하는 구조와 오픈 전에 기록한 운영 기준선 데이터.
            지역 오디션은 공개 IR이라 대표가 직접 발표할 피치를 준비한다.
          </li>
          <li>
            <strong>사업자등록 타이밍</strong> — 신청 시점엔 예비창업자(사업자등록 없음) 상태를 유지하고, 일반/기술트랙
            3라운드 진출 시 등록한다. 매장 계약·오픈(2027.10 목표)을 이 시점에 맞춘다.
          </li>
          <li>
            <strong>참고: 예비창업패키지</strong> — 우선순위에서 내림(상태 '제외'). 지원사업 간 중복수혜 제한이 있을 수
            있으니 하나를 고른다.
          </li>
        </ul>
        <p class="summary-note">
          ※ 모든 수치·일정은 2026년 기준이며 2027년 공고 시 변동 가능. 최종은 K-Startup·모두의창업 공식 공고문으로
          확인.
        </p>
      </section>

      <section class="section">
        <h2>상태·평가 수정</h2>
        <form class="edit-form" @submit.prevent="onSave">
          <div class="field">
            <label>상태</label>
            <select v-model="editForm.status">
              <option v-for="s in STATUSES" :key="s" :value="s">{{ s }}</option>
            </select>
          </div>
          <div class="field">
            <label>해당 여부</label>
            <select v-model="editForm.is_eligible">
              <option v-for="e in ELIGIBILITIES" :key="e" :value="e">{{ e }}</option>
            </select>
          </div>
          <div class="field">
            <label>적합도 (1~5)</label>
            <input v-model.number="editForm.fit_score" type="number" min="1" max="5" />
          </div>
          <div class="field">
            <label>적합도 이유</label>
            <textarea v-model="editForm.fit_reason" rows="3"></textarea>
          </div>
          <div class="field">
            <label>메모</label>
            <textarea v-model="editForm.memo" rows="3"></textarea>
          </div>
          <button type="submit" class="btn-primary">저장</button>
          <p v-if="saveError" class="save-error">{{ saveError }}</p>
        </form>
      </section>
    </template>
  </main>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useSupportProgramStore } from '../../stores/startup/supportPrograms'

const STATUSES = ['관심', '지원예정', '지원함', '제외']
const ELIGIBILITIES = ['해당', '비해당', '확인필요']

const route = useRoute()
const store = useSupportProgramStore()

const program = ref(null)
const loading = ref(true)
const loadError = ref('')
const saveError = ref('')

const editForm = reactive({ status: '', is_eligible: '', fit_score: 3, fit_reason: '', memo: '' })
const scheduleForm = reactive({ phase: '', start_date: '', end_date: '', is_estimated: false, alert: false, note: '' })

onMounted(async () => {
  try {
    program.value = await store.loadProgram(route.params.id)
    Object.assign(editForm, {
      status: program.value.status,
      is_eligible: program.value.is_eligible,
      fit_score: program.value.fit_score,
      fit_reason: program.value.fit_reason,
      memo: program.value.memo,
    })
  } catch (e) {
    loadError.value = e.message
  } finally {
    loading.value = false
  }
})

function eligibilityClass(status) {
  if (status === '해당') return 'badge-ok'
  if (status === '비해당') return 'badge-danger'
  return 'badge-unknown'
}

function formatDate(d) {
  return new Date(d).toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric' })
}

async function onSave() {
  saveError.value = ''
  try {
    const updated = await store.updateProgram(route.params.id, editForm)
    Object.assign(program.value, updated)
  } catch (e) {
    saveError.value = e.message
  }
}

async function onToggleAlert(schedule) {
  const updated = await store.updateSchedule(schedule.id, { alert: !schedule.alert })
  schedule.alert = updated.alert
}

async function onAddSchedule() {
  const created = await store.addSchedule(route.params.id, scheduleForm)
  program.value.schedules.push(created)
  program.value.schedules.sort((a, b) => new Date(a.start_date) - new Date(b.start_date))
  scheduleForm.phase = ''
  scheduleForm.start_date = ''
  scheduleForm.end_date = ''
  scheduleForm.is_estimated = false
  scheduleForm.alert = false
  scheduleForm.note = ''
}
</script>

<style scoped>
.alert-toggle {
  border: none;
  cursor: pointer;
  font: inherit;
}

.tag.alert-off {
  background: #f3f4f6;
  color: #9ca3af;
}

.summary-list {
  margin: 0;
  padding-left: 1.2rem;
  line-height: 1.7;
  font-size: 0.9rem;
  color: #374151;
}

.summary-list li + li {
  margin-top: 0.5rem;
}

.summary-note {
  margin-top: 0.85rem;
  font-size: 0.8rem;
  color: #6b7280;
}

.back-link {
  display: inline-block;
  color: #6b7280;
  font-size: 0.85rem;
  margin-bottom: 1rem;
}

.back-link:hover {
  color: #d97706;
}

.page-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  flex-wrap: wrap;
}

.stars {
  color: #f59e0b;
}

.stars.big {
  font-size: 1.3rem;
}

.state-msg {
  padding: 2rem;
  text-align: center;
  color: #6b7280;
}

.state-msg.error {
  color: #b91c1c;
}

.section.highlight {
  border-color: #fecaca;
  background: #fef2f2;
}

.section h2 {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.tag {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 700;
  padding: 0.15rem 0.55rem;
  border-radius: 20px;
}

.tag.estimated {
  background: #e0e7ff;
  color: #4338ca;
}

.tag.alert-tag {
  background: #fef3c7;
  color: #d97706;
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

.info-grid {
  display: grid;
  grid-template-columns: 140px 1fr;
  row-gap: 0.7rem;
  column-gap: 1rem;
  margin: 0;
}

.info-grid dt {
  font-size: 0.85rem;
  color: #9ca3af;
  font-weight: 600;
}

.info-grid dd {
  margin: 0;
  font-size: 0.9rem;
  color: #111;
  line-height: 1.6;
}

.info-grid dd a {
  color: #d97706;
  text-decoration: underline;
  word-break: break-all;
}

.desc-text {
  color: #374151;
  line-height: 1.7;
  margin: 0;
  white-space: pre-wrap;
}

.desc-text.memo {
  margin-top: 0.6rem;
  color: #6b7280;
  font-size: 0.85rem;
}

.timeline {
  list-style: none;
  margin: 0 0 1.5rem;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.timeline-item {
  display: flex;
  gap: 0.75rem;
}

.timeline-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #d1d5db;
  margin-top: 0.35rem;
  flex-shrink: 0;
}

.timeline-dot.alert {
  background: #f59e0b;
}

.timeline-body {
  flex: 1;
}

.timeline-head {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.timeline-date {
  margin: 0.2rem 0 0;
  font-size: 0.85rem;
  color: #6b7280;
}

.timeline-note {
  margin: 0.2rem 0 0;
  font-size: 0.8rem;
  color: #9ca3af;
}

.schedule-form {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  align-items: center;
  border-top: 1px solid #f3f4f6;
  padding-top: 1.25rem;
}

.schedule-form input[type='text'] {
  flex: 1;
  min-width: 140px;
}

.schedule-form input,
.schedule-form select {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 0.5rem 0.7rem;
  font-size: 0.85rem;
}

.checkbox-field {
  display: flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.85rem;
  color: #374151;
  white-space: nowrap;
}

.edit-form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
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

.btn-primary,
.btn-secondary {
  border: none;
  padding: 0.6rem 1.1rem;
  border-radius: 8px;
  font-weight: 700;
  font-size: 0.85rem;
  cursor: pointer;
  white-space: nowrap;
}

.btn-primary {
  background: #f59e0b;
  color: #fff;
  align-self: flex-start;
}

.btn-primary:hover {
  background: #d97706;
}

.btn-secondary {
  background: #fef3c7;
  color: #92400e;
}

.btn-secondary:hover {
  background: #fde68a;
}

.save-error {
  color: #b91c1c;
  font-size: 0.85rem;
}
</style>
