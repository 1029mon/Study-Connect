<template>
  <div id="app-layout">
    <header class="app-header">
      <nav class="navbar">
        <div class="nav-logo" >
          <span class="logo-blue" @click="$router.push('/')">STUDY</span>
          <span class="logo-black" @click="$router.push('/')"> CONNECT</span>
        </div>

        
        <div class="nav-center-links">
          <router-link to="/studies">그룹 찾기</router-link>
          <a href="#" @click="$router.push('/match')">그룹 매칭</a>
          <a href="#" @click.prevent="goCreateGroup">그룹 만들기</a>
        </div>
        
        
        <div class="nav-right-buttons">
          <template v-if="!authStore.isLoggedIn">
            <router-link to="/login" class="btn btn-outline">로그인</router-link>
            <router-link to="/signup" class="btn btn-primary">회원가입</router-link>
          </template>
          
          <template v-else>
            <router-link to="/chat">채팅</router-link>
            <router-link to="/mypage">마이페이지</router-link>
            <a href="#" @click.prevent="handleLogout" class="btn-logout">로그아웃</a>
          </template>
        </div>
      </nav>
    </header>

    <main class="main-content">
      <RouterView />
    </main>

    </div>
</template>

<script setup>
import { RouterLink, RouterView, useRouter } from 'vue-router';
import { useAuthStore } from '@/store/auth';
import { auth } from '@/firebase/config';
import { signOut } from 'firebase/auth';

// [삭제됨] ref와 LoginModal import 제거

const authStore = useAuthStore();
const router = useRouter();

// [삭제됨] showLoginModal 상태 제거

const requireLogin = () => {
  if (!auth.currentUser) {
    alert("로그인이 필요한 서비스입니다.");
    router.push("/login");
    return false;
  }
  return true;
};

const goCreateGroup = () => {
  if (!auth.currentUser) {
    alert("로그인이 필요한 서비스입니다.");
    router.push("/login");
    return;
  }
  router.push("/studies/create");
};

const handleLogout = async () => {
  try {
    await signOut(auth);
    // 로그아웃 후 홈으로 이동
    router.push({ name: 'Home' }); 
  } catch (error) {
    console.error('로그아웃 실패:', error);
  }
};
</script>

<style scoped>
/* [수정] 전체 레이아웃 */
#app-layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background-color: #f4f7f6; /* 페이지 기본 배경색 */
}

/* [수정] 상단 고정 헤더 래퍼 */
.app-header {
  position: sticky;
  top: 0;
  z-index: 100;
  width: 100%;
  background-color: #ffffff; /* [수정] 흰색 배경 */
  border-bottom: 2px solid #e0e0e0; /* [수정] 얇은 경계선 */
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
}

/* 네비게이션 바 (콘텐츠 정렬용) */
/* .navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  max-width: auto; 
  margin: 0 auto;
  padding: 0.7rem 1rem;
  height: 64px; /* [NEW] 고정 높이 
}*/
.navbar {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  padding: 0.7rem 1rem; /* 위아래 줄인 버전 */
  height: 64px;
}


/* 로고 */
.nav-logo {
  font-size: 2.2rem;
  font-weight: 1000; 
  text-decoration: none;
  color: #007bff;
  flex-shrink: 0;
}

.logo-blue {
  color: #007bff;
  font-weight: 1000;
  cursor: pointer;
}

.logo-black {
  color: #000000;
  font-weight: 1000;
    cursor: pointer;
}


/* 중앙 링크 */
.nav-center-links {
  font-size: 20px;
  display: flex;
  justify-content: center;
  gap: 2.5rem;
}
.nav-right-buttons {
  justify-self: end;
}

/* .nav-center-links {
  display: flex;
  gap: 2.5rem; /* [수정] 간격 조정 
}*/
.nav-center-links a {
  text-decoration: none;
  color: #555;
  font-weight: 500;
  transition: color 0.2s;
}
.nav-center-links a:hover,
.nav-center-links a.router-link-exact-active {
  color: #007bff; /* [수정] 활성/호버 색상 */
}

/* 오른쪽 버튼/링크 */
.nav-right-buttons {
  display: flex;
  align-items: center;
  gap: 0.75rem; /* [수정] 간격 조정 */
}
.nav-right-buttons a {
  text-decoration: none;
}
.btn-logout {
  color: #555;
  font-weight: 500;
  padding: 0.5rem 0.75rem;
}

/* [NEW] 버튼 스타일 */
.btn {
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-weight: 500;
  font-size: 0.9rem;
  transition: all 0.2s ease;
}
.btn-primary {
  background-color: #007bff;
  color: white;
  border: 1px solid #007bff;
}
.btn-primary:hover {
  background-color: #0056b3;
}
.btn-outline {
  background-color: transparent;
  color: #007bff;
  border: 1px solid #007bff;
}
.btn-outline:hover {
  background-color: #f0f7ff;
}

/* 메인 콘텐츠 */
.main-content {
  width: 100%;
  flex-grow: 1;
}
</style>