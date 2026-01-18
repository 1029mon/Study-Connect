<template>
  <div class="my-studies-page">
    
    <header class="page-header">
      <button class="back-btn" @click="$router.back()">←</button>
      <h2>찜한 스터디</h2>
    </header>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>찜 목록을 불러오는 중입니다...</p>
    </div>

    <div v-else-if="bookmarkedStudies.length === 0" class="empty-state">
      <div class="empty-icon">💔</div>
      <p>아직 찜한 스터디가 없습니다.</p>
      <router-link to="/studies" class="btn-find">스터디 구경하러 가기</router-link>
    </div>

    <div v-else class="study-list">
      <div 
        v-for="study in bookmarkedStudies" 
        :key="study.id" 
        class="study-card"
        @click="goToStudyGroup(study.id)" 
      >
        <div class="study-icon">
          {{ getCategoryIcon(study.category) }}
        </div>
        
        <div class="study-info">
          <div class="study-header">
            <h3 class="study-title">{{ study.title }}</h3>
          </div>
          <p class="study-meta">
            {{ study.region }} | {{ study.status === 'recruiting' ? '모집중' : '마감' }}
          </p>
        </div>

        <div class="action-area">
          <div class="arrow-icon">›</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { doc, getDoc } from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

const router = useRouter();
const authStore = useAuthStore();
const bookmarkedStudies = ref([]);
const loading = ref(true);

const getCategoryIcon = (category) => {
  const icons = {
    language: '🗣️', coding: '💻', certificate: '🪪', 
    major: '📚', job: '💼', etc: '🎸'
  };
  return icons[category] || '📖';
};

const goToStudyGroup = (id) => {
  router.push({ name: 'StudyGroup', params: { id: id } });
};

onMounted(async () => {
  if (!authStore.isLoggedIn || !authStore.uid) {
    alert("로그인이 필요합니다.");
    router.replace('/login');
    return;
  }

  try {
    // 1. 내 정보에서 북마크 배열 가져오기
    const userDocRef = doc(db, 'users', authStore.uid);
    const userSnap = await getDoc(userDocRef);
    
    if (userSnap.exists()) {
      const bookmarkIds = userSnap.data().bookmarks || [];
      
      if (bookmarkIds.length > 0) {
        // 2. 북마크된 스터디 정보들 가져오기 (Promise.all 사용)
        const promises = bookmarkIds.map(id => getDoc(doc(db, 'studies', id)));
        const studySnaps = await Promise.all(promises);
        
        // 존재하는 문서만 필터링하여 배열 생성
        bookmarkedStudies.value = studySnaps
          .filter(snap => snap.exists())
          .map(snap => ({ id: snap.id, ...snap.data() }));
      }
    }
  } catch (error) {
    console.error("찜 목록 로드 실패:", error);
  } finally {
    loading.value = false;
  }
});

const goToStudyDetail = (id) => {
  router.push(`/studies/${id}`);
};
</script>

<style scoped>
/* MyStudies.vue와 동일한 스타일 재사용 */
.my-studies-page {
  max-width: 600px; margin: 0 auto; padding: 1.5rem; background: #f8f9fa; min-height: 100vh;
}
.page-header { display: flex; align-items: center; margin-bottom: 1.5rem; }
.back-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; margin-right: 10px; }
.page-header h2 { font-size: 1.5rem; font-weight: 700; color: #333; margin: 0; }

.study-list { display: flex; flex-direction: column; gap: 12px; }
.study-card {
  display: flex; align-items: center; background: white; padding: 1.2rem;
  border-radius: 16px; cursor: pointer; box-shadow: 0 2px 4px rgba(0,0,0,0.03);
  transition: transform 0.2s;
}
.study-card:hover { transform: translateY(-2px); }

.study-icon {
  width: 50px; height: 50px; background: #fff0f1; border-radius: 12px; /* 찜하기니까 분홍색 배경 */
  display: flex; justify-content: center; align-items: center; font-size: 1.5rem; margin-right: 15px;
}
.study-info { flex: 1; }
.study-title { font-size: 1rem; font-weight: 700; margin: 0 0 4px 0; color: #333; }
.study-meta { font-size: 0.85rem; color: #888; margin: 0; }
.arrow-icon { color: #ccc; font-size: 1.5rem; padding: 0 10px; }

.loading-state, .empty-state { display: flex; flex-direction: column; align-items: center; justify-content: center; height: 300px; text-align: center; color: #888; }
.empty-icon { font-size: 3rem; margin-bottom: 1rem; }
.btn-find { margin-top: 1rem; padding: 0.8rem 1.5rem; background: #007bff; color: white; border-radius: 8px; text-decoration: none; font-weight: bold; }
.spinner { border: 4px solid #f3f3f3; border-top: 4px solid #ff4757; border-radius: 50%; width: 30px; height: 30px; animation: spin 1s linear infinite; margin-bottom: 1rem; }
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>