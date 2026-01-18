<template>
  <div class="create-study-page">
    <div class="form-container">
      <h1>스터디 그룹 생성하기</h1>
      <p class="subtitle">
        상세한 정보를 입력할수록<br>
        <strong>매칭 확률</strong>이 올라갑니다!
      </p>

      <form @submit.prevent="handleCreateStudy">
        
        <div class="section-title">기본 정보</div>
        
        <div class="form-group">
          <label for="title">스터디 이름 <span class="required">(필수)</span></label>
          <input type="text" id="title" v-model="title" placeholder="예: 백준 골드 달성 스터디" required />
        </div>

        <div class="form-row">
          <div class="form-group half">
            <label for="category">카테고리 <span class="required">(필수)</span></label>
            <select id="category" v-model="category" required>
              <option value="" disabled>선택하세요</option>
              <option value="major">전공 심화</option>
              <option value="liberal-arts">교양/인문</option>
              <option value="certificate">자격증</option>
              <option value="language">어학</option>
              <option value="coding">코딩/프로젝트</option>
              <option value="job">취업/면접</option>
              <option value="etc">기타</option>
            </select>
          </div>
          <div class="form-group half">
            <label for="type">진행 방식 <span class="required">(필수)</span></label>
            <select id="type" v-model="type" required>
              <option value="offline">오프라인</option>
              <option value="online">온라인</option>
              <option value="hybrid">혼합</option>
            </select>
          </div>
        </div>

        <div class="section-title">일정 관리 (필수)</div>

        <div class="form-group">
          <label>진행 기간 <span class="required">(YYYY/MM/DD)</span></label>
          <div class="date-range-box">
            <input type="date" v-model="startDate" required />
            <span class="tilde">~</span>
            <input type="date" v-model="endDate" required />
          </div>
        </div>

        <div class="form-group">
          <label>매주 진행 요일 및 시간</label>
          <div class="schedule-adder">
            <select v-model="tempDay" class="day-select">
              <option value="Mon">월</option>
              <option value="Tue">화</option>
              <option value="Wed">수</option>
              <option value="Thu">목</option>
              <option value="Fri">금</option>
              <option value="Sat">토</option>
              <option value="Sun">일</option>
            </select>
            <input type="time" v-model="tempStartTime" class="time-input" />
            <span class="tilde">~</span>
            <input type="time" v-model="tempEndTime" class="time-input" />
            <button type="button" class="btn-add-schedule" @click="addSchedule">추가</button>
          </div>
          
          <div class="schedule-list" v-if="schedules.length > 0">
            <div v-for="(sch, index) in schedules" :key="index" class="schedule-item">
              <span class="sch-day">{{ dayMap[sch.day] }}요일</span>
              <span class="sch-time">{{ sch.startTime }} ~ {{ sch.endTime }}</span>
              <button type="button" class="btn-remove-sch" @click="removeSchedule(index)">×</button>
            </div>
          </div>
          <div v-else class="empty-schedule-text">
            * 최소 1개 이상의 일정을 추가해주세요.
          </div>
        </div>

        <div class="section-title">매칭 설정</div>

        <div class="form-group">
          <label>지역 선택 (시/도, 시/군/구) <span class="required">(필수)</span></label>
          <div class="region-filter-box">
            <select v-model="selectedSido" @change="handleSidoChange" class="filter-select">
              <option value="" disabled>시/도 선택</option>
              <option v-for="sido in Object.keys(areaData)" :key="sido" :value="sido">
                {{ sido }}
              </option>
            </select>
            
            <select v-model="selectedSigugun" class="filter-select" :disabled="!selectedSido">
              <option value="" disabled>시/군/구 선택</option>
              <option v-for="gu in currentSigugunList" :key="gu" :value="gu">
                {{ gu }}
              </option>
            </select>
          </div>
        </div>

        <div class="form-group">
          <label for="detailAddress">상세 장소 <span class="required">(필수)</span></label>
          <input 
            type="text" 
            id="detailAddress" 
            v-model="detailAddress" 
            placeholder="나머지 상세 주소를 입력하세요 (예: 강남역 10번출구)" 
            required 
          />
        </div>

        <div class="form-group">
          <label>검색 태그 (엔터로 추가) <span class="required">(필수)</span></label>
          <div class="tag-input-container">
            <input type="text" v-model="tagInput" @keydown.enter.prevent="addTag" placeholder="예: #파이썬 #토익" />
            <button type="button" class="btn-add-tag" @click="addTag">추가</button>
          </div>
          <div class="tags-list">
            <span v-for="(tag, index) in tags" :key="index" class="tag-badge">
              #{{ tag }}
              <button type="button" class="btn-remove-tag" @click="removeTag(index)">×</button>
            </span>
          </div>
        </div>

        <div class="section-title">상세 설명</div>
        
        <div class="form-group">
          <label for="maxMember">최대 모집 인원</label>
          <input type="number" id="maxMember" v-model="maxMember" min="2" max="20" required />
        </div>

        <div class="form-group">
          <label for="description">스터디 소개</label>
          <textarea id="description" v-model="description" rows="5" placeholder="스터디 목표, 규칙 등을 적어주세요." required></textarea>
        </div>

        <div v-if="error" class="error-message">{{ error }}</div>

        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? '생성 중...' : '스터디 생성하기' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { collection, addDoc, Timestamp } from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

// --- 상태 변수 ---
const title = ref('');
const category = ref('');
const type = ref('offline');
const description = ref('');
const maxMember = ref(4);

// 일정 관련 변수
const startDate = ref('');
const endDate = ref('');
const schedules = ref([]);

// 일정 추가용 임시 변수
const tempDay = ref('Mon');
const tempStartTime = ref('');
const tempEndTime = ref('');

// 요일 한글 변환 맵
const dayMap = {
  Mon: '월', Tue: '화', Wed: '수', Thu: '목', Fri: '금', Sat: '토', Sun: '일'
};

const tagInput = ref('');
const tags = ref([]);
const loading = ref(false);
const error = ref(null);

const router = useRouter();
const authStore = useAuthStore();

// --- 🔥 [수정] 지역 필터 관련 변수 ---
const selectedSido = ref('');
const selectedSigugun = ref('');
const detailAddress = ref(''); // 상세 주소는 별도 관리

// 행정구역 데이터 (시/도 -> 시/군/구)
const areaData = {
  '서울': ['강남구', '강동구', '강북구', '강서구', '관악구', '광진구', '구로구', '금천구', '노원구', '도봉구', '동대문구', '동작구', '마포구', '서대문구', '서초구', '성동구', '성북구', '송파구', '양천구', '영등포구', '용산구', '은평구', '종로구', '중구', '중랑구'],
  '경기': ['수원시', '고양시', '용인시', '성남시', '부천시', '화성시', '안산시', '남양주시', '안양시', '평택시', '시흥시', '파주시', '의정부시', '김포시', '광주시', '광명시', '군포시', '하남시', '오산시', '양주시', '이천시', '구리시', '안성시', '포천시', '의왕시', '여주시', '양평군', '동두천시', '과천시', '가평군', '연천군'],
  '인천': ['중구', '동구', '미추홀구', '연수구', '남동구', '부평구', '계양구', '서구', '강화군', '옹진군'],
  '부산': ['중구', '서구', '동구', '영도구', '부산진구', '동래구', '남구', '북구', '해운대구', '사하구', '금정구', '강서구', '연제구', '수영구', '사상구', '기장군'],
  '대구': ['중구', '동구', '서구', '남구', '북구', '수성구', '달서구', '달성군'],
  '광주': ['동구', '서구', '남구', '북구', '광산구'],
  '대전': ['동구', '중구', '서구', '유성구', '대덕구'],
  '울산': ['중구', '남구', '동구', '북구', '울주군'],
  '세종': ['세종시'],
  '강원': ['춘천시', '원주시', '강릉시', '동해시', '태백시', '속초시', '삼척시'],
  '충북': ['청주시', '충주시', '제천시'],
  '충남': ['천안시', '공주시', '보령시', '아산시', '서산시', '논산시', '계룡시', '당진시'],
  '전북': ['전주시', '군산시', '익산시', '정읍시', '남원시', '김제시'],
  '전남': ['목포시', '여수시', '순천시', '나주시', '광양시'],
  '경북': ['포항시', '경주시', '김천시', '안동시', '구미시', '영주시', '영천시', '상주시', '문경시', '경산시'],
  '경남': ['창원시', '진주시', '통영시', '사천시', '김해시', '밀양시', '거제시', '양산시'],
  '제주': ['제주시', '서귀포시']
};

const currentSigugunList = computed(() => {
  if (!selectedSido.value) return [];
  return areaData[selectedSido.value] || [];
});

const handleSidoChange = () => {
  selectedSigugun.value = ''; // 시/도 변경 시 초기화
};

// --- 함수: 태그 관리 ---
const addTag = () => {
  const val = tagInput.value.trim();
  if (val && !tags.value.includes(val)) {
    tags.value.push(val.replace(/^#/, ''));
    tagInput.value = '';
  }
};
const removeTag = (index) => tags.value.splice(index, 1);

// --- 함수: 일정 관리 ---
const addSchedule = () => {
  if (!tempStartTime.value || !tempEndTime.value) {
    alert("시작 시간과 종료 시간을 모두 입력해주세요.");
    return;
  }
  if (tempStartTime.value >= tempEndTime.value) {
    alert("종료 시간은 시작 시간보다 늦어야 합니다.");
    return;
  }
  
  schedules.value.push({
    day: tempDay.value,
    startTime: tempStartTime.value,
    endTime: tempEndTime.value
  });
  
  tempStartTime.value = '';
  tempEndTime.value = '';
};

const removeSchedule = (index) => {
  schedules.value.splice(index, 1);
};

// --- 생성 핸들러 ---
const handleCreateStudy = async () => {
  error.value = null;
  loading.value = true;

  if (!authStore.isLoggedIn) {
    alert('로그인이 필요합니다.');
    router.push('/login'); return;
  }

  // 유효성 검사
  if (!selectedSido.value || !selectedSigugun.value) {
    error.value = '지역(시/도, 시/군/구)을 선택해주세요.';
    loading.value = false; return;
  }
  if (!detailAddress.value.trim()) {
    error.value = '상세 장소를 입력해주세요.';
    loading.value = false; return;
  }
  if (tags.value.length === 0) {
    error.value = '태그를 최소 1개 이상 입력해주세요.';
    loading.value = false; return;
  }
  if (schedules.value.length === 0) {
    error.value = '일정을 최소 1개 이상 추가해주세요.';
    loading.value = false; return;
  }
  if (!startDate.value || !endDate.value) {
    error.value = '진행 기간을 설정해주세요.';
    loading.value = false; return;
  }
  if (startDate.value > endDate.value) {
    error.value = '종료일은 시작일보다 늦어야 합니다.';
    loading.value = false; return;
  }
  
  try {
    // 🔥 [핵심] 저장 시에만 하나로 합침
    const fullRegionString = `${selectedSido.value} ${selectedSigugun.value} ${detailAddress.value}`;

    const newStudy = {
      title: title.value,
      category: category.value,
      type: type.value,
      region: fullRegionString, // DB에는 합쳐서 저장
      tags: tags.value,
      description: description.value,
      maxMember: parseInt(maxMember.value),
      
      startDate: startDate.value,
      endDate: endDate.value,
      schedules: schedules.value,
      meetingDays: schedules.value.map(s => s.day),

      authorId: authStore.uid,
      authorName: authStore.user?.displayName || '익명',
      createdAt: Timestamp.fromDate(new Date()),
      currentMember: 1,
      members: [authStore.uid],
      status: 'recruiting',
      views: 0, likes: 0, commentCount: 0
    };

    await addDoc(collection(db, 'studies'), newStudy);
    
    router.push({ name: 'StudyList' }); 

  } catch (err) {
    console.error('생성 실패:', err);
    error.value = '생성 중 오류 발생: ' + err.message;
    loading.value = false;
  }
};
</script>

<style scoped>
/* 기존 스타일 유지 */
.create-study-page {
  display: flex; justify-content: center; padding: 3rem 1rem;
  background-color: #f4f7f6; min-height: calc(100vh - 64px);
}
.form-container {
  background-color: white; padding: 2.5rem; border-radius: 12px;
  width: 100%; max-width: 650px; border: 1px solid #e0e0e0;
}

h1 { text-align: center; margin-bottom: 0.5rem; color: #333; }
h2 { text-align: center; margin-bottom: 0.5rem; color: #333; }
.subtitle { text-align: center; color: #666; margin-bottom: 2rem; font-size: 0.95rem; }
.section-title {
  font-size: 1.1rem; font-weight: 700; color: #333;
  margin-top: 2rem; margin-bottom: 1rem; padding-bottom: 0.5rem; border-bottom: 2px solid #f1f1f1;
}
.form-group { margin-bottom: 1.2rem; }
.form-row { display: flex; gap: 1rem; }
.form-group.half { flex: 1; }
label { display: block; margin-bottom: 0.5rem; font-weight: 600; font-size: 0.95rem; color: #444; }
.required { color: #e74c3c; font-size: 0.8rem; margin-left: 4px; }
input, select, textarea {
  width: 100%; padding: 0.75rem; border: 1px solid #ddd;
  border-radius: 8px; font-size: 1rem; box-sizing: border-box; font-family: inherit;
}

/* 🔥 [추가된 스타일] 지역 필터 박스 */
.region-filter-box {
  display: flex; gap: 0.5rem; margin-bottom: 0.6rem;
}
.filter-select {
  flex: 1; /* 너비를 균등하게 가져감 */
  background-color: #fcfcfc;
}
/* 🔥 [추가 끝] */

.date-range-box { display: flex; align-items: center; gap: 0.5rem; }
.tilde { font-weight: bold; color: #888; }

.schedule-adder { display: flex; gap: 0.5rem; align-items: center; margin-bottom: 0.8rem; }
.day-select { width: 80px; }
.time-input { flex: 1; }
.btn-add-schedule {
  background-color: #2ecc71; color: white; border: none; padding: 0 1rem;
  border-radius: 8px; cursor: pointer; white-space: nowrap; font-weight: 600;
  height: 42px;
}

.schedule-list { display: flex; flex-direction: column; gap: 0.5rem; }
.schedule-item {
  background-color: #f8f9fa; border: 1px solid #e9ecef; padding: 0.6rem 1rem;
  border-radius: 8px; display: flex; justify-content: space-between; align-items: center;
}
.sch-day { font-weight: 700; color: #333; width: 50px; }
.sch-time { color: #555; font-family: monospace; }
.btn-remove-sch {
  background: none; border: none; color: #e74c3c; font-size: 1.2rem; cursor: pointer;
}
.empty-schedule-text { font-size: 0.85rem; color: #e74c3c; }

.tag-input-container { display: flex; gap: 0.5rem; }
.tag-input-container input { flex: 1; }
.btn-add-tag {
  background-color: #6c757d; color: white; border: none; padding: 0 1.2rem;
  border-radius: 8px; cursor: pointer; white-space: nowrap; font-weight: 600; font-family: inherit;
}
.tags-list { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.8rem; }
.tag-badge {
  background-color: #e3f2fd; color: #007bff; padding: 0.4rem 0.8rem;
  border-radius: 20px; font-size: 0.9rem; font-weight: 500; display: flex; align-items: center;
}
.btn-remove-tag {
  background: none; border: none; color: #007bff; margin-left: 6px; cursor: pointer;
}

.btn-submit {
  width: 100%; padding: 1rem; margin-top: 2rem; font-size: 1.1rem;
  font-weight: 700; background-color: #007bff; color: white; border: none;
  border-radius: 8px; cursor: pointer;
}
.btn-submit:disabled { background-color: #a0cfff; }
.error-message { margin-top: 1rem; padding: 0.8rem; background-color: #fbebee; color: #e74c3c; border-radius: 8px; text-align: center; }
</style>