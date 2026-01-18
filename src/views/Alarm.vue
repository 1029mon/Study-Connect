<template>
  <div class="noti-page">
    <h2>🔔 알림함</h2>

    <div class="noti-list">
      <div v-if="notifications.length === 0" class="empty-noti">
        새로운 알림이 없습니다.
      </div>

      <div 
        v-for="noti in notifications" 
        :key="noti.id" 
        class="noti-item" 
        :class="{ 'read': noti.isRead }"
      >
        <div class="noti-icon">
          {{ getIcon(noti.type) }}
        </div>

        <div class="noti-content">
          <p class="noti-msg">{{ noti.message }}</p>
          <span class="noti-date">{{ formatDate(noti.createdAt) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';

// [데이터 예시] 
// 실제로는 Firestore의 'users/{uid}/notifications' 컬렉션에서 불러와야 합니다.
// 발표 시연을 위해 더미 데이터를 사용합니다.
const notifications = ref([
  { id: 1, type: 'chat', message: "'코딩 스터디'에 새 메시지가 도착했습니다.", createdAt: new Date(), isRead: false },
  { id: 2, type: 'join', message: "'알고리즘 정복' 스터디 참여가 승인되었습니다.", createdAt: new Date(Date.now() - 3600000), isRead: false },
  { id: 3, type: 'system', message: "Study Connect 가입을 환영합니다! 🎉", createdAt: new Date(Date.now() - 86400000), isRead: true },
]);

// 타입에 따라 아이콘 반환하는 헬퍼 함수
const getIcon = (type) => {
  if (type === 'chat') return '💬';
  if (type === 'join') return '✅';
  return '📢'; // 기본(system)
};

// 날짜 포맷팅
const formatDate = (date) => {
  return new Intl.DateTimeFormat('ko-KR', {
    month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit'
  }).format(date);
};
</script>

<style scoped>
.noti-page { padding: 1.5rem; max-width: 600px; margin: 0 auto; min-height: 100vh; background: #f8f9fa; }
h2 { font-size: 1.5rem; margin-bottom: 1.5rem; color: #333; }
.noti-item {
  display: flex; align-items: center; background: white; padding: 1rem;
  border-radius: 12px; margin-bottom: 0.8rem; box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  transition: opacity 0.2s;
}
/* 읽음 처리된 알림 스타일 (흐리게) */
.noti-item.read { opacity: 0.6; background: #f1f1f1; box-shadow: none; }

.noti-icon {
  width: 40px; height: 40px; background: #edf2f7; border-radius: 50%;
  display: flex; justify-content: center; align-items: center; font-size: 1.2rem; margin-right: 1rem; flex-shrink: 0;
}
.noti-content { flex: 1; }
.noti-msg { margin: 0 0 4px 0; font-size: 0.95rem; color: #333; line-height: 1.4; }
.noti-date { font-size: 0.75rem; color: #999; }
.empty-noti { text-align: center; margin-top: 3rem; color: #999; }
</style>