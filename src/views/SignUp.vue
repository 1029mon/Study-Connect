<template>
  <div class="signup-page">
    <div class="signup-form-container">
      <h2>회원가입</h2>
      <p class="subtitle">스터디 커넥트는 안전한 커뮤니티를 위해<br>학교 이메일 인증을 필수로 하고 있습니다.</p>
      
      <form @submit.prevent="handleSignUp">
        <div class="form-group">
          <label for="email">학교 이메일</label>
          <input 
            type="email" 
            id="email" 
            v-model="email" 
            placeholder="example@hs.ac.kr" 
            required
          >
          <small class="form-text">반드시 본인의 학교 이메일 주소를 입력해주세요.</small>
        </div>

        <div class="form-group">
          <label for="password">비밀번호</label>
          <input 
            type="password" 
            id="password" 
            v-model="password" 
            placeholder="6자리 이상 입력" 
            required
          >
        </div>
        
        <div class="form-group">
          <label for="passwordConfirm">비밀번호 확인</label>
          <input 
            type="password" 
            id="passwordConfirm" 
            v-model="passwordConfirm" 
            :class="{ 'input-error': passwordConfirm && password !== passwordConfirm }"
            required
          >
          
          <div v-if="passwordConfirm">
            <small v-if="password !== passwordConfirm" class="mismatch-msg">
              비밀번호가 일치하지 않습니다.
            </small>
            <small v-else class="match-msg">
              비밀번호가 일치합니다.
            </small>
          </div>
        </div>

        <hr class="divider">

        <div class="form-group">
          <label for="department">학과 (전공)</label>
          <input 
            type="text" 
            id="department" 
            v-model="department" 
            required
          >
        </div>

        <div class="form-group">
          <label for="grade">학년</label>
          <input 
            type="text" 
            id="grade" 
            v-model="grade" 
            required
          >
        </div>

        <div class="form-group">
          <label for="displayName">닉네임</label>
          <input 
            type="text" 
            id="displayName" 
            v-model="displayName" 
            required
          >
        </div>
        
        <div v-if="error" class="error-message">{{ error }}</div>
        
        <button 
          type="submit" 
          class="btn-submit" 
          :disabled="loading || (passwordConfirm && password !== passwordConfirm)"
        >
          {{ loading ? '가입 처리 중...' : '인증 이메일 받고 가입하기' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { auth, db } from '@/firebase/config';
import { createUserWithEmailAndPassword, sendEmailVerification, updateProfile } from 'firebase/auth';
import { doc, setDoc } from 'firebase/firestore';

const email = ref('');
const password = ref('');
const passwordConfirm = ref('');
const displayName = ref(''); 
const department = ref('');     
const grade = ref('');

const error = ref(null);
const loading = ref(false);
const router = useRouter();

const SCHOOL_EMAIL_DOMAIN = '@hs.ac.kr'; 

const handleSignUp = async () => {
  error.value = null;
  loading.value = true;

  // --- 유효성 검사 ---
  
  // 1. 비밀번호 일치 여부 재확인
  if (password.value !== passwordConfirm.value) {
    error.value = '비밀번호가 일치하지 않습니다.';
    loading.value = false; return;
  }

  // 2. 이메일 도메인 확인
  if (!email.value.endsWith(SCHOOL_EMAIL_DOMAIN)) {
    error.value = `이메일은 반드시 '${SCHOOL_EMAIL_DOMAIN}' 도메인이어야 합니다.`;
    loading.value = false; return;
  }
  
  // 3. 닉네임 길이 확인
  if (displayName.value.trim().length < 2) {
    error.value = '닉네임은 2자 이상 입력해주세요.';
    loading.value = false; return;
  }

  // 4. 학과/학년 입력 확인
  if (!department.value.trim() || !grade.value.trim()) {
    error.value = '학과와 학년을 모두 입력해주세요.';
    loading.value = false; return;
  }

  try {
    // 1. Authentication 유저 생성
    const res = await createUserWithEmailAndPassword(auth, email.value, password.value);
    const user = res.user;

    // 2. Auth 프로필 업데이트
    await updateProfile(user, { displayName: displayName.value });
    
    // 3. Firestore DB 저장
    const userData = {
      uid: user.uid,
      email: user.email,
      displayName: displayName.value,
      department: department.value,
      grade: grade.value,
      
      photoURL: "",             
      isVerified: false,        
      score: 36.5,              
      interests: [],            
      bookmarks: [],            
      region: "",               
      preferredDay: "",         
      fcmToken: "",             
      createdAt: new Date()     
    };

    await setDoc(doc(db, 'users', user.uid), userData);

    // 4. 인증 이메일 발송
    await sendEmailVerification(user);

    loading.value = false;
    alert(`[${email.value}]로 인증 메일을 발송했습니다.\n메일함을 확인해주세요.`);
    
    await auth.signOut();
    router.push({ name: 'Home' });

  } catch (err) {
    loading.value = false;
    console.error(err);
    switch (err.code) {
      case 'auth/email-already-in-use':
        error.value = '이미 가입된 이메일입니다.'; break;
      case 'auth/weak-password':
        error.value = '비밀번호는 6자리 이상이어야 합니다.'; break;
      default:
        error.value = '회원가입 실패: ' + err.message;
    }
  }
};
</script>

<style scoped>
.signup-page {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 3rem 1rem;
  background-color: #f4f7f6;
  min-height: calc(100vh - 64px);
}
.signup-form-container {
  background-color: white;
  padding: 2.5rem;
  border-radius: 12px;
  width: 100%;
  max-width: 500px;
  border: 1px solid #e0e0e0;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

h2 {
  text-align: center;
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 0.75rem;
}
.subtitle {
  text-align: center;
  font-size: 0.95rem;
  color: #666;
  margin-bottom: 2rem;
  line-height: 1.5;
}

.divider {
  border: 0;
  height: 1px;
  background: #eee;
  margin: 1.5rem 0;
}

.form-group {
  margin-bottom: 1.2rem;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  font-size: 0.95rem;
  color: #333;
}
.form-group input {
  width: 100%;
  padding: 0.75rem;
  font-size: 1rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-sizing: border-box;
  transition: border-color 0.2s;
}
.form-group input:focus {
  border-color: #007bff;
  outline: none;
}
/* 비밀번호 불일치 시 입력창 테두리 빨간색 */
.input-error {
  border-color: #e74c3c !important;
}

/* 안내 메시지 스타일 */
.form-text {
  font-size: 0.8rem;
  color: #888;
  margin-top: 0.3rem;
  display: block;
}
.mismatch-msg {
  color: #e74c3c; /* 빨간색 */
  font-size: 0.85rem;
  margin-top: 0.3rem;
  display: block;
}
.match-msg {
  color: #2ecc71; /* 초록색 */
  font-size: 0.85rem;
  margin-top: 0.3rem;
  display: block;
}

.error-message {
  color: #e74c3c;
  background-color: #fbebee;
  border: 1px solid #fadbd8;
  padding: 0.75rem;
  border-radius: 8px;
  text-align: center;
  font-size: 0.9rem;
  margin-bottom: 1rem;
}

.btn-submit {
  width: 100%;
  padding: 0.9rem;
  font-size: 1rem;
  font-weight: 600;
  border: none;
  background-color: #007bff;
  color: white;
  cursor: pointer;
  border-radius: 8px;
  margin-top: 0.5rem;
  transition: background-color 0.2s;
}
.btn-submit:disabled {
  background-color: #a0cfff;
  cursor: not-allowed;
}
.btn-submit:not(:disabled):hover {
  background-color: #0056b3;
}
</style>