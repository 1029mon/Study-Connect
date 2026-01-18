<template>
  <div class="study-list-page">
    
    <section class="hero-section">
      <div class="hero-content">
        <h1>그룹 찾기</h1>
        <p>원하는 조건으로 스터디를 검색하고 참여해보세요.</p>
      </div>
    </section>

    <div class="main-content-wrapper">
      
      <aside class="filter-sidebar">
                
        <div class="filter-group">
          <h4>검색 필터</h4>
          <label>스터디 이름 / 태그</label>
          <input 
            type="text" 
            v-model="searchQuery" 
            placeholder="예: 파이썬, 토익"
            @input="applyFilters"
          />
        </div>

        <div class="filter-group">
          <label>카테고리</label>
          <select v-model="filterCategory" @change="applyFilters">
            <option value="">전체 과목</option>
            <option value="major">전공 심화</option>
            <option value="liberal-arts">교양/인문</option>
            <option value="certificate">자격증</option>
            <option value="language">어학</option>
            <option value="coding">코딩/프로젝트</option>
            <option value="job">취업/면접</option>
            <option value="etc">기타</option>
          </select>
        </div>

        <div class="filter-group">
          <label>진행 방식</label>
          <select v-model="filterType" @change="applyFilters">
            <option value="">전체</option>
            <option value="offline">오프라인</option>
            <option value="online">온라인</option>
            <option value="hybrid">혼합</option>
          </select>
        </div>

        <div class="filter-group" v-if="filterType !== 'online'">
          <label>지역 / 장소</label>
          <input 
            type="text" 
            v-model="filterRegion" 
            placeholder="예: 강남, 도서관" 
            @input="applyFilters"
          />
        </div>

        <div class="filter-group">
          <div class="filter-header" @click="showScheduleFilter = !showScheduleFilter">
            <h4>📅 일정 필터 (상세)</h4>
            <span>{{ showScheduleFilter ? '▲' : '▼' }}</span>
          </div>
          
          <div v-show="showScheduleFilter" class="schedule-filter-content">
            <label>가능한 요일</label>
            <div class="day-checkboxes">
              <label v-for="(label, day) in dayMap" :key="day" class="day-chk">
                <input type="checkbox" :value="day" v-model="filterDays" @change="applyFilters">
                {{ label }}
              </label>
            </div>

            <label class="mt-2">가능한 시간대</label>
            <div class="time-range">
              <input type="time" v-model="filterStartTime" @change="applyFilters">
              <span>이후</span>
            </div>

            <label class="mt-2">모집 상태</label>
            <select v-model="filterStatus" @change="applyFilters">
              <option value="recruiting">모집 중만 보기</option>
              <option value="all">마감 포함 전체</option>
            </select>
          </div>
        </div>

        <!-- 🔥 로그인 체크 후 이동 -->
        <button class="btn-create-study" @click="handleCreateStudy">
          + 새 스터디 만들기
        </button>

      </aside>

      <main class="study-list-container">
        <div class="list-header">
          <h2>검색 결과 ({{ filteredStudies.length }})</h2>
          
          <div class="sort-options">
            <select v-model="sortBy" @change="sortStudies">
              <option value="newest">최신순</option>
              <option value="views">조회순</option>
              <option value="deadline">마감임박순</option>
            </select>
          </div>
        </div>
        
        <div v-if="loading" class="loading-message">
          <div class="spinner"></div>
          <p>스터디 목록을 불러오는 중입니다...</p>
        </div>
        
        <div v-else-if="error" class="error-message">
          <p>오류: {{ error }}</p>
        </div>
        
        <div v-else-if="filteredStudies.length === 0" class="no-data-message">
          <p>조건에 맞는 스터디가 없습니다.</p>
          <button @click="resetFilters" class="btn-reset">필터 초기화</button>
        </div>

        <ul v-else class="study-grid">
          <li v-for="study in filteredStudies" :key="study.id" class="study-card">

            <div class="card-header">
              <div class="header-top">
                <span class="status-badge" :class="study.status">
                  {{ study.status === 'recruiting' ? '모집중' : '마감' }}
                </span>
              </div>
              <h3 class="card-title">{{ study.title }}</h3>
              <div class="tags-row">
                <span class="category-tag">{{ study.category || '기타' }}</span>
                <span v-for="tag in (study.tags || []).slice(0, 2)" :key="tag" class="hash-tag">#{{ tag }}</span>
              </div>
            </div>
            
            <p class="card-description">
              {{ study.description || '스터디 설명이 없습니다.' }}
            </p>
            
            <div class="card-info">
              <div class="info-row">
                <span class="icon">📅</span>
                <span class="text">{{ formatSchedule(study.schedules) }}</span>
              </div>
              <div class="info-row">
                <span class="icon">📍</span>
                <span class="text">
                  {{ study.type === 'online' ? '온라인' : study.region }}
                </span>
              </div>
              <div class="info-row author-row">
                <span class="icon">👤</span>
                <span class="text">{{ study.authorName || '익명' }}</span>
                <span class="member-count">({{ study.currentMember }}/{{ study.maxMember }}명)</span>
              </div>
            </div>

            <!-- 🔥 클릭 전에 로그인 여부 체크 -->
            <a 
              href="javascript:;" 
              class="btn-join" 
              @click.prevent="handleStudyDetail(study.id)"
            >
              자세히 보기
            </a>

          </li>
        </ul>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { auth } from '@/firebase/config';   // 🔥 (추가)
import { collection, getDocs, query, orderBy } from 'firebase/firestore';

const router = useRouter();

const studies = ref([]);
const filteredStudies = ref([]);
const loading = ref(true);
const error = ref(null);

const selectedId = ref('');

const searchQuery = ref('');
const filterCategory = ref('');
const filterType = ref('');
const filterRegion = ref('');
const filterStatus = ref('recruiting');
const filterDays = ref([]);
const filterStartTime = ref('');
const sortBy = ref('newest');

const showScheduleFilter = ref(false);

const dayMap = {
  Mon: '월', Tue: '화', Wed: '수', Thu: '목', Fri: '금', Sat: '토', Sun: '일'
};

//  로그인 체크 함수
const requireLogin = () => {
  if (!auth.currentUser) {
    alert("로그인이 필요한 서비스입니다.");
    router.push("/login");
    return false;
  }
  return true;
};

//  새 스터디 만들기 클릭
const handleCreateStudy = () => {
  if (!requireLogin()) return;
  router.push({ name: "StudyCreate" });
};

// 🔥 상세보기 클릭
const handleStudyDetail = (id) => {
  if (!requireLogin()) return;
  router.push(`/studies/${id}`);
};

const fetchStudies = async () => {
  loading.value = true;
  error.value = null;
  try {
    const q = query(collection(db, 'studies'), orderBy('createdAt', 'desc'));
    const querySnapshot = await getDocs(q);
    
    const studiesData = querySnapshot.docs.map(doc => ({ 
      id: doc.id, 
      ...doc.data()
    }));

    studies.value = studiesData;
    applyFilters(); 

  } catch (err) {
    console.error(err);
    error.value = '데이터 로드 실패';
  } finally {
    loading.value = false;
  }
};

const applyFilters = () => {
  let result = [...studies.value];

  if (filterStatus.value === 'recruiting') {
    result = result.filter(s => s.status === 'recruiting');
  }

  if (filterCategory.value) result = result.filter(s => s.category === filterCategory.value);
  if (filterType.value) result = result.filter(s => s.type === filterType.value);
  if (filterRegion.value) result = result.filter(s => s.region && s.region.includes(filterRegion.value));

  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase();
    result = result.filter(s => 
      s.title.toLowerCase().includes(q) || 
      (s.tags && s.tags.some(t => t.toLowerCase().includes(q)))
    );
  }

  if (filterDays.value.length > 0) {
    result = result.filter(s => {
      if (!s.schedules) return false;
      return s.schedules.some(sch => filterDays.value.includes(sch.day));
    });
  }

  if (filterStartTime.value) {
    result = result.filter(s => {
      if (!s.schedules) return false;
      return s.schedules.every(sch => sch.startTime >= filterStartTime.value);
    });
  }

  sortStudies(result);
  filteredStudies.value = result;
};

const sortStudies = (list = filteredStudies.value) => {
  if (sortBy.value === 'newest') {
    list.sort((a, b) => b.createdAt?.seconds - a.createdAt?.seconds);
  } else if (sortBy.value === 'views') {
    list.sort((a, b) => b.views - a.views);
  } else if (sortBy.value === 'deadline') {
    list.sort((a, b) => a.recruitmentEnd?.seconds - b.recruitmentEnd?.seconds);
  }
};

const resetFilters = () => {
  searchQuery.value = '';
  filterCategory.value = '';
  filterType.value = '';
  filterRegion.value = '';
  filterDays.value = [];
  filterStartTime.value = '';
  applyFilters();
};

const formatSchedule = (schedules) => {
  if (!schedules || schedules.length === 0) return '일정 미정';
  const days = schedules.map(s => dayMap[s.day]).join(',');
  const time = schedules[0].startTime;
  return `매주 ${days} ${time}~`;
};

onMounted(() => {
  fetchStudies();
});
</script>

<style scoped>
/* 히어로 섹션 */
.hero-section {
  background: linear-gradient(135deg, #007bff 0%, #0056b3 100%);
  color: white; padding: 1rem 1rem; text-align: center;
}
.hero-content h1 { font-size: 2.2rem; font-weight: 700; margin-bottom: 0.5rem; }

/* 2단 레이아웃 */
.main-content-wrapper {
  display: flex; gap: 2rem; max-width: 1200px; margin: 0 auto; padding: 2rem;
}

/* 사이드바 필터 */
.filter-sidebar {
  flex: 0 0 280px; background-color: white; padding: 1.5rem; border-radius: 12px;
  border: 1px solid #e0e0e0; height: fit-content;
}
.filter-group { margin-bottom: 1.5rem; }
.filter-group h4 { font-size: 1rem; font-weight: 700; margin-bottom: 0.8rem; color: #333; }
.filter-group label { display: block; font-size: 0.9rem; font-weight: 600; margin-bottom: 0.4rem; color: #555; }
.filter-group input[type="text"], .filter-group select, .filter-group input[type="time"] {
  width: 100%; padding: 0.6rem; border: 1px solid #ddd; border-radius: 6px; font-size: 0.9rem; box-sizing: border-box;
}

/* 일정 필터 (아코디언 헤더) */
.filter-header { display: flex; justify-content: space-between; cursor: pointer; }
.day-checkboxes { display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.5rem; margin-top: 0.5rem; }
.day-chk { font-size: 0.85rem; display: flex; align-items: center; gap: 2px; font-weight: normal; }
.time-range { display: flex; align-items: center; gap: 0.5rem; font-size: 0.85rem; }
.mt-2 { margin-top: 0.8rem; }

.btn-create-study {
  width: 100%; padding: 0.9rem; background-color: #28a745; color: white; border: none;
  border-radius: 8px; font-weight: 700; cursor: pointer; margin-top: 1rem;
}

/* 메인 리스트 영역 */
.study-list-container { flex: 1; }
.list-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; }
.sort-options select { padding: 0.5rem; border-radius: 6px; border: 1px solid #ddd; }

/* 스터디 그리드 */
.study-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 1.5rem; padding: 0; list-style: none; }

/* 스터디 카드 */
.study-card {
  background: white; border: 1px solid #e0e0e0; border-radius: 10px; padding: 1.5rem;
  display: flex; flex-direction: column; transition: transform 0.2s, box-shadow 0.2s;
}
.study-card:hover { transform: translateY(-3px); box-shadow: 0 5px 15px rgba(0,0,0,0.08); }

.card-header { margin-bottom: 1rem; }
.header-top { display: flex; justify-content: space-between; margin-bottom: 0.5rem; }
.status-badge { font-size: 0.75rem; padding: 2px 8px; border-radius: 4px; font-weight: 600; }
.status-badge.recruiting { background-color: #e6fffa; color: #00b894; }
.status-badge.closed { background-color: #ffebee; color: #ff7675; }

.card-title { font-size: 1.15rem; font-weight: 700; margin: 0.5rem 0; color: #333; }
.tags-row { display: flex; gap: 0.4rem; flex-wrap: wrap; }
.category-tag { background: #f1f3f5; color: #495057; font-size: 0.75rem; padding: 2px 6px; border-radius: 4px; }
.hash-tag { color: #007bff; font-size: 0.8rem; }

.card-description { font-size: 0.9rem; color: #666; margin-bottom: 1rem; line-height: 1.5;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; height: 42px; }

.card-info { border-top: 1px solid #f1f1f1; padding-top: 1rem; margin-bottom: 1rem; }
.info-row { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.4rem; font-size: 0.85rem; color: #555; }
.member-count { color: #888; font-size: 0.8rem; }

/* ✅ [수정] 버튼 스타일: a태그 느낌은 유지하되 cursor: pointer 명시 */
.btn-join {
  display: block; width: 90%; text-align: center; background: #007bff; color: white; padding: 0.8rem;
  border-radius: 6px; border: none; font-size: 1rem; font-weight: 600; margin-top: auto; cursor: pointer;
}
.btn-join:hover { background: #0069d9; }

/* 로딩/에러/없음 */
.loading-message, .error-message, .no-data-message { text-align: center; padding: 3rem; color: #888; }
.btn-reset { margin-top: 1rem; padding: 0.5rem 1rem; border: 1px solid #ddd; background: white; border-radius: 4px; cursor: pointer; }

@media (max-width: 768px) {
  .main-content-wrapper { flex-direction: column; padding: 1rem; }
  .filter-sidebar { width: 100%; }
}
</style>