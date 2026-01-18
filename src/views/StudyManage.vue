<template>
  <div class="manage-page" v-if="study">
    <header class="manage-header">
      <button class="back-btn" @click="goBack">← 상세 페이지로 돌아가기</button>
      <h2>스터디 관리</h2>
    </header>

    <div class="manage-container">
      <!-- 상단 탭 -->
      <div class="tabs">
        <button 
          :class="{ active: currentTab === 'applicants' }" 
          @click="currentTab = 'applicants'"
        >
          신청자 관리 <span class="badge" v-if="pendingCount > 0">{{ pendingCount }}</span>
        </button>
        <button 
          :class="{ active: currentTab === 'settings' }" 
          @click="currentTab = 'settings'"
        >
          스터디 설정
        </button>
      </div>

      <!-- 탭 1: 신청자 및 멤버 관리 -->
      <section v-if="currentTab === 'applicants'" class="tab-content">
        
        <!-- 1. 대기 중인 신청 목록 -->
        <div class="section-block">
          <h3>📢 참여 신청 목록</h3>
          <p class="desc">신청을 수락하면 자동으로 스터디 멤버가 되며, 그룹 채팅방에 초대됩니다.</p>

          <div v-if="loadingApps" class="loading-box">목록을 불러오는 중...</div>
          
          <div v-else-if="applications.length === 0" class="empty-box">
            대기 중인 신청자가 없습니다.
          </div>

          <ul v-else class="app-list">
            <li v-for="app in applications" :key="app.id" class="app-card">
              <div class="app-info">
                <div class="app-header">
                  <span class="user-name">{{ app.displayName }}</span>
                  <span class="app-date">{{ formatDate(app.createdAt) }}</span>
                </div>
                <div class="app-msg">"{{ app.message }}"</div>
              </div>
              <div class="app-actions">
                <button class="btn-accept" @click="handleAccept(app)">수락</button>
                <button class="btn-reject" @click="rejectApplicant(app)">거절</button>
              </div>
            </li>
          </ul>
        </div>
        
        <hr class="divider">

        <!-- 2. 현재 참여 멤버 -->
        <div class="section-block">
          <h3>👥 현재 참여 멤버 ({{ study.currentMember }} / {{ study.maxMember }}명)</h3>
          
          <div v-if="loadingMembers" class="loading-text">
            멤버 정보를 불러오는 중...
          </div>

          <ul v-else class="member-list-vertical">
            <li v-for="member in memberDetails" :key="member.uid" class="member-row">
              <div class="member-avatar">
                {{ member.displayName.charAt(0) }}
              </div>
              <div class="member-info">
                <span class="member-name">
                  {{ member.displayName }}
                  <!-- 그룹장 표시 -->
                  <span v-if="member.isLeader" class="leader-badge">(그룹장)</span>
                </span>
                <span class="member-email">{{ member.email }}</span>
              </div>
            </li>
          </ul>
        </div>
      </section>

      <!-- 탭 2: 스터디 설정 -->
      <section v-if="currentTab === 'settings'" class="tab-content">
        <h3>⚙️ 스터디 정보 수정</h3>
        
        <form @submit.prevent="updateStudy">
          <!-- 모집 상태 -->
          <div class="form-group row">
            <label>모집 상태</label>
            <div class="radio-group">
              <label :class="{ checked: editForm.status === 'recruiting' }">
                <input type="radio" v-model="editForm.status" value="recruiting"> 모집 중
              </label>
              <label :class="{ checked: editForm.status === 'closed' }">
                <input type="radio" v-model="editForm.status" value="closed"> 모집 마감
              </label>
            </div>
          </div>

          <!-- 기본 정보 -->
          <div class="form-group">
            <label>스터디 제목</label>
            <input type="text" v-model="editForm.title" required />
          </div>

          <div class="form-group">
            <label>카테고리</label>
            <select v-model="editForm.category">
              <option value="major">전공 심화</option>
              <option value="liberal-arts">교양/인문</option>
              <option value="certificate">자격증</option>
              <option value="language">어학</option>
              <option value="coding">코딩/프로젝트</option>
              <option value="job">취업/면접</option>
              <option value="etc">기타</option>
            </select>
          </div>

          <!-- 일정 및 장소 -->
          <div class="form-group">
            <label>진행 기간</label>
            <div class="date-row">
              <input type="date" v-model="editForm.startDate" /> 
              <span>~</span>
              <input type="date" v-model="editForm.endDate" />
            </div>
          </div>

          <div class="form-group">
            <label>지역 / 장소</label>
            <input type="text" v-model="editForm.region" />
          </div>

          <!-- 태그 -->
          <div class="form-group">
            <label>태그 (엔터로 추가)</label>
            <div class="input-with-button">
              <input 
                type="text" 
                v-model="tagInput" 
                @keydown.enter.prevent="addTag" 
                placeholder="#태그 입력"
              />
              <button type="button" class="btn-add" @click="addTag">추가</button>
            </div>
            <div class="tags-display">
              <span v-for="(tag, idx) in editForm.tags" :key="idx" class="tag-badge">
                #{{ tag }} <span class="del-tag" @click="removeTag(idx)">×</span>
              </span>
            </div>
          </div>

          <div class="form-group">
            <label>스터디 소개</label>
            <textarea v-model="editForm.description" rows="5"></textarea>
          </div>

          <button type="submit" class="btn-save" :disabled="updating">
            {{ updating ? '저장 중...' : '변경사항 저장' }}
          </button>
        </form>
      </section>

    </div>
  </div>
  <div v-else class="loading-full">
    데이터를 불러오고 있습니다...
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { db } from '@/firebase/config';
import { 
  doc, getDoc, collection, query, where, getDocs, 
  updateDoc, arrayUnion, increment, addDoc, serverTimestamp 
} from 'firebase/firestore';
import { useAuthStore } from '@/store/auth';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const studyId = route.params.id;

// 상태 변수
const study = ref(null);
const applications = ref([]);
const memberDetails = ref([]); // 멤버 상세 정보 (닉네임 등)
const currentTab = ref('applicants');
const loadingApps = ref(false);
const loadingMembers = ref(false);
const updating = ref(false);

// 수정 폼 데이터
const editForm = ref({
  title: '',
  category: '',
  status: 'recruiting',
  startDate: '',
  endDate: '',
  region: '',
  tags: [],
  description: ''
});
const tagInput = ref('');

// 대기 중인 신청자 수
const pendingCount = computed(() => applications.value.length);

onMounted(async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요합니다.');
    router.replace('/login');
    return;
  }
  await fetchStudyAndCheckAuth();
  await fetchApplications();
  await fetchMemberDetails();
});

// 1. 스터디 정보 로드 및 권한 확인
const fetchStudyAndCheckAuth = async () => {
  try {
    const docSnap = await getDoc(doc(db, 'studies', studyId));
    if (!docSnap.exists()) {
      alert('존재하지 않는 스터디입니다.');
      router.back(); return;
    }
    const data = docSnap.data();
    if (data.authorId !== authStore.uid) {
      alert('스터디장만 접근할 수 있습니다.');
      router.back(); return;
    }
    study.value = { id: docSnap.id, ...data };
    
    // 폼 초기화
    editForm.value = {
      title: data.title,
      category: data.category,
      status: data.status,
      startDate: data.startDate,
      endDate: data.endDate,
      region: data.region,
      tags: [...(data.tags || [])],
      description: data.description
    };
  } catch (e) {
    console.error(e);
  }
};

// 2. 신청자 목록 로드
const fetchApplications = async () => {
  loadingApps.value = true;
  try {
    const q = query(
      collection(db, 'studies', studyId, 'applications'),
      where('status', '==', 'pending')
    );
    const snapshot = await getDocs(q);
    applications.value = snapshot.docs.map(doc => ({ id: doc.id, ...doc.data() }));
  } catch (e) {
    console.error("신청자 로드 실패", e);
  } finally {
    loadingApps.value = false;
  }
};

// 3. 멤버 상세 정보(닉네임 등) 로드
const fetchMemberDetails = async () => {
  if (!study.value?.members || study.value.members.length === 0) return;
  
  loadingMembers.value = true;
  
  try {
    const promises = study.value.members.map(async (uid) => {
      const userSnap = await getDoc(doc(db, 'users', uid));
      if (userSnap.exists()) {
        const userData = userSnap.data();
        return {
          uid: uid,
          displayName: userData.displayName || '알 수 없음',
          email: userData.email,
          isLeader: uid === study.value.authorId // 그룹장 여부 확인
        };
      }
      return null;
    });

    const results = await Promise.all(promises);
    memberDetails.value = results.filter(m => m !== null);
  } catch (e) {
    console.error("멤버 정보 로드 실패", e);
  } finally {
    loadingMembers.value = false;
  }
};

// --- 액션: 신청 수락 (핵심 로직) ---
const handleAccept = async (app) => {
  if (!confirm(`${app.displayName}님의 신청을 수락하시겠습니까?`)) return;
  
  try {
    // 1. 신청 상태 업데이트 (accepted)
    const appRef = doc(db, 'studies', studyId, 'applications', app.id);
    await updateDoc(appRef, { status: 'accepted' });

    // 2. 스터디 멤버 추가 및 인원 증가
    const studyRef = doc(db, 'studies', studyId);
    await updateDoc(studyRef, {
      members: arrayUnion(app.uid),
      currentMember: increment(1)
    });

    // ---------------------------------------------------------
    // 3. 채팅방 자동 생성 또는 초대 로직 (PDF 설계 반영)
    // ---------------------------------------------------------
    
    // 이 스터디의 그룹 채팅방이 있는지 확인
    const chatQuery = query(
      collection(db, 'chats'),
      where('studyId', '==', studyId),
      where('type', '==', 'group')
    );
    const chatSnapshot = await getDocs(chatQuery);

    if (!chatSnapshot.empty) {
      // A. 채팅방이 이미 존재함 -> 멤버 추가
      const chatDoc = chatSnapshot.docs[0];
      await updateDoc(chatDoc.ref, {
        members: arrayUnion(app.uid)
      });
      console.log('기존 채팅방에 멤버 초대 완료');
    } else {
      // B. 채팅방이 없음 -> 새로 생성 (나 + 신청자)
      await addDoc(collection(db, 'chats'), {
        type: 'group',
        studyId: studyId,
        studyTitle: study.value.title,
        members: [authStore.uid, app.uid],
        lastMessage: '스터디 그룹 채팅방이 생성되었습니다.',
        updatedAt: serverTimestamp()
      });
      console.log('새 그룹 채팅방 생성 완료');
    }
    // ---------------------------------------------------------

    alert('수락 완료! 채팅방에 초대되었습니다.');
    
    // UI 로컬 갱신 (새로고침 없이 반영)
    applications.value = applications.value.filter(item => item.id !== app.id);
    study.value.members.push(app.uid);
    study.value.currentMember++;
    
    // 멤버 리스트 다시 불러오기 (새 멤버 정보 표시)
    await fetchMemberDetails();

  } catch (e) {
    console.error("수락 처리 중 오류:", e);
    alert('처리 중 오류가 발생했습니다.');
  }
};

// --- 액션: 신청 거절 ---
const rejectApplicant = async (app) => {
  if (!confirm('정말 거절하시겠습니까?')) return;
  try {
    const appRef = doc(db, 'studies', studyId, 'applications', app.id);
    await updateDoc(appRef, { status: 'rejected' });
    
    alert('거절되었습니다.');
    applications.value = applications.value.filter(item => item.id !== app.id);
  } catch (e) {
    console.error(e);
  }
};

// --- 액션: 설정 저장 ---
const updateStudy = async () => {
  if (!editForm.value.title.trim()) return;
  updating.value = true;

  try {
    const studyRef = doc(db, 'studies', studyId);
    await updateDoc(studyRef, { ...editForm.value });
    alert('저장되었습니다.');
    study.value = { ...study.value, ...editForm.value };
  } catch (e) {
    console.error(e);
    alert('저장 실패: ' + e.message);
  } finally {
    updating.value = false;
  }
};

// 태그 관리
const addTag = () => {
  const val = tagInput.value.trim();
  if (val && !editForm.value.tags.includes(val)) {
    editForm.value.tags.push(val.replace(/^#/, ''));
    tagInput.value = '';
  }
};
const removeTag = (idx) => {
  editForm.value.tags.splice(idx, 1);
};

const goBack = () => router.push(`/studies/${studyId}`);
const formatDate = (ts) => {
  if (!ts) return '';
  return new Date(ts.toDate()).toLocaleDateString();
};
</script>

<style scoped>
.manage-page {
  background-color: #f4f7f6; min-height: 100vh; padding-bottom: 2rem;
}
.manage-header {
  background: white; padding: 1rem; display: flex; align-items: center; border-bottom: 1px solid #ddd;
}
.back-btn { background: none; border: none; font-size: 0.95rem; cursor: pointer; color: #666; margin-right: 1rem; font-weight: 600; }
.manage-header h2 { font-size: 1.2rem; margin: 0; font-weight: 700; }

.manage-container {
  max-width: 800px; margin: 2rem auto; background: white; border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05); overflow: hidden;
}

/* 탭 스타일 */
.tabs { display: flex; border-bottom: 1px solid #eee; }
.tabs button {
  flex: 1; padding: 1rem; background: #f9f9f9; border: none; font-weight: 600; color: #666; cursor: pointer;
  border-bottom: 3px solid transparent; transition: 0.2s;
}
.tabs button.active { background: white; color: #007bff; border-bottom-color: #007bff; }
.badge { background: #ff4757; color: white; font-size: 0.75rem; padding: 2px 6px; border-radius: 10px; margin-left: 5px; }

.tab-content { padding: 2rem; }
.section-block { margin-bottom: 2rem; }
.tab-content h3 { margin-top: 0; margin-bottom: 0.5rem; font-size: 1.2rem; }
.desc { color: #888; font-size: 0.9rem; margin-bottom: 1.5rem; }
.divider { border: 0; height: 1px; background: #eee; margin: 2rem 0; }

/* 신청자 리스트 */
.app-list { list-style: none; padding: 0; display: flex; flex-direction: column; gap: 1rem; }
.app-card {
  border: 1px solid #eee; border-radius: 8px; padding: 1rem; display: flex; justify-content: space-between; align-items: center;
}
.app-header { margin-bottom: 0.5rem; }
.user-name { font-weight: 700; font-size: 1.05rem; margin-right: 0.5rem; }
.app-date { font-size: 0.8rem; color: #999; }
.app-msg { color: #555; font-size: 0.95rem; background: #f8f9fa; padding: 0.5rem; border-radius: 6px; display: inline-block; }
.app-actions { display: flex; gap: 0.5rem; }
.app-actions button { padding: 0.5rem 1rem; border: none; border-radius: 6px; cursor: pointer; font-weight: 600; }
.btn-accept { background: #2ecc71; color: white; }
.btn-reject { background: #ff6b6b; color: white; }

/* 멤버 리스트 (세로형) */
.member-list-vertical {
  list-style: none; padding: 0; display: flex; flex-direction: column; gap: 0.8rem;
}
.member-row {
  display: flex; align-items: center; padding: 0.8rem; border-bottom: 1px solid #f1f1f1;
}
.member-row:last-child { border-bottom: none; }

.member-avatar {
  width: 42px; height: 42px; background-color: #e3f2fd; color: #007bff;
  border-radius: 50%; display: flex; justify-content: center; align-items: center;
  font-weight: 700; font-size: 1.1rem; margin-right: 1rem;
}
.member-info { display: flex; flex-direction: column; }
.member-name { font-weight: 700; font-size: 1rem; color: #333; display: flex; align-items: center; }
.member-email { font-size: 0.85rem; color: #888; }
.leader-badge {
  color: #007bff; font-size: 0.8rem; margin-left: 6px; font-weight: 600;
}

/* 설정 폼 */
.form-group { margin-bottom: 1.2rem; }
.form-group label { display: block; font-weight: 600; margin-bottom: 0.5rem; font-size: 0.95rem; }
.form-group input[type="text"], .form-group select, .form-group textarea, .form-group input[type="date"] {
  width: 100%; padding: 0.7rem; border: 1px solid #ddd; border-radius: 8px; box-sizing: border-box; font-family: inherit;
}
.radio-group { display: flex; gap: 1rem; }
.radio-group label {
  padding: 0.5rem 1rem; border: 1px solid #ddd; border-radius: 20px; cursor: pointer; font-size: 0.9rem; color: #555;
}
.radio-group label.checked { background: #e3f2fd; border-color: #007bff; color: #007bff; font-weight: 600; }
.radio-group input { display: none; }

.date-row { display: flex; align-items: center; gap: 0.5rem; }

.input-with-button { display: flex; gap: 0.5rem; }
.input-with-button input { flex: 1; }
.btn-add {
  background-color: #6c757d; color: white; border: none; padding: 0 1.2rem;
  border-radius: 8px; font-weight: 600; cursor: pointer; white-space: nowrap;
}
.btn-add:hover { background-color: #5a6268; }

.tags-display { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.8rem; }
.tag-badge { background: #f1f3f5; padding: 4px 10px; border-radius: 12px; font-size: 0.9rem; color: #333; }
.del-tag { margin-left: 5px; cursor: pointer; color: #999; }

.btn-save {
  width: 100%; padding: 1rem; background: #007bff; color: white; font-weight: 700; border: none; border-radius: 8px; cursor: pointer; margin-top: 1rem;
}
.btn-save:disabled { background: #ccc; }

.loading-full, .empty-box { text-align: center; padding: 3rem; color: #888; }
.loading-text { color: #888; padding: 1rem; }
</style>