// src/firebase/config.js
import { initializeApp } from "firebase/app";
import { getAuth } from "firebase/auth";
import { getFirestore } from "firebase/firestore";
import { getStorage } from "firebase/storage";

// .env 파일에 환경변수로 저장하는 것을 권장합니다.
const firebaseConfig = {
  apiKey: "AIzaSyBjSA7Ux5CtFzpegWMFcQG8KjY83uL73lg",
  authDomain: "studyconnect-c99ab.firebaseapp.com",
  projectId: "studyconnect-c99ab",
  storageBucket: "studyconnect-c99ab.firebasestorage.app",
  messagingSenderId: "442162175341",
  appId: "1:442162175341:web:c7dd97dfa3f37638144e64"
};

// Firebase 앱 초기화
const app = initializeApp(firebaseConfig);

// 각 서비스 export
const auth = getAuth(app);         // 인증 (로그인, 회원가입)
const db = getFirestore(app);      // Firestore (데이터베이스)
const storage = getStorage(app);   // Storage (파일, 이미지 업로드)

export { auth, db, storage };