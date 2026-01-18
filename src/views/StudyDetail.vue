<template>
  <div class="study-detail-page" v-if="study">
    <div class="detail-container">
      
      <!-- 상단 헤더 영역 -->
      <header class="detail-header">
        <div class="header-top">
          <span class="category-badge">{{ categoryMap[study.category] || '기타' }}</span>
          <span class="status-badge" :class="study.status">
            {{ study.status === 'recruiting' ? '모집중' : '모집마감' }}
          </span>
        </div>
        
        <h1 class="study-title">{{ study.title }}</h1>
        
        <div class="meta-info">
          <div class="author-info">
            <span class="author-avatar">👤</span>
            <span class="author-name">{{ study.authorName }}</span>
            <span class="divider">|</span>
            <span class="created-at">{{ formatDate(study.createdAt) }}</span>
          </div>
          <div class="stats">
            <span> 조회 {{ study.views || 0 }}</span>
            <span> | </span>
            <span> 찜 {{ study.likes || 0 }}</span>
          </div>
        </div>
      </header>

      <hr class="divider-line" />

      <div class="content-body">
        <!-- 좌측 본문 -->
        <section class="main-section">
          <div class="description-box">
            {{ study.description }}
          </div>

          <div class="tags-section">
            <span v-for="tag in study.tags" :key="tag" class="tag-badge">#{{ tag }}</span>
          </div>
        </section>

        <!-- 우측 정보 사이드바 -->
        <aside class="info-sidebar">
          <div class="info-card">
            <div class="info-header">
              <h3>모집 요강</h3>
              <!-- 찜 버튼 (하트) -->
              <button class="btn-wish" @click="toggleLike" :class="{ active: isLiked }">
                {{ isLiked ? '♥ 찜 취소' : '♡ 찜하기' }}
              </button>
            </div>
            
            <div class="info-item">
              <span class="label">진행 방식</span>
              <span class="value">{{ typeMap[study.type] }}</span>
            </div>
            
            <div class="info-item">
              <span class="label">지역/장소</span>
              <span class="value">{{ study.region }}</span>
            </div>

            <div class="info-item">
              <span class="label">모집 인원</span>
              <span class="value accent">{{ study.currentMember }} / {{ study.maxMember }}명</span>
            </div>

            <div class="info-item">
              <span class="label">진행 기간</span>
              <span class="value">{{ study.startDate }} ~ {{ study.endDate }}</span>
            </div>

            <div class="schedule-box">
              <span class="label">📅 주간 일정</span>
              <ul>
                <li v-for="(sch, idx) in study.schedules" :key="idx">
                  {{ dayMap[sch.day] }}요일 {{ sch.startTime }}~{{ sch.endTime }}
                </li>
              </ul>
            </div>

            <!-- 액션 버튼 영역 -->
            <div class="action-buttons">
              <!-- 스터디장(작성자)일 경우 -->
              <template v-if="isAuthor">
                <button class="btn btn-primary btn-manage" @click="goToManage">
                  ⚙️ 스터디 관리 (신청자/설정)
                </button>
                <button class="btn btn-outline btn-delete" @click="deleteStudy">
                  스터디 삭제
                </button>
              </template>
              
              <!-- 일반 사용자일 경우 -->
              <template v-else>
                <button 
                  class="btn btn-primary btn-join" 
                  @click="handleApply" 
                  :disabled="study.status === 'closed' || isMember"
                >
                  {{ getJoinButtonText }}
                </button>
                <button class="btn btn-outline btn-chat" @click="handleChat">
                  💬 작성자와 문의 채팅
                </button>
              </template>
            </div>
          </div>
        </aside>
      </div>

      <!-- 하단 댓글 영역 -->
      <section class="comments-section">
        <h3>문의 및 댓글 ({{ comments.length }})</h3>
        
        <form @submit.prevent="addComment" class="comment-form" v-if="authStore.isLoggedIn">
          <textarea 
            v-model="newComment" 
            placeholder="스터디에 대해 궁금한 점을 남겨보세요."
            rows="3"
            required
          ></textarea>
          <button type="submit" :disabled="submitting">등록</button>
        </form>
        <div v-else class="login-plz">
          댓글을 작성하려면 로그인이 필요합니다.
        </div>

        <ul class="comment-list">
          <li v-for="comment in comments" :key="comment.id" class="comment-item">
            <div class="comment-header">
              <span class="writer-name">{{ comment.writerName }}</span>
              <span class="comment-date">{{ formatDateTime(comment.createdAt) }}</span>
            </div>
            <p class="comment-content">{{ comment.content }}</p>
          </li>
          <li v-if="comments.length === 0" class="no-comments">
            아직 작성된 댓글이 없습니다.
          </li>
        </ul>
      </section>

    </div>
  </div>
  
  <div v-else-if="loading" class="loading-state">
    불러오는 중...
  </div>
  <div v-else class="error-state">
    존재하지 않거나 삭제된 스터디입니다.
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { 
  doc, getDoc, collection, addDoc, query, orderBy, onSnapshot, 
  updateDoc, deleteDoc, Timestamp, increment, arrayUnion, arrayRemove, 
  setDoc, serverTimestamp 
} from 'firebase/firestore'; 
import { useAuthStore } from '@/store/auth';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const studyId = route.params.id;

// 상태 변수
const study = ref(null);
const comments = ref([]);
const newComment = ref('');
const loading = ref(true);
const submitting = ref(false);
const isLiked = ref(false); // 찜 여부 상태

// 매핑용 객체
const categoryMap = { major: '전공', 'liberal-arts': '교양', certificate: '자격증', language: '어학', coding: '코딩', job: '취업', etc: '기타' };
const typeMap = { online: '온라인', offline: '오프라인', hybrid: '혼합' };
const dayMap = { Mon: '월', Tue: '화', Wed: '수', Thu: '목', Fri: '금', Sat: '토', Sun: '일' };

// 권한 확인 computed
const isAuthor = computed(() => {
  return authStore.uid && study.value && authStore.uid === study.value.authorId;
});

const isMember = computed(() => {
  return authStore.uid && study.value?.members?.includes(authStore.uid);
});

const getJoinButtonText = computed(() => {
  if (study.value.status === 'closed') return '모집 마감';
  if (isMember.value) return '이미 참여 중입니다';
  return '참여 신청하기';
});

// --- 데이터 로드 ---
onMounted(async () => {
  try {
    const docRef = doc(db, 'studies', studyId);
    
    // 1. 조회수 증가 (새로고침 시마다 증가)
    await updateDoc(docRef, {
      views: increment(1)
    });

    // 2. 스터디 정보 가져오기
    const docSnap = await getDoc(docRef);
    if (docSnap.exists()) {
      study.value = { id: docSnap.id, ...docSnap.data() };
      
      // 3. 찜 여부 확인 (로그인 시)
      if (authStore.isLoggedIn) {
        await checkLikeStatus();
      }
    } else {
      study.value = null;
    }
  } catch (e) {
    console.error(e);
  } finally {
    loading.value = false;
  }

  // 댓글 리스너
  const q = query(collection(db, 'studies', studyId, 'comments'), orderBy('createdAt', 'desc'));
  onSnapshot(q, (snapshot) => {
    comments.value = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
  });
});

// 찜 상태 확인
const checkLikeStatus = async () => {
  try {
    const userRef = doc(db, 'users', authStore.uid);
    const userSnap = await getDoc(userRef);
    if (userSnap.exists()) {
      const bookmarks = userSnap.data().bookmarks || [];
      isLiked.value = bookmarks.includes(studyId);
    }
  } catch (e) {
    console.error("찜 상태 확인 실패", e);
  }
};

// --- 액션 함수들 ---

// 찜 토글 (핵심 기능)
const toggleLike = async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요합니다.');
    return;
  }

  const studyRef = doc(db, 'studies', studyId);
  const userRef = doc(db, 'users', authStore.uid);

  try {
    if (isLiked.value) {
      // 찜 취소
      await updateDoc(userRef, { bookmarks: arrayRemove(studyId) });
      await updateDoc(studyRef, { likes: increment(-1) });
      isLiked.value = false;
      study.value.likes = Math.max(0, (study.value.likes || 0) - 1);
    } else {
      // 찜 하기
      await updateDoc(userRef, { bookmarks: arrayUnion(studyId) });
      await updateDoc(studyRef, { likes: increment(1) });
      isLiked.value = true;
      study.value.likes = (study.value.likes || 0) + 1;
    }
  } catch (e) {
    console.error("찜 처리 실패", e);
    alert('오류가 발생했습니다.');
  }
};

// 댓글 등록
const addComment = async () => {
  if (!authStore.isLoggedIn) {
    alert('댓글 작성은 로그인 후 가능합니다.');
    router.push('/login'); 
    return;
  }
  
  if (!newComment.value.trim()) return;
  submitting.value = true;

  try {
    await addDoc(collection(db, 'studies', studyId, 'comments'), {
      content: newComment.value,
      writerId: authStore.uid,
      writerName: authStore.user.displayName,
      createdAt: Timestamp.now()
    });
    newComment.value = '';
    
    // 댓글 수 업데이트
    const studyRef = doc(db, 'studies', studyId);
    await updateDoc(studyRef, { commentCount: comments.value.length + 1 });
    
  } catch (e) {
    alert('댓글 작성 실패');
  } finally {
    submitting.value = false;
  }
};

// 관리 페이지 이동
const goToManage = () => {
  router.push({ name: 'StudyManage', params: { id: studyId } });
};

// 🔥 [1:1 채팅 시작 로직]
const handleChat = async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요한 서비스입니다.');
    router.push('/login'); 
    return;
  }

  const myUid = authStore.uid;
  const targetUid = study.value.authorId;

  // 1. 내 자신과의 채팅 방지
  if (myUid === targetUid) {
    alert('자기 자신과는 채팅할 수 없습니다.');
    return;
  }

  // 2. 1:1 채팅방 ID 생성 규칙: [uid1, uid2].sort().join('_')
  const members = [myUid, targetUid].sort();
  const dmChatId = `${members[0]}_${members[1]}`;

  try {
    // 3. 채팅방이 이미 있는지 확인 (직접 ID 조회)
    const chatDocRef = doc(db, 'chats', dmChatId);
    const chatDocSnap = await getDoc(chatDocRef);

    if (!chatDocSnap.exists()) {
      // 4. 없으면 새로 생성 (setDoc으로 ID 지정)
      await setDoc(chatDocRef, {
        type: 'dm', 
        studyId: null, 
        studyTitle: `${study.value.authorName}님과의 대화`,
        members: members,
        lastMessage: '대화가 시작되었습니다.',
        updatedAt: serverTimestamp()
      });
      console.log("새 DM 방 생성 완료:", dmChatId);
    }

    // 5. [핵심 수정] 라우터 이름과 params를 사용하여 이동
    router.push({ 
      name: 'ChatRoom', // router/index.js에서 ChatRoom을 연결할 이름
      params: { id: dmChatId } 
    });

  } catch (e) {
    console.error("채팅방 연결 실패:", e);
    alert("채팅방 연결 중 오류가 발생했습니다.");
  }
};

// 참여 신청
const handleApply = async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요한 서비스입니다.'); 
    router.push('/login'); 
    return;
  }
  
  const msg = prompt('스터디장에게 보낼 각오 한마디를 입력해주세요:');
  if (msg === null) return; // 취소

  try {
    await addDoc(collection(db, 'studies', studyId, 'applications'), {
      uid: authStore.uid,
      displayName: authStore.user.displayName,
      message: msg || '열심히 하겠습니다!',
      status: 'pending',
      createdAt: Timestamp.now()
    });
    alert('신청이 완료되었습니다! 스터디장의 승인을 기다려주세요.');
  } catch (e) {
    console.error(e);
    alert('신청 중 오류가 발생했습니다.');
  }
};

// 스터디 삭제
const deleteStudy = async () => {
  if (!confirm('정말 삭제하시겠습니까? 복구할 수 없습니다.')) return;
  await deleteDoc(doc(db, 'studies', studyId));
  router.replace('/studies');
};

// --- 유틸리티 ---
const formatDateTime = (ts) => {
  if (!ts) return '';
  const date = ts.toDate ? ts.toDate() : new Date(ts);
  return date.toLocaleString();
};

const formatDate = (ts) => {
  if (!ts) return '';
  const date = ts.toDate ? ts.toDate() : new Date(ts);
  return date.toLocaleDateString();
};
</script>

<style scoped>
/* 기존 스타일 유지 */
.study-detail-page {
  background-color: #f4f7f6;
  min-height: calc(100vh - 64px);
  padding: 2rem 1rem;
  display: flex;
  justify-content: center;
}
.detail-container {
  max-width: 1000px;
  width: 100%;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  padding: 2.5rem;
}

/* 헤더 */
.header-top { display: flex; gap: 0.5rem; margin-bottom: 1rem; }
.category-badge { background: #e3f2fd; color: #007bff; padding: 4px 10px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; }
.status-badge { padding: 4px 10px; border-radius: 20px; font-size: 0.85rem; font-weight: 600; }
.status-badge.recruiting { background: #e6fffa; color: #00b894; }
.status-badge.closed { background: #ffebee; color: #ff7675; }

.study-title { font-size: 2rem; font-weight: 700; color: #333; margin-bottom: 1rem; }

.meta-info { display: flex; justify-content: space-between; align-items: center; color: #666; font-size: 0.95rem; }
.author-info { display: flex; align-items: center; gap: 0.5rem; }
.divider { color: #ddd; }

.divider-line { border: 0; height: 1px; background: #eee; margin: 2rem 0; }

/* 본문 레이아웃 */
.content-body { display: flex; gap: 2.5rem; }
.main-section { flex: 1; }
.info-sidebar { width: 320px; flex-shrink: 0; }

@media (max-width: 768px) {
  .content-body { flex-direction: column; }
  .info-sidebar { width: 100%; }
}

/* 본문 스타일 */
.description-box {
  white-space: pre-wrap; line-height: 1.6; color: #444; font-size: 1.05rem; min-height: 200px; margin-bottom: 2rem;
}
.tags-section { display: flex; gap: 0.5rem; flex-wrap: wrap; }
.tag-badge { color: #007bff; background: #f8f9fa; padding: 0.4rem 0.8rem; border-radius: 8px; font-size: 0.9rem; }

/* 우측 정보 카드 */
.info-card {
  background: #f9f9f9; padding: 1.5rem; border-radius: 12px; border: 1px solid #eee;
  position: sticky; top: 80px;
}
.info-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; border-bottom: 2px solid #ddd; padding-bottom: 0.5rem; }
.info-header h3 { font-size: 1.1rem; margin: 0; }

/* 찜 버튼 스타일 */
.btn-wish {
  background: white; border: 1px solid #ff4757; color: #ff4757; 
  padding: 4px 10px; border-radius: 20px; font-size: 0.8rem; cursor: pointer; font-weight: 600;
  transition: all 0.2s;
}
.btn-wish:hover { background: #fff0f1; }
.btn-wish.active { background: #ff4757; color: white; }

.info-item { display: flex; justify-content: space-between; margin-bottom: 0.8rem; font-size: 0.95rem; }
.info-item .label { color: #666; }
.info-item .value { font-weight: 600; color: #333; text-align: right; }
.info-item .accent { color: #007bff; }

.schedule-box { background: #fff; padding: 1rem; border-radius: 8px; margin-top: 1rem; border: 1px solid #eee; }
.schedule-box .label { display: block; font-weight: 600; margin-bottom: 0.5rem; font-size: 0.9rem; }
.schedule-box ul { list-style: none; padding: 0; font-size: 0.9rem; color: #555; }
.schedule-box li { margin-bottom: 4px; }

/* 액션 버튼 */
.action-buttons { display: flex; flex-direction: column; gap: 0.8rem; margin-top: 1.5rem; }
.btn { width: 100%; padding: 0.8rem; border-radius: 8px; border: none; font-weight: 700; cursor: pointer; transition: 0.2s; }
.btn-primary { background: #007bff; color: white; }
.btn-primary:hover { background: #0056b3; }
.btn-manage { background: #2d3436; color: white; } /* 관리 버튼 색상 */
.btn-manage:hover { background: #636e72; }
.btn-outline { background: white; border: 1px solid #007bff; color: #007bff; }
.btn-outline:hover { background: #f0f7ff; }
.btn-delete { border-color: #e74c3c; color: #e74c3c; }
.btn-delete:hover { background: #fff5f5; }
.btn:disabled { background: #ccc; cursor: not-allowed; }

/* 댓글 섹션 */
.comments-section { margin-top: 3rem; border-top: 1px solid #eee; padding-top: 2rem; }
.comment-form textarea { width: 100%; padding: 1rem; border: 1px solid #ddd; border-radius: 8px; resize: vertical; margin-bottom: 0.5rem; font-family: inherit; }
.comment-form button { float: right; padding: 0.5rem 1.5rem; background: #333; color: white; border: none; border-radius: 6px; cursor: pointer; }
.comment-list { list-style: none; padding: 0; margin-top: 3rem; }
.comment-item { border-bottom: 1px solid #f1f1f1; padding: 1rem 0; }
.comment-header { display: flex; justify-content: space-between; margin-bottom: 0.5rem; font-size: 0.9rem; }
.writer-name { font-weight: 700; }
.comment-date { color: #888; }
.comment-content { color: #444; line-height: 1.5; white-space: pre-wrap; }
.no-comments, .login-plz { text-align: center; color: #888; padding: 2rem; }
.loading-state, .error-state { text-align: center; padding: 5rem; font-size: 1.2rem; color: #666; }
</style>