<template>
  <div class="study-group-page" v-if="study">
    
    <header class="page-header">
      <button class="back-btn" @click="$router.back()">←</button>
      <div class="header-text">
        <span class="category-badge">{{ categoryMap[study.category] || '기타' }}</span>
        <h2>{{ study.title }}</h2>
      </div>
    </header>

    <div class="content-container">
      
      <!-- 1. 스터디 핵심 정보 -->
      <section class="info-card main-info">
        <div class="status-row">
          <span class="status-badge" :class="study.status">
            {{ study.status === 'recruiting' ? '🟢 모집중' : '🔴 모집마감' }}
          </span>
          <span class="date-range">
            📅 {{ study.startDate }} ~ {{ study.endDate }}
          </span>
        </div>

        <p class="description">{{ study.description }}</p>

        <div class="tags">
          <span v-for="tag in study.tags" :key="tag" class="tag">#{{ tag }}</span>
        </div>
      </section>

      <!-- 2. 상세 정보 (일정/장소) -->
      <section class="info-card detail-info">
        <h3>📌 스터디 상세정보</h3>
        <div class="info-grid">
          <div class="info-item">
            <span class="label">지역/장소</span>
            <span class="value">{{ study.region }}</span>
          </div>
          <div class="info-item">
            <span class="label">진행 방식</span>
            <span class="value">{{ study.type === 'online' ? '온라인' : '오프라인/혼합' }}</span>
          </div>
          <div class="info-item full">
            <span class="label">정기 일정</span>
            <!-- 스터디 생성 시 만든 schedule 배열을 표시 -->
            <ul v-if="study.schedules && study.schedules.length > 0" class="schedule-list">
              <li v-for="(sch, idx) in study.schedules" :key="idx">
                {{ dayMap[sch.day] }}요일 {{ sch.startTime }} ~ {{ sch.endTime }}
              </li>
            </ul>
            <span v-else class="value">일정 미정</span>
          </div>
        </div>
      </section>

      <!-- 3. 멤버 목록 -->
      <section class="info-card member-section">
        <h3>
          👥 참여 멤버 
          <span class="member-count">({{ study.currentMember }} / {{ study.maxMember }})</span>
        </h3>
        
        <div v-if="loadingMembers" class="loading-text">불러오는 중...</div>
        
        <ul v-else class="member-list">
          <li v-for="member in memberDetails" :key="member.uid" class="member-item">
            <div class="avatar">{{ member.displayName.charAt(0) }}</div>
            <div class="member-info">
              <span class="name">
                {{ member.displayName }}
                <span v-if="member.isLeader" class="leader-badge">👑 그룹장</span>
              </span>
              <span class="email">{{ member.email }}</span>
            </div>
          </li>
        </ul>
      </section>

      <!-- 하단 고정 액션 버튼 -->
      <div class="bottom-actions">
        <!-- 1. 채팅방 이동 -->
        <button class="btn-action chat" @click="goToChat">
          💬 채팅방 입장
        </button>
        
        <!-- 2. (그룹장 전용) 관리 페이지 이동 -->
        <button 
          v-if="isLeader" 
          class="btn-action manage" 
          @click="goToManage"
        >
          ⚙️ 스터디 관리
        </button>
      </div>

    </div>
  </div>
  <div v-else class="loading-full">
    <div class="spinner"></div>
    <p>스터디 정보를 불러오고 있습니다...</p>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { doc, getDoc } from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const studyId = route.params.id;

const study = ref(null);
const memberDetails = ref([]);
const loadingMembers = ref(true);

const categoryMap = {
  major: '전공', 'liberal-arts': '교양', certificate: '자격증',
  language: '어학', coding: '코딩', job: '취업', etc: '기타'
};
const dayMap = { Mon: '월', Tue: '화', Wed: '수', Thu: '목', Fri: '금', Sat: '토', Sun: '일' };

const isLeader = computed(() => {
  return study.value && authStore.uid === study.value.authorId;
});

onMounted(async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요합니다.'); router.replace('/login'); return;
  }
  await fetchStudyData();
  await fetchMemberDetails();
});

// 스터디 기본 정보
const fetchStudyData = async () => {
  try {
    const docRef = doc(db, 'studies', studyId);
    const snap = await getDoc(docRef);
    if (snap.exists()) {
      study.value = { id: snap.id, ...snap.data() };
    } else {
      alert('존재하지 않는 스터디입니다.'); router.back();
    }
  } catch (e) {
    console.error(e);
  }
};

// 멤버 상세 정보 (Users 컬렉션 조회)
const fetchMemberDetails = async () => {
  if (!study.value?.members) return;
  loadingMembers.value = true;
  try {
    const promises = study.value.members.map(async (uid) => {
      const snap = await getDoc(doc(db, 'users', uid));
      if (snap.exists()) {
        const data = snap.data();
        return {
          uid,
          displayName: data.displayName || '알 수 없음',
          email: data.email,
          isLeader: uid === study.value.authorId
        };
      }
      return null;
    });
    const results = await Promise.all(promises);
    memberDetails.value = results.filter(m => m !== null);
  } catch (e) {
    console.error(e);
  } finally {
    loadingMembers.value = false;
  }
};

const goToChat = () => {
  // 채팅방 ID는 스터디 ID와 동일하게 설정했으므로 바로 이동
  router.push(`/chat/${studyId}`);
};

const goToManage = () => {
  router.push(`/studies/${studyId}/manage`);
};
</script>

<style scoped>
.study-group-page {
  background-color: #f8f9fa; min-height: 100vh; padding-bottom: 80px; /* 하단 버튼 공간 확보 */
}

/* 헤더 */
.page-header {
  padding: 1rem; display: flex; align-items: center; gap: 10px;
  position: sticky; top: 0; z-index: 10;
  padding-left: 33%;
 
} 
/* .page-header { display: flex; align-items: center; margin-bottom: 1.5rem;  padding-left : 32%;} */

.back-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; color: #333; }
.header-text h2 { margin: 0; font-size: 1.1rem; color: #333; }
.category-badge { 
  font-size: 0.75rem; background: #e3f2fd; color: #007bff; padding: 2px 6px; border-radius: 4px; margin-right: 6px; vertical-align: middle;
}

.content-container { padding: 1rem; max-width: 600px; margin: 0 auto; }

/* 카드 공통 스타일 */
.info-card {
  background: white; border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem;
  box-shadow: 0 2px 8px rgba(0,0,0,0.03);
}
.info-card h3 { margin-top: 0; margin-bottom: 1rem; font-size: 1rem; color: #333; border-bottom: 2px solid #f1f1f1; padding-bottom: 0.5rem; }

/* 1. 메인 정보 */
.status-row { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.status-badge { font-weight: bold; font-size: 0.9rem; }
.status-badge.recruiting { color: #2ecc71; }
.status-badge.closed { color: #e74c3c; }
.date-range { font-size: 0.85rem; color: #666; }
.description { white-space: pre-wrap; color: #444; line-height: 1.6; font-size: 0.95rem; margin-bottom: 1rem; }
.tags { display: flex; flex-wrap: wrap; gap: 6px; }
.tag { background: #f1f3f5; color: #555; padding: 4px 10px; border-radius: 15px; font-size: 0.8rem; }

/* 2. 상세 정보 Grid */
.info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
.info-item { display: flex; flex-direction: column; }
.info-item.full { grid-column: 1 / -1; }
.info-item .label { font-size: 0.8rem; color: #888; margin-bottom: 4px; }
.info-item .value { font-weight: 600; color: #333; font-size: 0.95rem; }
.schedule-list { list-style: none; padding: 0; margin: 0; font-size: 0.95rem; color: #333; }
.schedule-list li { margin-bottom: 2px; }

/* 3. 멤버 리스트 */
.member-list { list-style: none; padding: 0; }
.member-item { display: flex; align-items: center; padding: 0.8rem 0; border-bottom: 1px solid #f8f9fa; }
.member-item:last-child { border-bottom: none; }
.avatar { width: 40px; height: 40px; background: #e3f2fd; color: #007bff; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-weight: bold; margin-right: 12px; }
.member-info { display: flex; flex-direction: column; }
.member-info .name { font-weight: 600; font-size: 0.95rem; }
.member-info .email { font-size: 0.8rem; color: #999; }
.leader-badge { font-size: 0.7rem; color: #f1c40f; margin-left: 4px; }

/* 하단 고정 버튼 */
.bottom-actions {
  position: fixed; bottom: 0; left: 0; width: 100%; background: white;
  padding: 1rem; border-top: 1px solid #eee; display: flex; gap: 10px;
  box-shadow: 0 -2px 10px rgba(0,0,0,0.05); z-index: 20;
  justify-content: center;
}
.btn-action {
  flex: 1; max-width: 280px; padding: 0.8rem; border: none; border-radius: 8px; font-weight: bold; cursor: pointer; font-size: 1rem;
}
.btn-action.chat { background: #007bff; color: white; }
.btn-action.manage { background: #6c757d; color: white; }

.loading-full { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 100vh; color: #888; }
.spinner { border: 4px solid #f3f3f3; border-top: 4px solid #007bff; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite; margin-bottom: 10px; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>