<template>
  <div class="mypage-container">
    
    <header class="mypage-header">
      <h2>마이페이지</h2>
    </header>

    <div class="profile-card">
      <div class="avatar-area">
        <div class="avatar-placeholder">
          {{ userInitial }}
        </div>
      </div>
      <div class="profile-info">
        <h3>{{ authStore.user?.displayName || '이름 없음' }}</h3>
        <p class="email">{{ authStore.user?.email }}</p>
        <span class="univ-badge">🏫 한신대학교 </span>
      </div>
      <button 
        class="btn-edit" 
        @click="$router.push({ name: 'ProfileDetail' })"
      >
        프로필 상세정보 / 수정
      </button>
    </div>

    <ul class="menu-list">
      
      

      

      <li @click="$router.push({ name: 'MyStudies' })">
        <span class="icon">📚</span>
        <span>내 스터디 관리</span>
        <span class="arrow">›</span>
      </li>
      
      <li @click="$router.push({ name: 'BookmarkedStudies' })">
        <span class="icon">❤️</span>
        <span>찜한 스터디</span>
        <span class="arrow">›</span>
      </li>

      <li @click="$router.push('/schedule')">
        <span class="icon">🗓️</span>
        <span>내 스터디 일정</span>
        <span class="arrow">›</span>
      </li>

      <li @click="$router.push('/alarm')">
        <span class="icon">🔔</span>
        <span>알림함 확인하기</span>
        <span class="arrow">›</span>
      </li>
      
      <li @click="openReviewsModal">
        <span class="icon">✍️</span>
        <span>내가 쓴 후기</span>
        <span class="arrow">›</span>
      </li>
      
      <li class="divider"></li>

      <li @click="handleLogout" class="logout-item">
        <span class="icon">🚪</span>
        <span>로그아웃</span>
      </li>
    </ul>

    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-window">
        <div class="modal-header">
          <h3>📝 내가 쓴 후기</h3>
          <button class="close-btn" @click="closeModal">×</button>
        </div>
        
        <div class="modal-body">
          <div v-if="loading" class="loading-msg">불러오는 중...</div>
          <div v-else-if="myReviews.length === 0" class="empty-msg">
            아직 작성한 후기가 없습니다.
          </div>

          <div v-else class="review-list">
            <div v-for="review in myReviews" :key="review.id" class="review-item">
              
              <div class="review-header-info">
                <div class="header-left">
                  <div class="study-name">📂 {{ review.studyTitle }}</div>
                  <div class="writer-info">
                    <span class="writer">👤 {{ review.writerName }}</span>
                    <span class="divider">|</span>
                    <span class="date">{{ formatDate(review.createdAt) }}</span>
                  </div>
                </div>
                
                <button class="btn-delete-review" @click="deleteReview(review.id)">
                  삭제
                </button>
              </div>
              
              <div class="stars">
                 <span class="star-icon">{{ "★".repeat(review.rating) }}</span>
                 <span class="empty-star">{{ "☆".repeat(5 - review.rating) }}</span>
                 <span class="rating-num">({{ review.rating }}점)</span>
              </div>
              
              <p class="review-content">{{ review.content }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { computed, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import { db } from '@/firebase/config';
import { collection, query, where, getDocs, deleteDoc, doc } from 'firebase/firestore';

const router = useRouter();
const authStore = useAuthStore();

const userInitial = computed(() => {
  const name = authStore.user?.displayName || 'U';
  return name.charAt(0).toUpperCase();
});

const showModal = ref(false);
const myReviews = ref([]);
const loading = ref(false);

const openReviewsModal = async () => {
  showModal.value = true;
  loading.value = true;
  myReviews.value = [];

  try {
    const uid = authStore.uid || authStore.user?.uid;
    if (!uid) {
      alert('로그인 정보가 없습니다.');
      loading.value = false;
      return;
    }

    const q = query(collection(db, 'reviews'), where('writerId', '==', uid));
    const snapshot = await getDocs(q);

    const list = snapshot.docs.map(doc => ({
      id: doc.id,
      ...doc.data()
    }));

    list.sort((a, b) => {
      const tA = a.createdAt?.seconds || 0;
      const tB = b.createdAt?.seconds || 0;
      return tB - tA;
    });

    myReviews.value = list;
  } catch (error) {
    console.error('후기 로딩 실패:', error);
    alert('후기를 불러오는 중 오류가 발생했습니다.');
  } finally {
    loading.value = false;
  }
};

const deleteReview = async (reviewId) => {
  if (!confirm('정말 이 후기를 삭제하시겠습니까?')) return;

  try {
    await deleteDoc(doc(db, 'reviews', reviewId));
    alert('삭제되었습니다.');
    myReviews.value = myReviews.value.filter(r => r.id !== reviewId);
  } catch (e) {
    console.error('삭제 실패:', e);
    alert('삭제 중 오류가 발생했습니다.');
  }
};

const closeModal = () => {
  showModal.value = false;
};

const formatDate = (ts) => {
  if (!ts) return '';
  const date = ts.toDate ? ts.toDate() : new Date(ts);
  return date.toLocaleDateString();
};

const handleLogout = async () => {
  if (confirm('정말 로그아웃 하시겠습니까?')) {
    await authStore.logout();
    router.replace('/login');
  }
};
</script>

<style scoped>
/* 기존 스타일 100% 유지 */
.mypage-container {
  max-width: 600px; margin: 0 auto; padding: 1.5rem; background: #f8f9fa; min-height: 100vh;
}
.mypage-header { margin-bottom: 2rem; }
.mypage-header h2 { font-size: 1.6rem; font-weight: 800; color: #333; margin: 0; }

.profile-card {
  background: white; border-radius: 16px; padding: 2rem; text-align: center;
  box-shadow: 0 4px 20px rgba(0,0,0,0.05); margin-bottom: 2rem;
  display: flex; flex-direction: column; align-items: center;
}
.avatar-area { margin-bottom: 1rem; }
.avatar-placeholder {
  width: 80px; height: 80px; background: #e3f2fd; color: #007bff;
  font-size: 2rem; font-weight: bold; border-radius: 50%; display: flex;
  justify-content: center; align-items: center;
}
.profile-info h3 { margin: 0 0 5px 0; font-size: 1.3rem; }
.email { color: #888; font-size: 0.9rem; margin-bottom: 10px; }
.univ-badge { background: #f1f3f5; color: #495057; font-size: 0.8rem; padding: 4px 8px; border-radius: 4px; }

.btn-edit {
  margin-top: 1.5rem; padding: 0.6rem 1.2rem; border: 1px solid #ddd;
  background: white; border-radius: 20px; font-size: 0.9rem; cursor: pointer; transition: all 0.2s;
}
.btn-edit:hover { background: #f8f9fa; border-color: #ccc; }

.menu-list {
  list-style: none; padding: 0; background: white; border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.03); overflow: hidden;
}
.menu-list li {
  display: flex; align-items: center; padding: 1.2rem; cursor: pointer; border-bottom: 1px solid #f1f1f1; transition: background 0.2s;
}
.menu-list li:last-child { border-bottom: none; }
.menu-list li:hover { background: #f8f9fa; }

.icon { margin-right: 15px; font-size: 1.2rem; width: 24px; text-align: center; }
.arrow { margin-left: auto; color: #ccc; font-size: 1.2rem; }
.logout-item { color: #ff6b6b; }

/* 모달 스타일 */
.modal-overlay {
  position: fixed; top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0,0,0,0.5); z-index: 999;
  display: flex; justify-content: center; align-items: center;
}
.modal-window {
  background: white; width: 90%; max-width: 500px; max-height: 80vh;
  border-radius: 12px; display: flex; flex-direction: column;
  box-shadow: 0 4px 15px rgba(0,0,0,0.2); animation: fadeIn 0.2s ease-out;
}
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }

.modal-header {
  padding: 1rem 1.2rem; border-bottom: 1px solid #eee;
  display: flex; justify-content: space-between; align-items: center;
}
.modal-header h3 { margin: 0; font-size: 1.1rem; color: #333; }
.close-btn { background: none; border: none; font-size: 1.8rem; cursor: pointer; color: #888; line-height: 1; }

.modal-body {
  padding: 1rem; overflow-y: auto; background: #fdfdfd;
}

.review-list { display: flex; flex-direction: column; gap: 10px; }
.review-item {
  background: white; border: 1px solid #eee; border-radius: 8px; padding: 1rem;
  box-shadow: 0 1px 3px rgba(0,0,0,0.02);
}

.review-header-info {
  display: flex; justify-content: space-between; align-items: flex-start;
  margin-bottom: 8px;
}
.header-left { display: flex; flex-direction: column; }
.study-name { font-weight: bold; color: #333; font-size: 1rem; margin-bottom: 4px; }
.writer-info { font-size: 0.8rem; color: #777; display: flex; align-items: center; gap: 6px; }
.writer { font-weight: 600; color: #555; }
.divider { height: 12px; background: #f8f9fa; border: none; padding: 0 !important; cursor: default !important; }
.date { color: #999; }

.btn-delete-review {
  background: #fff; border: 1px solid #ffcccc; color: #e74c3c;
  padding: 4px 10px; border-radius: 4px; font-size: 0.75rem; cursor: pointer;
}
.btn-delete-review:hover { background: #fff5f5; }

.stars { margin-bottom: 8px; font-size: 0.9rem; }
.star-icon { color: #f1c40f; }
.empty-star { color: #e0e0e0; }
.rating-num { color: #666; font-size: 0.8rem; margin-left: 4px; font-weight: bold; }

.review-content { color: #555; font-size: 0.9rem; line-height: 1.4; white-space: pre-wrap; margin: 0; }

.loading-msg, .empty-msg { text-align: center; color: #888; padding: 3rem 0; font-size: 0.9rem; }
</style>