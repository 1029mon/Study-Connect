<template>
  <div class="chat-layout">
    <div class="chat-room-page">
      
      <header class="chat-header">
        <button class="back-btn" @click="$router.back()">←</button>
        <div class="header-info">
          <h3 class="room-name">{{ chatTitle }}</h3>
          <span class="member-status">멤버 {{ memberCount }}명</span>
        </div>
        <button class="menu-btn" @click="openDrawer">☰</button>
      </header>

      <div class="messages-container" ref="messageContainer">
        <div v-if="messages.length === 0" class="no-messages">
          <p>대화를 시작해보세요! 👋</p>
        </div>

        <div 
          v-else
          v-for="msg in messages" 
          :key="msg.id" 
          :class="['message-row', msg.senderId === myUid ? 'my-msg' : 'other-msg']"
        >
          <span v-if="msg.senderId !== myUid" class="sender-name">
            {{ msg.senderName }}
          </span>

          <div class="msg-content-wrapper">
            <div class="bubble">
              {{ msg.text }}
            </div>
            <span class="timestamp">{{ formatTime(msg.createdAt) }}</span>
          </div>
        </div>
      </div>

      <div class="input-area">
        <input 
          v-model="newMessage" 
          type="text" 
          placeholder="메시지를 입력하세요..." 
          @keyup.enter="sendMessage"
          :disabled="sending"
        />
        <button class="send-btn" @click="sendMessage" :disabled="!newMessage.trim()">
          전송
        </button>
      </div>

      <div v-if="isDrawerOpen" class="drawer-overlay" @click="closeDrawer">
        <div class="drawer-content" @click.stop>
          <div class="drawer-header">
            <h4>대화상대</h4>
            <button class="close-drawer-btn" @click="closeDrawer">✕</button>
          </div>

          <ul class="member-list">
            <li v-for="member in roomMembers" :key="member.uid" class="member-item">
              <div class="member-profile">
                <div class="avatar-circle">
                  {{ member.name.charAt(0) }}
                </div>
                <div class="member-info">
                  <span class="member-name">
                    {{ member.name }}
                    <span v-if="member.uid === myUid" class="me-badge">(나)</span>
                  </span>
                </div>
              </div>

              <button 
                v-if="member.uid !== myUid" 
                class="btn-dm"
                @click="startOneOnOneChat(member)"
              >
                1:1 대화
              </button>
            </li>
          </ul>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, onUnmounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router'; // router 추가
import { db } from '@/firebase/config';
import { 
  collection, doc, getDoc, getDocs, addDoc, updateDoc, 
  query, orderBy, onSnapshot, serverTimestamp, where 
} from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const myUid = computed(() => authStore.user?.uid);
const chatId = route.params.id;

// 상태 변수
const chatTitle = ref('로딩 중...');
const memberCount = ref(0);
const messages = ref([]);
const newMessage = ref('');
const messageContainer = ref(null);
const sending = ref(false);

// ✅ [추가] 사이드바 및 멤버 관련 상태
const isDrawerOpen = ref(false);
const roomMembers = ref([]); 

let unsubscribe = null;

onMounted(async () => {
  // 1. 채팅방 정보 가져오기
  try {
    const chatDocRef = doc(db, 'chats', chatId);
    const chatDocSnap = await getDoc(chatDocRef);
    
    if (chatDocSnap.exists()) {
      const data = chatDocSnap.data();
      chatTitle.value = data.studyTitle || data.title || '채팅방'; // 필드명 안전장치
      const memberIds = data.members || [];
      memberCount.value = memberIds.length;

      // ✅ [추가] 멤버 ID 목록으로 상세 정보 미리 가져오기 (사이드바용)
      fetchMemberDetails(memberIds);
    }
  } catch (e) {
    console.error("채팅방 정보 로드 실패", e);
  }

  // 2. 실시간 메시지 구독
  const q = query(
    collection(db, 'chats', chatId, 'messages'),
    orderBy('createdAt', 'asc')
  );

  unsubscribe = onSnapshot(q, (snapshot) => {
    messages.value = snapshot.docs.map(doc => ({
      id: doc.id,
      ...doc.data()
    }));
    scrollToBottom();
  });
});

onUnmounted(() => {
  if (unsubscribe) unsubscribe();
});

// ✅ [추가] 멤버 상세 정보 가져오기 함수
const fetchMemberDetails = async (memberIds) => {
  if (!memberIds || memberIds.length === 0) return;
  
  const membersData = [];
  
  // 모든 멤버의 정보를 비동기로 가져옵니다.
  const promises = memberIds.map(async (uid) => {
    try {
      const userDoc = await getDoc(doc(db, 'users', uid));
      if (userDoc.exists()) {
        const uData = userDoc.data();
        return {
          uid: uid,
          name: uData.displayName || '알 수 없음',
          // email, photoURL 등 필요시 추가
        };
      } else {
        return { uid: uid, name: '정보 없음' };
      }
    } catch (e) {
      console.error(e);
      return { uid: uid, name: 'Error' };
    }
  });

  roomMembers.value = await Promise.all(promises);
};

// 메시지 전송
const sendMessage = async () => {
  if (!newMessage.value.trim()) return;
  sending.value = true;
  const textToSend = newMessage.value;

  try {
    await addDoc(collection(db, 'chats', chatId, 'messages'), {
      text: textToSend,
      senderId: myUid.value,
      senderName: authStore.user?.displayName || '익명',
      readBy: [myUid.value],
      createdAt: serverTimestamp()
    });

    const chatDocRef = doc(db, 'chats', chatId);
    await updateDoc(chatDocRef, {
      lastMessage: textToSend,
      updatedAt: serverTimestamp()
    });

    newMessage.value = '';
    scrollToBottom();
  } catch (e) {
    console.error("메시지 전송 실패", e);
  } finally {
    sending.value = false;
  }
};

const scrollToBottom = async () => {
  await nextTick();
  if (messageContainer.value) {
    messageContainer.value.scrollTop = messageContainer.value.scrollHeight;
  }
};

const formatTime = (timestamp) => {
  if (!timestamp) return '';
  const date = timestamp.toDate ? timestamp.toDate() : new Date(timestamp); 
  return date.toLocaleTimeString('ko-KR', { hour: '2-digit', minute: '2-digit' });
};

// ✅ [추가] 사이드바 제어 함수
const openDrawer = () => { isDrawerOpen.value = true; };
const closeDrawer = () => { isDrawerOpen.value = false; };

// ✅ [추가] 1:1 채팅 시작 함수 (핵심 로직)
const startOneOnOneChat = async (targetUser) => {
  if (!confirm(`${targetUser.name}님과 1:1 대화를 하시겠습니까?`)) return;

  try {
    // 1. 이미 존재하는 1:1 방이 있는지 확인
    // Firestore 쿼리 제약으로 인해, 'dm' 타입이면서 내가 포함된 방을 먼저 다 가져옵니다.
    const q = query(
      collection(db, 'chats'),
      where('type', '==', 'dm'),
      where('members', 'array-contains', myUid.value)
    );
    
    const querySnapshot = await getDocs(q);
    let existingChatId = null;

    // 결과 중에서 상대방(targetUser.uid)도 포함된 방을 찾습니다.
    querySnapshot.forEach((doc) => {
      const data = doc.data();
      if (data.members.includes(targetUser.uid)) {
        existingChatId = doc.id;
      }
    });

    if (existingChatId) {
      // 이미 방이 있으면 거기로 이동
      isDrawerOpen.value = false; // 사이드바 닫기
      // 현재 페이지와 같은 컴포넌트지만 ID만 바뀌므로 push
      router.push({ name: 'ChatRoom', params: { id: existingChatId } });
      
      // (중요) 라우터 이동 후 데이터를 다시 로드해야 하므로, 
      // 실제로는 watch(route)를 쓰거나 페이지를 강제 리로드하는 로직이 필요할 수 있습니다.
      // Vue Router는 같은 컴포넌트간 이동 시 onMounted가 다시 실행되지 않을 수 있습니다.
      // 이를 해결하기 위해 아래와 같이 창을 닫고 약간의 딜레이를 줍니다.
      setTimeout(() => { window.location.href = `/chat/${existingChatId}`; }, 100);

    } else {
      // 방이 없으면 새로 생성
      const newChatRef = await addDoc(collection(db, 'chats'), {
        type: 'dm',
        members: [myUid.value, targetUser.uid],
        createdAt: serverTimestamp(),
        lastMessage: '대화가 시작되었습니다.',
        updatedAt: serverTimestamp(),
        title: `${authStore.user?.displayName}, ${targetUser.name}` // DM방 제목
      });

      isDrawerOpen.value = false;
      router.push({ name: 'ChatRoom', params: { id: newChatRef.id } });
      setTimeout(() => { window.location.href = `/chat/${newChatRef.id}`; }, 100);
    }

  } catch (error) {
    console.error("1:1 채팅 연결 실패:", error);
    alert('오류가 발생했습니다.');
  }
};
</script>

<style scoped>
/* 기존 스타일 유지 */
.chat-layout {
  background-color: #f0f2f5;
  height: calc(90dvh - 20px); /* 헤더/푸터 제외 높이 */
  display: flex;
  justify-content: center;
  align-items: center;
}


.chat-room-page { 
  display: flex; 
  flex-direction: column; 
  width: 100%;
  max-width: 500px;
  height: 100%;
  background-color: #fff; 
  box-shadow: 0 0 15px rgba(0,0,0,0.1);
  position: relative;
  border-left: 1px solid #e0e0e0;
  border-right: 1px solid #e0e0e0;
  overflow: hidden; /* 사이드바가 튀어나가지 않도록 */
}

/* 헤더 수정 */
.chat-header {
  background: white; 
  padding: 0.8rem 1rem; 
  border-bottom: 1px solid #eee; 
  display: flex; 
  align-items: center; 
  justify-content: space-between; /* 양쪽 정렬 */
  flex-shrink: 0;
}
/* 헤더 내부 레이아웃 */
.header-left { display: flex; align-items: center; gap: 10px; } /* 필요한 경우 래핑 */

.back-btn { background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #333; margin-right: 10px; }
.header-info { display: flex; flex-direction: column; flex: 1; } /* 중간 차지 */
.room-name { margin: 0; font-size: 1rem; font-weight: 700; color: #333; }
.member-status { font-size: 0.75rem; color: #2ecc71; font-weight: 600; }

/* ✅ [추가] 햄버거 메뉴 버튼 */
.menu-btn {
  background: none; border: none; font-size: 1.5rem; cursor: pointer; color: #333;
  padding: 0 5px;
}

/* 메시지 영역 */
.messages-container { 
  flex: 1; 
  overflow-y: auto; 
  padding: 1rem; 
  display: flex; 
  flex-direction: column; 
  gap: 10px; 
  background-color: #f9f9f9;
}
.no-messages { text-align: center; color: #999; margin-top: 2rem; }

/* 말풍선 스타일 (기존 유지) */
.message-row { display: flex; flex-direction: column; max-width: 70%; }
.message-row.my-msg { align-self: flex-end; align-items: flex-end; }
.message-row.other-msg { align-self: flex-start; align-items: flex-start; }
.sender-name { font-size: 0.8rem; color: #666; margin-bottom: 4px; margin-left: 2px; }
.msg-content-wrapper { display: flex; align-items: flex-end; gap: 6px; }
.my-msg .msg-content-wrapper { flex-direction: row-reverse; }
.bubble { padding: 10px 14px; border-radius: 16px; font-size: 0.95rem; line-height: 1.4; word-break: break-word; box-shadow: 0 1px 2px rgba(0,0,0,0.05); }
.other-msg .bubble { background: white; border: 1px solid #eee; border-top-left-radius: 2px; color: #333; }
.my-msg .bubble { background: #007bff; color: white; border-top-right-radius: 2px; }
.timestamp { font-size: 0.7rem; color: #aaa; min-width: 50px; white-space: nowrap; }
.my-msg .timestamp { text-align: right; }

/* 입력창 영역 */
.input-area {
  background: white; padding: 12px 16px; display: flex; gap: 10px; border-top: 1px solid #eee; flex-shrink: 0;
  padding-bottom: 12px; 
}
.input-area input { flex: 1; padding: 10px 16px; border-radius: 24px; border: 1px solid #ddd; background: #f8f9fa; outline: none; font-size: 0.95rem; }
.input-area input:focus { border-color: #007bff; background: white; }
.send-btn { background: #007bff; color: white; border: none; padding: 0 1.2rem; border-radius: 24px; font-weight: bold; cursor: pointer; transition: background 0.2s; white-space: nowrap; }
.send-btn:disabled { background: #ccc; cursor: default; }

/* ✅ [추가] 사이드바 (Drawer) 스타일 */
.drawer-overlay {
  position: absolute; top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0,0,0,0.5); z-index: 100;
  display: flex; justify-content: flex-end; /* 오른쪽 정렬 */
}

.drawer-content {
  width: 70%; /* 화면의 70% 차지 */
  height: 100%;
  background: white;
  box-shadow: -2px 0 10px rgba(0,0,0,0.2);
  display: flex; flex-direction: column;
  animation: slideIn 0.3s ease-out; /* 슬라이드 효과 */
}

@keyframes slideIn {
  from { transform: translateX(100%); }
  to { transform: translateX(0); }
}

.drawer-header {
  padding: 1rem; border-bottom: 1px solid #eee; display: flex; justify-content: space-between; align-items: center;
}
.drawer-header h4 { margin: 0; font-size: 1.1rem; color: #333; }
.close-drawer-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; color: #999; }

.member-list { list-style: none; padding: 1rem; margin: 0; overflow-y: auto; flex: 1; }
.member-item { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }

.member-profile { display: flex; align-items: center; gap: 10px; }
.avatar-circle {
  width: 40px; height: 40px; background: #eee; border-radius: 50%;
  display: flex; justify-content: center; align-items: center;
  font-weight: bold; color: #555;
}
.member-name { font-size: 0.95rem; font-weight: 500; color: #333; }
.me-badge { font-size: 0.75rem; color: #007bff; margin-left: 4px; font-weight: normal; }

.btn-dm {
  font-size: 0.75rem; padding: 6px 10px; border: 1px solid #007bff;
  background: white; color: #007bff; border-radius: 15px; cursor: pointer;
  transition: all 0.2s;
}
.btn-dm:hover { background: #007bff; color: white; }
</style>