import { ref, computed } from 'vue';
import { defineStore } from 'pinia';
import { auth } from '@/firebase/config'; // Firebase 설정
import { onAuthStateChanged } from 'firebase/auth';

// 'auth' 스토어를 정의합니다.
export const useAuthStore = defineStore('auth', () => {
  // 1. 상태 (State)
  const user = ref(null); // Firebase 사용자 객체 (uid, email, displayName 등)
  const isAuthReady = ref(false); // 인증 상태 로드가 완료되었는지 여부

  // 2. 게터 (Getters) - computed로 표현
  // 로그인 여부를 반환합니다.
  const isLoggedIn = computed(() => !!user.value);
  // 사용자의 UID를 반환합니다.
  const uid = computed(() => user.value?.uid || null);

  // 3. 액션 (Actions) - 함수
  // (setUser는 onAuthStateChanged 콜백에서 사용됩니다)
  const setUser = (newUser) => {
    user.value = newUser;
  };

  // 인증 상태 로드 완료
  const setAuthReady = () => {
    isAuthReady.value = true;
  };

  // 4. Firebase 인증 상태 리스너
  // 이 함수가 앱이 시작될 때 '단 한 번' 실행되어야 합니다.
  const listenToAuthChanges = () => {
    return new Promise((resolve) => {
      // onAuthStateChanged는 로그인, 로그아웃, 앱 첫 로드 시
      // Firebase의 인증 상태가 바뀔 때마다 자동으로 호출됩니다.
      onAuthStateChanged(auth, (firebaseUser) => {
        if (firebaseUser) {
          // 사용자가 로그인함
          setUser(firebaseUser);
        } else {
          // 사용자가 로그아웃함
          setUser(null);
        }
        
        // 인증 상태 확인이 완료되었음을 알림
        // (앱이 로드되자마자 로그인/로그아웃 상태를 명확히 알 수 있음)
        setAuthReady(true);
        resolve(firebaseUser);
      });
    });
  };

  return {
    user,
    isAuthReady,
    isLoggedIn,
    uid,
    setUser, // (선택적)
    listenToAuthChanges // (main.js에서 호출할 함수)
  };
});