<template>
  <div class="modal-overlay" @click.self="$emit('close-modal')">
    
    <div class="modal-content">
      <button class="close-button" @click="$emit('close-modal')">×</button>
      
      <h2>로그인</h2>
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label for="email">이메일</label>
          <input type="email" id="email" v-model="email" required>
        </div>
        <div class="form-group">
          <label for="password">비밀번호</label>
          <input type="password" id="password" v-model="password" required>
        </div>
        
        <div v-if="error" class="error-message">{{ error }}</div>
        
        <button type="submit" class="btn-submit" :disabled="loading">
          {{ loading ? '로그인 중...' : '로그인' }}
        </button>
      </form>
      
      <div class="signup-link">
        <p>계정이 없으신가요? 
          <router-link to="/signup" @click="$emit('close-modal')">
            회원가입
          </router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { auth } from '@/firebase/config';
import { signInWithEmailAndPassword } from 'firebase/auth';

const email = ref('');
const password = ref('');
const error = ref(null);
const loading = ref(false);

// [수정] 모달을 닫기 위해 emit을 정의합니다.
const emit = defineEmits(['close-modal']);

const handleLogin = async () => {
  error.value = null;
  loading.value = true;
  try {
    const res = await signInWithEmailAndPassword(auth, email.value, password.value);
    
    // 로그인 성공 시
    error.value = null;
    loading.value = false;
    emit('close-modal'); // 모달을 닫습니다. (App.vue의 onAuthStateChanged가 유저 상태 업데이트)
    
  } catch (err) {
    loading.value = false;
    // Firebase 에러 코드에 따라 친절한 메시지 표시
    switch (err.code) {
      case 'auth/user-not-found':
        error.value = '등록되지 않은 이메일입니다.';
        break;
      case 'auth/wrong-password':
        error.value = '비밀번호가 올바르지 않습니다.';
        break;
      default:
        error.value = '로그인에 실패했습니다. 이메일과 비밀번호를 확인해주세요.';
    }
  }
};
</script>

<style scoped>
/* 모달 배경 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
}

/* 모달 폼 */
.modal-content {
  background-color: white;
  padding: 2.5rem;
  border-radius: 12px;
  width: 100%;
  max-width: 420px;
  position: relative;
  box-shadow: 0 5px 15px rgba(0,0,0,0.3);
}

.close-button {
  position: absolute;
  top: 1rem;
  right: 1.5rem;
  background: none;
  border: none;
  font-size: 2rem;
  color: #aaa;
  cursor: pointer;
  line-height: 1;
}
.close-button:hover {
  color: #333;
}

h2 {
  text-align: center;
  font-size: 1.8rem;
  font-weight: 600;
  margin-bottom: 2rem;
}

.form-group {
  margin-bottom: 1.5rem;
}
.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}
.form-group input {
  width: 100%;
  padding: 0.75rem;
  font-size: 1rem;
  border: 1px solid #ccc;
  border-radius: 6px;
  box-sizing: border-box; /* 패딩이 너비를 밀어내지 않도록 */
}

.error-message {
  color: #e74c3c;
  background-color: #fbebee;
  padding: 0.75rem;
  border-radius: 6px;
  text-align: center;
  margin-bottom: 1rem;
}

.btn-submit {
  width: 100%;
  padding: 0.85rem;
  font-size: 1rem;
  font-weight: 600;
  border: none;
  background-color: #007bff;
  color: white;
  cursor: pointer;
  border-radius: 8px;
  transition: background-color 0.2s;
}
.btn-submit:disabled {
  background-color: #a0cfff;
  cursor: not-allowed;
}
.btn-submit:not(:disabled):hover {
  background-color: #0056b3;
}

.signup-link {
  text-align: center;
  margin-top: 1.5rem;
  font-size: 0.9rem;
}
.signup-link a {
  color: #007bff;
  font-weight: 500;
  text-decoration: none;
}
</style>