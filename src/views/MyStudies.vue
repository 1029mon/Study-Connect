<template>
  <div class="my-studies-page">
    
    <header class="page-header">
      <button class="back-btn" @click="$router.back()">←</button>
      <h2>내 스터디 관리</h2>
    </header>

    <div class="tab-menu">
      <button 
        :class="{ active: currentTab === 'ongoing' }" 
        @click="currentTab = 'ongoing'"
      >
        참여 중
      </button>
      <button 
        :class="{ active: currentTab === 'completed' }" 
        @click="currentTab = 'completed'"
      >
        종료됨
      </button>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>목록을 불러오는 중입니다...</p>
    </div>

    <div v-else-if="filteredStudies.length === 0" class="empty-state">
      <div class="empty-icon">📚</div>
      <p>
        {{ currentTab === 'ongoing' ? '참여 중인 스터디가 없습니다.' : '종료된 스터디가 없습니다.' }}
      </p>
      <router-link v-if="currentTab === 'ongoing'" to="/studies" class="btn-find">스터디 찾으러 가기</router-link>
    </div>

    <div v-else class="study-list">
      <div 
        v-for="study in filteredStudies" 
        :key="study.id" 
        class="study-card"
        @click="goToStudyGroup(study.id)" 
      >
        <div class="study-icon">
          {{ getCategoryIcon(study.category) }}
        </div>
        
        <div class="study-info">
          <div class="study-header">
            <h3 class="study-title">
              {{ study.title }}
              <span v-if="study.authorId === authStore.uid" class="leader-badge">👑 내 스터디</span>
            </h3>
          </div>
          <p class="study-meta">
            <span :class="['status-badge', study.status]">{{ getStatusText(study.status) }}</span>
            <span class="divider">|</span>
            {{ study.category }} 
          </p>
        </div>

        <div class="action-area">
          <button 
            v-if="currentTab === 'completed'" 
            class="btn-review"
            @click.stop="openReviewModal(study)"
          >
            ✍️ 후기
          </button>
          
          <div v-else class="arrow-icon">›</div>
        </div>
      </div>
    </div>

    <ReviewModal 
      :isVisible="showModal"
      :studyId="selectedStudy?.id"
      :studyTitle="selectedStudy?.title"
      @close="showModal = false"
      @complete="handleReviewComplete"
    />

  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { collection, query, where, getDocs } from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';
// 이전에 만든 ReviewModal 컴포넌트 임포트
import ReviewModal from '@/components/ReviewModal.vue';

const router = useRouter();
const authStore = useAuthStore();
const myStudies = ref([]);
const loading = ref(true);

// 탭 상태 및 모달 관련 상태 추가
const currentTab = ref('ongoing'); // 'ongoing' | 'completed'
const showModal = ref(false);
const selectedStudy = ref(null);

const getCategoryIcon = (category) => {
  const icons = {
    language: '🗣️', coding: '💻', certificate: '🪪', 
    major: '📚', job: '💼', etc: '🎸'
  };
  return icons[category] || '📖';
};

const getStatusText = (status) => {
  switch(status) {
    case 'recruiting': return '모집중';
    case 'ongoing': return '진행중';
    case 'completed': return '종료됨';
    default: return '모집중'; // 기본값
  }
};

onMounted(async () => {
  if (!authStore.isLoggedIn || !authStore.uid) {
    loading.value = false;
    return;
  }

  try {
    const q = query(
      collection(db, 'studies'),
      where('members', 'array-contains', authStore.uid)
    );
    
    const snapshot = await getDocs(q);
    const studies = snapshot.docs.map(doc => ({
      id: doc.id,
      ...doc.data()
    }));

    studies.sort((a, b) => {
      const timeA = a.createdAt?.seconds || 0;
      const timeB = b.createdAt?.seconds || 0;
      return timeB - timeA;
    });
    
    myStudies.value = studies;

  } catch (error) {
    console.error("스터디 목록 로드 실패:", error);
    alert("목록을 불러오는 중 문제가 발생했습니다.");
  } finally {
    loading.value = false;
  }
});

// 🔥 [핵심] 탭에 따른 필터링 로직
const filteredStudies = computed(() => {
  return myStudies.value.filter(study => {
    const status = study.status || 'recruiting'; // status 필드가 없으면 모집중으로 취급
    
    if (currentTab.value === 'ongoing') {
      // 모집중이거나 진행중인 스터디
      return status === 'recruiting' || status === 'ongoing';
    } else {
      // 종료된 스터디
      return status === 'completed';
    }
  });
});

const goToStudyGroup = (id) => {
  router.push({ name: 'StudyGroup', params: { id: id } });
};

// 후기 모달 열기 (이벤트 버블링 방지 위해 .stop 사용됨)
const openReviewModal = (study) => {
  selectedStudy.value = study;
  showModal.value = true;
};

const handleReviewComplete = () => {
  // 후기 작성이 완료되면 필요한 경우 데이터를 새로고침 하거나 알림 표시
  console.log('후기 작성 완료');
};
</script>

<style scoped>
.my-studies-page {
  max-width: 600px; margin: 0 auto; padding: 1.5rem; background: #f8f9fa; min-height: 100vh;
}
.page-header { display: flex; align-items: center; margin-bottom: 1.5rem; }
.back-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; margin-right: 10px; }
.page-header h2 { font-size: 1.5rem; font-weight: 700; color: #333; margin: 0; }

/* 탭 메뉴 스타일 추가 */
.tab-menu { display: flex; border-bottom: 1px solid #e9ecef; margin-bottom: 1.5rem; }
.tab-menu button {
  flex: 1; padding: 12px; border: none; background: none;
  font-size: 1rem; color: #868e96; font-weight: 600; cursor: pointer;
  border-bottom: 2px solid transparent; transition: all 0.2s;
}
.tab-menu button.active { color: #333; border-bottom-color: #333; }

.study-list { display: flex; flex-direction: column; gap: 12px; }
.study-card {
  display: flex; align-items: center; background: white; padding: 1.2rem;
  border-radius: 16px; cursor: pointer; box-shadow: 0 2px 4px rgba(0,0,0,0.03);
  transition: transform 0.2s;
}
.study-card:hover { transform: translateY(-2px); }

.study-icon {
  width: 50px; height: 50px; background: #fff3cd; border-radius: 12px;
  display: flex; justify-content: center; align-items: center; font-size: 1.5rem; margin-right: 15px;
}
.study-info { flex: 1; }
.study-title { 
  font-size: 1rem; font-weight: 700; margin: 0 0 6px 0; color: #333; 
  display: flex; align-items: center; gap: 6px;
}
.leader-badge { font-size: 0.7rem; background: #ffec99; color: #856404; padding: 2px 6px; border-radius: 4px; font-weight: normal; }

.study-meta { font-size: 0.85rem; color: #888; margin: 0; display: flex; align-items: center; gap: 6px; }
.divider { color: #dee2e6; font-size: 0.7rem; }

/* 상태 배지 스타일 */
.status-badge { font-weight: bold; font-size: 0.75rem; }
.status-badge.recruiting { color: #007bff; }
.status-badge.ongoing { color: #28a745; }
.status-badge.completed { color: #6f42c1; }

/* 액션 영역 및 버튼 */
.arrow-icon { color: #ccc; font-size: 1.5rem; padding: 0 10px; }
.btn-review {
  background: #ff6b6b; color: white; border: none; padding: 6px 14px;
  border-radius: 20px; font-size: 0.85rem; font-weight: bold; cursor: pointer;
  transition: background 0.2s;
}
.btn-review:hover { background: #fa5252; }

.loading-state, .empty-state { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 300px; text-align: center; color: #888; }
.empty-icon { font-size: 3rem; margin-bottom: 1rem; }
.btn-find { margin-top: 1rem; padding: 0.8rem 1.5rem; background: #007bff; color: white; border-radius: 8px; text-decoration: none; font-weight: bold; }
.spinner { border: 4px solid #f3f3f3; border-top: 4px solid #007bff; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite; margin-bottom: 1rem; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>