<template>
  <div class="chat-list-container">
    <header class="page-header">
      <h2>💬 채팅 목록</h2>
    </header>

    <!-- 탭 메뉴 -->
    <div class="tabs">
      <button 
        :class="{ active: currentTab === 'all' }" 
        @click="currentTab = 'all'"
      >
        전체
      </button>
      <button 
        :class="{ active: currentTab === 'group' }" 
        @click="currentTab = 'group'"
      >
        그룹 채팅
      </button>
      <button 
        :class="{ active: currentTab === 'dm' }" 
        @click="currentTab = 'dm'"
      >
        1:1 채팅
      </button>
    </div>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>채팅방을 불러오는 중...</p>
    </div>

    <div v-else-if="filteredChatRooms.length === 0" class="empty-state">
      <div class="empty-icon">📭</div>
      <p>
        {{ getEmptyMessage() }}
      </p>
      <!-- 디버깅용: 내 UID 표시 (나중에 지우셔도 됩니다) -->
      <p style="font-size: 0.8rem; color: #aaa; margin-top: 10px;">
        내 ID: {{ authStore.uid ? authStore.uid.slice(0, 10) + '...' : '로그인 안됨' }}
      </p>
      <router-link to="/studies" class="btn-find">스터디 찾으러 가기</router-link>
    </div>

    <div v-else class="chat-room-list">
      <div 
        v-for="room in filteredChatRooms" 
        :key="room.id" 
        class="chat-card"
        @click="enterChatRoom(room.id)"
      >
        <div class="room-icon" :class="room.type">
          {{ room.type === 'group' ? '👨‍👩‍👧‍👦' : '👤' }}
        </div>
        
        <div class="room-info">
          <div class="room-header">
            <h3 class="room-title">
              {{ room.studyTitle || '채팅방' }}
              <span v-if="room.type === 'dm'" class="dm-badge">1:1</span>
            </h3>
            <span class="time-ago">{{ formatTime(room.updatedAt) }}</span>
          </div>
          <p class="last-message">{{ room.lastMessage || '대화 내용이 없습니다.' }}</p>
        </div>

        <div class="arrow-icon">›</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { collection, query, where, getDocs } from 'firebase/firestore'; 
import { useAuthStore } from '@/store/auth';

const router = useRouter();
const authStore = useAuthStore();
const chatRooms = ref([]);
const loading = ref(true);
const currentTab = ref('all'); // 현재 선택된 탭 ('all', 'group', 'dm')

// 필터링된 채팅방 목록 (computed)
const filteredChatRooms = computed(() => {
  if (currentTab.value === 'all') return chatRooms.value;
  return chatRooms.value.filter(room => room.type === currentTab.value);
});

// 빈 상태 메시지
const getEmptyMessage = () => {
  if (currentTab.value === 'group') return '참여 중인 그룹 채팅이 없습니다.';
  if (currentTab.value === 'dm') return '참여 중인 1:1 채팅이 없습니다.';
  return '참여 중인 채팅방이 없습니다.';
};

onMounted(async () => {
  if (!authStore.isLoggedIn || !authStore.uid) {
    console.log("로그인 정보가 없습니다.");
    loading.value = false;
    return;
  }

  try {
    // orderBy 제거 (인덱스 에러 방지)
    const q = query(
      collection(db, 'chats'),
      where('members', 'array-contains', authStore.uid)
    );
    
    const snapshot = await getDocs(q);
    
    // 데이터 매핑
    const rooms = snapshot.docs.map(doc => ({
      id: doc.id,
      ...doc.data()
    }));

    // 자바스크립트에서 최신순 정렬
    rooms.sort((a, b) => {
      const timeA = a.updatedAt?.seconds || 0;
      const timeB = b.updatedAt?.seconds || 0;
      return timeB - timeA;
    });

    chatRooms.value = rooms;

  } catch (error) {
    console.error("채팅방 로딩 중 에러 발생:", error);
  } finally {
    loading.value = false;
  }
});

const enterChatRoom = (chatId) => {
  router.push(`/chat/${chatId}`);
};

const formatTime = (timestamp) => {
  if (!timestamp) return '';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp);
  const now = new Date();
  const isToday = date.toDateString() === now.toDateString();
  
  if (isToday) {
    return date.toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' });
  } else {
    return date.toLocaleDateString();
  }
};
</script>

<style scoped>
.chat-list-container {
  max-width: 600px; 
  margin: 0 auto; 
  padding: 1.5rem; 
  background: #f8f9fa; 
  min-height: 100vh;
}
.page-header h2 { 
  font-size: 1.5rem; 
  font-weight: 700; 
  color: #333; 
  margin-bottom: 1.5rem; 
}

/* 탭 스타일 */
.tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 1.5rem;
  border-bottom: 1px solid #ddd;
  padding-bottom: 10px;
}
.tabs button {
  border: none;
  background: none;
  font-size: 1rem;
  font-weight: 600;
  color: #888;
  cursor: pointer;
  padding: 8px 12px;
  border-radius: 20px;
  transition: all 0.2s;
}
.tabs button.active {
  color: white;
  background-color: #007bff;
}
.tabs button:hover:not(.active) {
  background-color: #eee;
}

/* 채팅 카드 스타일 */
.chat-room-list { display: flex; flex-direction: column; gap: 12px; }

.chat-card {
  display: flex; 
  align-items: center; 
  background: white; 
  padding: 1.2rem;
  border-radius: 16px; 
  cursor: pointer; 
  transition: transform 0.2s, box-shadow 0.2s;
  box-shadow: 0 2px 4px rgba(0,0,0,0.03);
}
.chat-card:hover { 
  transform: translateY(-2px); 
  box-shadow: 0 4px 12px rgba(0,0,0,0.08); 
}

.room-icon {
  width: 50px; 
  height: 50px; 
  border-radius: 12px;
  display: flex; 
  justify-content: center; 
  align-items: center; 
  font-size: 1.5rem; 
  margin-right: 15px;
  background: #e3f2fd; /* 기본 (그룹) */
}
.room-icon.dm {
  background: #e8f5e9; /* 1:1 채팅 배경색 다르게 */
}

.room-info { flex: 1; overflow: hidden; } 
.room-header { 
  display: flex; 
  justify-content: space-between; 
  align-items: center; 
  margin-bottom: 4px; 
}
.room-title { 
  font-size: 1rem; 
  font-weight: 700; 
  margin: 0; 
  color: #333; 
  display: flex;
  align-items: center;
  gap: 6px;
}
.dm-badge {
  font-size: 0.7rem;
  background-color: #4caf50;
  color: white;
  padding: 2px 6px;
  border-radius: 4px;
  font-weight: normal;
}

.time-ago { 
  font-size: 0.75rem; 
  color: #999; 
  white-space: nowrap; 
}
.last-message { 
  font-size: 0.85rem; 
  color: #666; 
  margin: 0; 
  white-space: nowrap; 
  overflow: hidden; 
  text-overflow: ellipsis; 
}
.arrow-icon { 
  font-size: 1.5rem; 
  color: #ccc; 
  margin-left: 10px; 
}

.loading-state, .empty-state {
  display: flex; 
  flex-direction: column; 
  align-items: center; 
  justify-content: center;
  height: 300px; 
  text-align: center; 
  color: #888;
}
.empty-icon { font-size: 3rem; margin-bottom: 1rem; }
.btn-find {
  margin-top: 1rem; 
  padding: 0.8rem 1.5rem; 
  background: #007bff; 
  color: white;
  border-radius: 8px; 
  text-decoration: none; 
  font-weight: bold;
}
.spinner {
  border: 4px solid #f3f3f3; 
  border-top: 4px solid #007bff; 
  border-radius: 50%; 
  width: 30px; 
  height: 30px; 
  animation: spin 1s linear infinite; 
  margin-bottom: 1rem;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>