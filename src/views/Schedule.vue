<template>
  <div class="schedule-page">
    <h2>🗓️ 스터디 캘린더</h2>

    <div class="calendar-header">
      <button @click="changeMonth(-1)">‹</button>
      <h3>{{ currentYear }}년 {{ currentMonth + 1 }}월</h3>
      <button @click="changeMonth(1)">›</button>
    </div>

    <div class="calendar-grid">
      <div class="weekday" v-for="day in weekDays" :key="day" :class="{ weekend: day === '일' }">
        {{ day }}
      </div>
      
      <div 
        v-for="(date, index) in calendarDates" 
        :key="index"
        class="date-cell"
        :class="{ 
          'empty': !date, 
          'selected': date === selectedDate,
          'has-event': hasEvent(date),
          'today': isToday(date)
        }"
        @click="selectDate(date)"
      >
        <span v-if="date">{{ date }}</span>
        <span v-if="date && hasEvent(date)" class="dot"></span>
      </div>
    </div>

    <div class="schedule-details">
      <h4 v-if="selectedDate">
        {{ currentMonth + 1 }}월 {{ selectedDate }}일 ({{ getDayLabel(selectedDate) }}) 일정
      </h4>
      <h4 v-else>날짜를 선택해주세요.</h4>

      <div v-if="selectedDate">
        <div v-if="todaysSchedules.length === 0" class="no-schedule">
          일정이 없습니다.
        </div>

        <div 
          v-else 
          v-for="(sch, idx) in todaysSchedules" 
          :key="idx" 
          class="schedule-card"
          @click="openMap(sch.region)"
        >
          <div class="time-box">
            {{ sch.startTime }}
          </div>
          <div class="info-box">
            <div class="sch-title">{{ sch.studyTitle }}</div>
            <div class="sch-loc">
              📍 {{ sch.region || '장소 미정' }} 
              <span class="click-hint">(클릭하여 지도 보기)</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showMapModal" class="modal-overlay" @click.self="closeMap">
      <div class="modal-content">
        <h3>📍 위치 확인</h3>
        <p class="map-desc">
          <strong>'{{ targetLocation }}'</strong> 검색 결과입니다.
        </p>
        
        <iframe 
          :src="`https://m.map.kakao.com/actions/searchView?q=${encodeURIComponent(targetLocation)}`"
          width="100%" 
          height="600" 
          frameborder="0"
        ></iframe>
        
        <button class="btn-close" @click="closeMap">닫기</button>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { db } from '@/firebase/config';
import { collection, query, where, getDocs } from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

const authStore = useAuthStore();
const weekDays = ['일', '월', '화', '수', '목', '금', '토'];

// 날짜 상태 관리
const today = new Date();
const currentYear = ref(today.getFullYear());
const currentMonth = ref(today.getMonth()); // 0 ~ 11
const selectedDate = ref(today.getDate());  // 기본값: 오늘 날짜

// 데이터 상태
const allSchedules = ref([]); // 전체 일정 데이터
const showMapModal = ref(false);
const targetLocation = ref('');

// [캘린더 로직 1] 달력에 뿌릴 날짜 배열 만들기
const calendarDates = computed(() => {
  const dates = [];
  // 이번 달 1일이 무슨 요일인지 (0:일 ~ 6:토)
  const firstDay = new Date(currentYear.value, currentMonth.value, 1).getDay();
  // 이번 달 마지막 날짜 (28~31)
  const lastDate = new Date(currentYear.value, currentMonth.value + 1, 0).getDate();

  // 1일 앞의 빈 칸 채우기
  for (let i = 0; i < firstDay; i++) {
    dates.push(null);
  }
  // 1일부터 마지막 날까지 채우기
  for (let i = 1; i <= lastDate; i++) {
    dates.push(i);
  }
  return dates;
});

// [캘린더 로직 2] 선택한 날짜의 요일 구하기 (Mon, Tue...)
const getDayKey = (day) => {
  if (!day) return '';
  const dateObj = new Date(currentYear.value, currentMonth.value, day);
  const dayIndex = dateObj.getDay(); // 0(일) ~ 6(토)
  const map = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
  return map[dayIndex];
};

const getDayLabel = (day) => {
  const dateObj = new Date(currentYear.value, currentMonth.value, day);
  return weekDays[dateObj.getDay()];
};

// [데이터 로직 1] 선택된 날짜에 맞는 일정만 필터링
const todaysSchedules = computed(() => {
  if (!selectedDate.value) return [];
  
  // 1. 선택된 날짜가 무슨 요일인지 확인 (예: 'Wed')
  const targetDayKey = getDayKey(selectedDate.value);
  
  // 2. 전체 일정 중 해당 요일과 일치하는 것만 필터링 + 시간순 정렬
  return allSchedules.value
    .filter(sch => sch.day === targetDayKey)
    .sort((a, b) => a.startTime.localeCompare(b.startTime));
});

// [데이터 로직 2] 해당 날짜에 일정이 있는지 확인 (달력에 점 찍기용)
const hasEvent = (day) => {
  if (!day) return false;
  const targetDayKey = getDayKey(day);
  return allSchedules.value.some(sch => sch.day === targetDayKey);
};

const isToday = (day) => {
  const now = new Date();
  return day === now.getDate() && 
         currentMonth.value === now.getMonth() && 
         currentYear.value === now.getFullYear();
};

// [이벤트 핸들러] 월 이동
const changeMonth = (delta) => {
  let newMonth = currentMonth.value + delta;
  if (newMonth > 11) {
    currentYear.value++;
    currentMonth.value = 0;
  } else if (newMonth < 0) {
    currentYear.value--;
    currentMonth.value = 11;
  } else {
    currentMonth.value = newMonth;
  }
  selectedDate.value = null; // 달력 넘기면 선택 해제
};

const selectDate = (date) => {
  if (date) selectedDate.value = date;
};

// [지도] 맵 모달 열기
const openMap = (location) => {
  if (!location) return alert('장소 정보가 없습니다.');
  targetLocation.value = location;
  showMapModal.value = true;
};

const closeMap = () => {
  showMapModal.value = false;
};

// [초기화] 데이터 가져오기
onMounted(async () => {
  if (!authStore.isLoggedIn) return;
  
  try {
    const q = query(
      collection(db, 'studies'), 
      where('members', 'array-contains', authStore.uid)
    );
    const snapshot = await getDocs(q);
    
    const list = [];
    snapshot.forEach(doc => {
      const data = doc.data();
      if (data.schedules) {
        data.schedules.forEach(sch => {
          list.push({
            studyId: doc.id,
            studyTitle: data.title,
            region: data.region, // 장소 정보
            ...sch // day, startTime, endTime
          });
        });
      }
    });
    allSchedules.value = list;
  } catch (err) {
    console.error(err);
  }
});
</script>

<style scoped>
.schedule-page { padding: 1.5rem; max-width: 600px; margin: 0 auto; background: #f8f9fa; min-height: 100vh; }
h2 { margin-bottom: 1.5rem; color: #333; }

/* 1. 달력 헤더 */
.calendar-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; padding: 0 10px; }
.calendar-header button { border: none; background: none; font-size: 1.5rem; cursor: pointer; color: #555; }
.calendar-header h3 { margin: 0; font-size: 1.2rem; }

/* 2. 달력 그리드 */
.calendar-grid { 
  display: grid; grid-template-columns: repeat(7, 1fr); 
  background: white; border-radius: 12px; padding: 10px; 
  box-shadow: 0 2px 8px rgba(0,0,0,0.05); margin-bottom: 1.5rem;
}

.weekday { text-align: center; font-weight: bold; padding: 10px 0; color: #666; font-size: 0.9rem; }
.weekend { color: #ff6b6b; }

.date-cell { 
  height: 50px; display: flex; flex-direction: column; align-items: center; justify-content: start; 
  padding-top: 5px; cursor: pointer; border-radius: 8px; position: relative;
}
.date-cell:hover { background-color: #f1f3f5; }
.date-cell.empty { cursor: default; pointer-events: none; }
.date-cell.today { font-weight: bold; color: #007bff; }
.date-cell.selected { background-color: #007bff; color: white; }

/* 일정 점 표시 */
.dot { 
  width: 6px; height: 6px; background-color: #2ecc71; border-radius: 50%; 
  margin-top: 4px; 
}
.selected .dot { background-color: white; }

/* 3. 일정 상세 리스트 */
.schedule-details h4 { margin-bottom: 1rem; color: #555; border-bottom: 2px solid #eee; padding-bottom: 0.5rem; }

.schedule-card { 
  display: flex; background: white; border-radius: 10px; padding: 1rem; 
  margin-bottom: 0.8rem; box-shadow: 0 2px 5px rgba(0,0,0,0.03); 
  cursor: pointer; transition: transform 0.2s;
}
.schedule-card:hover { transform: translateY(-2px); box-shadow: 0 4px 10px rgba(0,0,0,0.1); }

.time-box { 
  font-weight: bold; color: #007bff; margin-right: 1rem; min-width: 60px; 
  display: flex; align-items: center; 
}
.info-box { flex: 1; }
.sch-title { font-weight: bold; font-size: 1.05rem; margin-bottom: 4px; }
.sch-loc { font-size: 0.9rem; color: #666; }
.click-hint { font-size: 0.75rem; color: #999; margin-left: 5px; }

.no-schedule { text-align: center; color: #aaa; padding: 2rem; }

/* 4. 지도 모달 */
.modal-overlay {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.5); display: flex; justify-content: center; align-items: center; z-index: 1000;
}
.modal-content {
  background: white; width: 90%; max-width: 500px; padding: 1.5rem; border-radius: 12px;
  display: flex; flex-direction: column;
}
.modal-content h3 { margin-top: 0; }
.map-desc { margin-bottom: 1rem; color: #555; }
iframe { border-radius: 8px; margin-bottom: 1rem; border: 1px solid #ddd; }
.btn-close {
  background: #333; color: white; border: none; padding: 10px; border-radius: 8px; cursor: pointer; font-size: 1rem;
}
</style>