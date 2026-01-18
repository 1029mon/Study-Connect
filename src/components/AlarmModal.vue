<template>
  <div class="alarm-widget-container">
    
    <transition name="slide-fade">
      <div v-if="isOpen" class="noti-panel">
        <div class="panel-header">
          <h3>🔔 알림함</h3>
          <button class="close-btn" @click="toggleAlarm">✕</button>
        </div>

        <div v-if="loading" class="loading-text">로딩 중...</div>
        
        <div v-else class="noti-list-scroll">
          <div v-if="notifications.length === 0" class="empty-noti">
            새로운 알림이 없습니다.
          </div>

          <div 
            v-for="noti in notifications" 
            :key="noti.id" 
            class="noti-item" 
            :class="{ 'read': noti.isRead }"
          >
            <div class="noti-icon">{{ getIcon(noti.type) }}</div>
            <div class="noti-content">
              <p class="noti-msg">{{ noti.message }}</p>
              <span class="noti-date">{{ formatDate(noti.createdAt) }}</span>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <button class="floating-btn" @click="toggleAlarm">
      <span class="bell-icon">🔔</span>
      <span v-if="notifications.length > 0" class="badge-dot"></span>
    </button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { db, auth } from '@/firebase/config';
import { collection, query, where, getDocs, orderBy } from 'firebase/firestore';

const isOpen = ref(false);
const notifications = ref([]);
const loading = ref(true);

const toggleAlarm = () => {
  isOpen.value = !isOpen.value;
};

const fetchNotifications = async () => {
  const user = auth.currentUser;
  if (!user) {
    loading.value = false;
    return;
  }
  try {
    const q = query(
      collection(db, 'notifications'),
      where('targetUserId', '==', user.uid),
      orderBy('createdAt', 'desc')
    );
    const snapshot = await getDocs(q);
    notifications.value = snapshot.docs.map(doc => ({
      id: doc.id, ...doc.data()
    }));
  } catch (error) {
    console.error('알림 로딩 실패:', error);
  } finally {
    loading.value = false;
  }
};

const getIcon = (type) => {
  if (type === 'chat') return '💬';
  if (type === 'join') return '✅';
  return '📢';
};

const formatDate = (ts) => {
  if (!ts) return '';
  const date = ts.toDate ? ts.toDate() : new Date(ts);
  return new Intl.DateTimeFormat('ko-KR', {
    month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit'
  }).format(date);
};

onMounted(() => {
  fetchNotifications();
});
</script>

<style scoped>
/* ▼▼▼ [핵심 수정] 위치: 중앙 배너 글씨 바로 오른쪽 ▼▼▼ */
.alarm-widget-container {
  position: absolute; 
  /* 높이는 글자 위치 쯤으로 조정 (badge 높이 고려) */
  top: 80px;         
  /* 중앙 정렬 기준점 */
  left: 50%;
  /* 중앙에서 오른쪽으로 260px 이동 (글씨 옆에 붙도록) */
  transform: translateX(260px); 
  z-index: 99;
  font-family: 'Pretendard', sans-serif;
}

/* 모바일에서는 잘릴 수 있으므로 우측 상단 고정으로 변경 */
@media (max-width: 768px) {
  .alarm-widget-container {
    position: fixed;
    top: 20px;
    right: 20px;
    left: auto;
    transform: none;
  }
}

.floating-btn {
  width: 50px; height: 50px;
  border-radius: 50%;
  background-color: white; 
  color: #333;
  border: 1px solid #eee;
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.4rem;
  transition: transform 0.2s;
  position: relative;
}
.floating-btn:hover { transform: scale(1.05); background-color: #f8f9fa; }

.badge-dot {
  position: absolute; top: 10px; right: 12px;
  width: 8px; height: 8px;
  background: #ff3b30; border-radius: 50%; border: 1px solid white;
}

/* 패널이 버튼 아래로 열리도록 설정 */
.noti-panel {
  position: absolute;
  top: 60px; 
  right: 0;
  width: 320px;
  max-height: 450px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 5px 25px rgba(0,0,0,0.15);
  display: flex; flex-direction: column;
  overflow: hidden;
  border: 1px solid #eee;
}

.panel-header {
  padding: 15px;
  background: #f8f9fa;
  border-bottom: 1px solid #eee;
  display: flex; justify-content: space-between; align-items: center;
}
.panel-header h3 { margin: 0; font-size: 1rem; font-weight: bold; color: #333; }
.close-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; color: #999; }

.noti-list-scroll { overflow-y: auto; max-height: 380px; }

.noti-item {
  display: flex; align-items: flex-start;
  padding: 12px 15px;
  border-bottom: 1px solid #f1f3f5;
  cursor: pointer; transition: background 0.2s;
}
.noti-item:hover { background: #f8f9fa; }
.noti-item.read { opacity: 0.6; background: #fafafa; }

.noti-icon { margin-right: 10px; font-size: 1.2rem; min-width: 24px; }
.noti-content { flex: 1; }
.noti-msg { margin: 0 0 4px 0; font-size: 0.9rem; line-height: 1.3; color: #333; }
.noti-date { font-size: 0.75rem; color: #aaa; display: block; }

.empty-noti, .loading-text { padding: 2rem; text-align: center; color: #999; font-size: 0.9rem; }

.slide-fade-enter-active, .slide-fade-leave-active { transition: all 0.2s ease; }
.slide-fade-enter-from, .slide-fade-leave-to { opacity: 0; transform: translateY(-10px); }
</style>