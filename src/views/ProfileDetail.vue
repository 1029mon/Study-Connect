<template>
  <div class="profile-detail-page">
    
    <header class="page-header">
      <button class="back-btn" @click="$router.back()">←</button>
      <h2>프로필 상세 정보</h2>
    </header>

    <div v-if="loading" class="loading-state">
      <div class="spinner"></div>
      <p>정보를 불러오는 중...</p>
    </div>

    <div v-else class="profile-container">
      
      <div class="profile-header-card">
        <div class="avatar-large">
          {{ userInitial }}
        </div>
        <h3 class="user-name">{{ editForm.displayName }}</h3>
        <p class="user-email">{{ user.email }}</p>
      </div>

      <form @submit.prevent="saveProfile" class="detail-form">
        
        <div class="form-group">
          <label>이름 (실명)</label>
          <div class="input-wrapper">
            <input 
              type="text" 
              v-model="editForm.realName" 
              disabled 
              class="disabled-input"
            />
            <span class="lock-icon">🔒</span>
          </div>
          <p class="help-text">실명은 개명 외에는 수정이 불가능합니다.</p>
        </div>

        <div class="form-group">
          <label>닉네임</label>
          <input 
            type="text" 
            v-model="editForm.displayName" 
            :disabled="!isEditing" 
            placeholder="활동할 닉네임을 입력하세요"
          />
        </div>

        <div class="form-group">
          <label>이메일 인증 여부</label>
          <div class="verified-badge" :class="{ verified: user.isVerified }">
            <span class="icon">{{ user.isVerified ? '✅' : '❌' }}</span>
            <span>{{ user.isVerified ? '인증 완료' : '미인증' }}</span>
          </div>
        </div>

        <div class="form-row">
          <div class="form-group half">
            <label>학과</label>
            <input 
              type="text" 
              v-model="editForm.department" 
              :disabled="!isEditing" 
            />
          </div>
          <div class="form-group half">
            <label>학년</label>
            <input 
              type="text" 
              v-model="editForm.grade" 
              :disabled="!isEditing" 
            />
          </div>
        </div>

        <div class="form-group">
          <label>매너 온도</label>
          <div class="manner-bar-container">
            <div class="manner-score">
              🌡️ {{ user.score || 36.5 }}℃
            </div>
            <div class="progress-bg">
              <div 
                class="progress-fill" 
                :style="{ width: getMannerWidth(user.score) + '%' }"
                :class="getMannerColor(user.score)"
              ></div>
            </div>
          </div>
        </div>

        <div class="form-group">
          <label>한 줄 소개</label>
          <textarea 
            v-model="editForm.bio" 
            :disabled="!isEditing" 
            placeholder="나를 표현하는 한 마디를 적어보세요."
            rows="3"
          ></textarea>
        </div>

        <div class="action-buttons">
          <button v-if="!isEditing" type="button" class="btn-edit" @click="startEditing">
            정보 수정하기
          </button>
          
          <template v-else>
            <button type="button" class="btn-cancel" @click="cancelEditing">취소</button>
            <button type="submit" class="btn-save" :disabled="saving">
              {{ saving ? '저장 중...' : '저장 완료' }}
            </button>
          </template>
        </div>

      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { useRouter } from 'vue-router';
import { db, auth } from '@/firebase/config';
import { doc, getDoc, updateDoc } from 'firebase/firestore';
import { updateProfile } from 'firebase/auth'; // Auth 프로필 업데이트용
import { useAuthStore } from '@/store/auth';

const router = useRouter();
const authStore = useAuthStore();

const user = ref({});
const loading = ref(true);
const saving = ref(false);
const isEditing = ref(false);

// 수정 폼 데이터
const editForm = ref({
  realName: '',    // DB의 'nickname' (실명 - 양준모)
  displayName: '', // DB의 'displayName' (닉네임 - 양준모띠)
  department: '',
  grade: '',
  bio: ''
});

// 사용자 이니셜 (닉네임 첫 글자)
const userInitial = computed(() => {
  return editForm.value.displayName ? editForm.value.displayName.charAt(0).toUpperCase() : '?';
});

onMounted(async () => {
  if (!authStore.isLoggedIn) {
    alert('로그인이 필요합니다.');
    router.replace('/login');
    return;
  }
  await fetchUserProfile();
});

const fetchUserProfile = async () => {
  try {
    const userDocRef = doc(db, 'users', authStore.uid);
    const userSnap = await getDoc(userDocRef);
    
    if (userSnap.exists()) {
      user.value = userSnap.data();
      
      // 🔥 [핵심 수정] DB 필드와 폼 데이터 매핑
      editForm.value = {
        // DB의 nickname 필드가 '실명(양준모)'
        realName: user.value.nickname || '', 
        
        // DB의 displayName 필드가 '닉네임(양준모띠)'
        displayName: user.value.displayName || '', 
        
        department: user.value.department || '',
        grade: user.value.grade || '',
        bio: user.value.bio || ''
      };
    }
  } catch (e) {
    console.error("프로필 로드 실패:", e);
  } finally {
    loading.value = false;
  }
};

const startEditing = () => {
  isEditing.value = true;
};

const cancelEditing = () => {
  if (confirm('수정을 취소하시겠습니까? 변경사항이 저장되지 않습니다.')) {
    isEditing.value = false;
    // 폼 초기화 (DB 값으로 원복)
    editForm.value = {
      realName: user.value.nickname || '', 
      displayName: user.value.displayName || '',
      department: user.value.department || '',
      grade: user.value.grade || '',
      bio: user.value.bio || ''
    };
  }
};

const saveProfile = async () => {
  if (!editForm.value.displayName.trim()) return alert('닉네임을 입력해주세요.');
  
  saving.value = true;
  try {
    const userDocRef = doc(db, 'users', authStore.uid);
    
    // 1. Firestore DB 업데이트
    await updateDoc(userDocRef, {
      displayName: editForm.value.displayName, // 닉네임 업데이트
      // nickname: editForm.value.realName,    // 실명은 업데이트 하지 않음 (필요 시 주석 해제)
      department: editForm.value.department,
      grade: editForm.value.grade,
      bio: editForm.value.bio
    });

    // 2. Firebase Auth 프로필도 함께 업데이트 (중요: 다른 페이지 동기화 위해)
    if (auth.currentUser) {
      await updateProfile(auth.currentUser, {
        displayName: editForm.value.displayName
      });
      // 스토어 상태도 갱신
      authStore.setUser(auth.currentUser);
    }

    // 로컬 상태 업데이트
    user.value = { 
      ...user.value, 
      displayName: editForm.value.displayName, 
      department: editForm.value.department,
      grade: editForm.value.grade,
      bio: editForm.value.bio
    };
    
    alert('프로필이 저장되었습니다.');
    isEditing.value = false;
  } catch (e) {
    console.error("저장 실패:", e);
    alert('저장 중 오류가 발생했습니다.');
  } finally {
    saving.value = false;
  }
};

// 매너 온도 UI
const getMannerWidth = (score) => {
  if (!score) return 36.5; 
  return Math.min(100, Math.max(0, score)); 
};

const getMannerColor = (score) => {
  if (score >= 80) return 'hot';
  if (score >= 50) return 'warm';
  return 'normal';
};
</script>

<style scoped>
/* 기존 스타일 유지 + 일부 수정 */
.profile-detail-page {
  max-width: 600px; margin: 0 auto; padding: 1.5rem; background: #f8f9fa; min-height: 100vh;
}

.page-header { display: flex; align-items: center; margin-bottom: 2rem; }
.back-btn { background: none; border: none; font-size: 1.2rem; cursor: pointer; margin-right: 10px; }
.page-header h2 { font-size: 1.4rem; font-weight: 700; color: #333; margin: 0; }

.profile-container { display: flex; flex-direction: column; gap: 1.5rem; }

/* 상단 프로필 카드 */
.profile-header-card {
  background: white; padding: 2rem; border-radius: 16px; text-align: center;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05); display: flex; flex-direction: column; align-items: center;
}
.avatar-large {
  width: 90px; height: 90px; background: #e3f2fd; color: #007bff; border-radius: 50%;
  display: flex; justify-content: center; align-items: center; font-size: 2.5rem; font-weight: bold; margin-bottom: 1rem;
}
.user-name { font-size: 1.4rem; font-weight: 700; margin: 0 0 5px 0; color: #333; }
.user-email { color: #888; font-size: 0.95rem; margin: 0; }

/* 상세 정보 폼 */
.detail-form { background: white; padding: 1.5rem; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }

.form-group { margin-bottom: 1.2rem; }
.form-row { display: flex; gap: 1rem; }
.form-group.half { flex: 1; }

label { display: block; font-size: 0.9rem; font-weight: 600; color: #555; margin-bottom: 0.5rem; }
input, textarea {
  width: 100%; padding: 0.8rem; border: 1px solid #ddd; border-radius: 8px; font-size: 1rem;
  box-sizing: border-box; transition: border-color 0.2s; font-family: inherit;
}
input:focus, textarea:focus { outline: none; border-color: #007bff; }
input:disabled, textarea:disabled { background: #f9f9f9; color: #666; border-color: #eee; }

/* 🔥 [추가] 읽기 전용 필드 스타일 */
.input-wrapper { position: relative; }
.disabled-input { background-color: #f1f3f5; color: #555; font-weight: bold; }
.lock-icon { position: absolute; right: 10px; top: 50%; transform: translateY(-50%); font-size: 0.9rem; }
.help-text { font-size: 0.75rem; color: #999; margin-top: 4px; }

/* 인증 배지 */
.verified-badge {
  display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px;
  background: #fbebee; color: #e74c3c; border-radius: 20px; font-size: 0.9rem; font-weight: 600;
}
.verified-badge.verified { background: #e6fffa; color: #00b894; }

/* 매너 온도 바 */
.manner-bar-container { margin-top: 5px; }
.manner-score { font-weight: bold; color: #007bff; margin-bottom: 5px; font-size: 1.1rem; }
.progress-bg { width: 100%; height: 10px; background: #eee; border-radius: 5px; overflow: hidden; }
.progress-fill { height: 100%; border-radius: 5px; transition: width 0.5s ease; }
.progress-fill.normal { background: #ffd32a; } /* 36.5도 근처 */
.progress-fill.warm { background: #ff793f; }   /* 50도 이상 */
.progress-fill.hot { background: #ff5252; }    /* 80도 이상 */

/* 하단 버튼 */
.action-buttons { display: flex; gap: 10px; margin-top: 2rem; }
.btn-edit, .btn-save {
  flex: 1; padding: 1rem; border-radius: 8px; border: none; font-weight: 700; font-size: 1rem; cursor: pointer;
}
.btn-edit { background: #007bff; color: white; }
.btn-save { background: #2ecc71; color: white; }
.btn-save:disabled { background: #a5d6a7; }
.btn-cancel {
  flex: 0 0 30%; background: #f1f3f5; color: #495057; border: none; border-radius: 8px; font-weight: 600; cursor: pointer;
}

.loading-state { text-align: center; padding: 4rem; color: #888; }
.spinner {
  border: 4px solid #f3f3f3; border-top: 4px solid #007bff; border-radius: 50%;
  width: 30px; height: 30px; animation: spin 1s linear infinite; margin: 0 auto 10px;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
</style>