<template>
  <div class="login-page">
    <div class="login-form-container">
      <h2>로그인</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>이메일</label>
          <input type="email" v-model="email" required>
        </div>
        <div class="form-group">
          <label>비밀번호</label>
          <input type="password" v-model="password" required>
        </div>

        <div v-if="error" class="error-message">{{ error }}</div>

        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? '로그인 중...' : '로그인' }}
        </button>
      </form>
      
      <div class="links">
        <router-link :to="{ name: 'SignUp' }">회원가입</router-link> | 
        <a href="#" @click.prevent="resetPassword">비밀번호 찾기</a>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { auth, db } from '@/firebase/config';
import { signInWithEmailAndPassword, sendPasswordResetEmail, signOut } from 'firebase/auth';
import { doc, updateDoc } from 'firebase/firestore';

const email = ref('');
const password = ref('');
const error = ref(null);
const loading = ref(false);
const router = useRouter();

const handleLogin = async () => {
  error.value = null;
  loading.value = true;

  try {
    // 1. 일단 로그인 시도 (아이디/비번 맞는지 확인)
    const res = await signInWithEmailAndPassword(auth, email.value, password.value);
    const user = res.user;

    // 2. [핵심] 이메일 인증 링크를 눌렀는지 확인
    if (user.emailVerified) {
      // (1) 인증 완료된 상태 -> DB 업데이트 및 로그인 성공 처리
      
      // Firestore의 isVerified 필드를 true로 변경 (최초 1회만 해도 되지만, 매번 해도 무방)
      await updateDoc(doc(db, 'users', user.uid), {
        isVerified: true
      });

      console.log("로그인 성공!");
      router.push({ name: 'StudyList' }); // 메인 화면으로 이동

    } else {
      // (2) 인증 안 된 상태 -> 로그인 차단 및 로그아웃 시키기
      await signOut(auth); // 로그인 된 걸 다시 취소함
      error.value = '이메일 인증이 완료되지 않았습니다.\n메일함의 인증 링크를 클릭해주세요.';
      loading.value = false;
    }

  } catch (err) {
    loading.value = false;
    console.error(err);
    switch (err.code) {
      case 'auth/user-not-found':
      case 'auth/wrong-password':
      case 'auth/invalid-credential':
        error.value = '이메일 또는 비밀번호가 올바르지 않습니다.';
        break;
      case 'auth/too-many-requests':
        error.value = '접속 시도가 너무 많습니다. 잠시 후 다시 시도해주세요.';
        break;
      default:
        error.value = '로그인 실패: ' + err.message;
    }
  }
};

// (추가 기능) 비밀번호 찾기 이메일 보내기
const resetPassword = async () => {
  if (!email.value) {
    alert('이메일을 입력하고 눌러주세요.');
    return;
  }
  try {
    await sendPasswordResetEmail(auth, email.value);
    alert('비밀번호 재설정 메일을 보냈습니다.');
  } catch (err) {
    alert('메일 전송 실패: ' + err.message);
  }
};
</script>

<style scoped>
/* SignUp.vue와 비슷한 스타일 */
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  height: calc(100vh - 64px);
  background-color: #f4f7f6;
}
.login-form-container {
  background-color: white;
  padding: 2.5rem;
  border-radius: 12px;
  width: 100%;
  max-width: 400px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
h2 {
  text-align: center;
  margin-bottom: 1.5rem;
}
.form-group {
  margin-bottom: 1.2rem;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}
.form-group input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  box-sizing: border-box;
}
.btn-submit {
  width: 100%;
  padding: 0.9rem;
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
  margin-top: 1rem;
}
.error-message {
  color: #e74c3c;
  background-color: #fbebee;
  padding: 0.8rem;
  border-radius: 6px;
  text-align: center;
  margin-bottom: 1rem;
  white-space: pre-wrap; /* 줄바꿈 허용 */
}
.links {
  margin-top: 1.5rem;
  text-align: center;
  font-size: 0.9rem;
}
.links a {
  color: #666;
  text-decoration: none;
  margin: 0 5px;
}
</style>