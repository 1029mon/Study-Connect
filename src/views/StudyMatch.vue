.<template>
  <div class="match-page">
    <header class="match-header">
      <button class="back-btn" @click="$router.back()">← 뒤로가기</button>
      <h2>🤖 AI 스터디 매칭</h2>
    </header>

    <div class="match-container">
      
      <section class="input-section">
        <div class="robot-icon">🤖</div>
        <h3>어떤 스터디를 찾으시나요?</h3>
        <p class="subtitle">
          관심 분야를 적어주세요<br>
          AI가 내용을 분석해 가장 적합한 스터디를 찾아드립니다.
        </p>
        
        <div class="input-wrapper">
          <textarea 
            v-model="query" 
            placeholder="예: 파이썬, 토익, 자격증 "
            rows="4"
            @keydown.enter.ctrl="startMatching" 
          ></textarea>
          <button class="btn-match" @click="startMatching" :disabled="loading">
            {{ loading ? '분석 중...' : '매칭 시작 ' }}
          </button>
        </div>
      </section>

      <div v-if="loading" class="loading-area">
        <div class="spinner"></div>
        <p>AI가 적합한 스터디를 찾고 있습니다...</p>
      </div>

      <section v-else-if="results.length > 0" class="result-section">
        <h3 class="result-title">
          매칭 결과 <span class="count">{{ results.length }}건</span>
        </h3>
        
        <div class="card-list">
          <div v-for="study in results" :key="study.id" class="match-card">
            
            <div class="score-badge" :class="getScoreColor(study.score)">
              일치도 {{ Math.round(study.score * 100) }}%
            </div>

            <div class="card-content">
              <h4 class="study-title">{{ study.title }}</h4>
              
              <div class="tags">
                <span v-for="tag in study.tags" :key="tag" class="tag">#{{ tag }}</span>
              </div>

              <div class="meta-info">
                <span>{{ study.region || '지역 미정' }}</span>
                <span class="divider">|</span>
                <span>{{ study.status === 'recruiting' ? '모집중' : '마감' }}</span>
                <span class="divider">|</span>
                <span class="match-type">{{ study.match_type }} 매칭</span>
              </div>
            </div>

            <button class="btn-detail" @click="goToDetail(study.id)">
              보러가기 ›
            </button>
          </div>
        </div>
      </section>

      <div v-else-if="searched && results.length === 0" class="no-result">
        <p>😢 조건에 맞는 스터디를 찾지 못했습니다.<br>내용을 조금 더 자세히 적어보세요.</p>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import axios from 'axios';

const router = useRouter();

// 상태 변수
const query = ref('');
const results = ref([]);
const loading = ref(false);
const searched = ref(false);

// 🔥 [중요] ngrok 주소를 여기에 넣으세요! (ngrok 켤 때마다 바뀜)
const AI_SERVER_URL = 'https://ungarnered-burt-noninterchangeably.ngrok-free.dev'; 

const startMatching = async () => {
  if (!query.value.trim()) {
    alert("원하는 스터디 내용을 입력해주세요.");
    return;
  }

  loading.value = true;
  searched.value = true;
  results.value = []; // 기존 결과 초기화

  try {
    // 파이썬 서버로 요청
    const res = await axios.post(`${AI_SERVER_URL}/recommend`, {
      query: query.value,
      top_k: 5
      }, {
        headers: {
          // 👇 이 헤더가 있어야 ngrok 경고 페이지를 무시하고 뚫고 지나갑니다!
          "ngrok-skip-browser-warning": "69420",
          "Content-Type": "application/json"
        }
      });
        

    results.value = res.data.results;
    console.log("AI 응답:", res.data);

  } catch (err) {
    console.error(err);
    alert("AI 서버 연결에 실패했습니다. (ngrok 주소를 확인해주세요)");
  } finally {
    loading.value = false;
  }
};

const goToDetail = (id) => {
  router.push(`/studies/${id}`);
};

const getScoreColor = (score) => {
  if (score >= 0.7) return 'high';
  if (score >= 0.5) return 'mid';
  return 'low';
};
</script>

<style scoped>
.match-page {
  background-color: #f0f2f5; min-height: 100vh;
}
.match-header {
  background: white; padding: 1rem; display: flex; align-items: center; justify-content: center;
  position: relative; border-bottom: 1px solid #ddd;
}
.back-btn {
  position: absolute; left: 1rem; background: none; border: none; font-size: 1rem; cursor: pointer; color: #666;
}
.match-header h2 { margin: 0; font-size: 1.2rem; font-weight: 700; }

.match-container {
  max-width: 600px; margin: 0 auto; padding: 1.5rem;
}

/* 입력 섹션 */
.input-section {
  background: white; padding: 2rem; border-radius: 16px; text-align: center;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05); margin-bottom: 2rem;
}
.robot-icon { font-size: 3rem; margin-bottom: 1rem; }
.input-section h3 { margin: 0 0 0.5rem 0; color: #333; }
.subtitle { color: #666; font-size: 0.9rem; margin-bottom: 1.5rem; line-height: 1.5; }

.input-wrapper { display: flex; flex-direction: column; gap: 10px; }
textarea {
  width: 100%; padding: 1rem; border: 1px solid #ddd; border-radius: 12px;
  font-size: 1rem; resize: vertical; font-family: inherit; box-sizing: border-box;
}
textarea:focus { outline: none; border-color: #5c6ac4; background: #f9faff; }

.btn-match {
  width: 100%; padding: 1rem; background: linear-gradient(135deg, #5c6ac4, #4e5ba6);
  color: white; border: none; border-radius: 12px; font-weight: bold; font-size: 1.1rem;
  cursor: pointer; transition: transform 0.1s;
}
.btn-match:active { transform: scale(0.98); }
.btn-match:disabled { background: #ccc; cursor: not-allowed; }

/* 로딩 */
.loading-area { text-align: center; padding: 2rem; color: #666; }
.spinner {
  border: 4px solid #f3f3f3; border-top: 4px solid #5c6ac4; border-radius: 50%;
  width: 30px; height: 30px; animation: spin 1s linear infinite; margin: 0 auto 1rem;
}
@keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }

/* 결과 리스트 */
.result-section { animation: slideUp 0.3s ease-out; }
@keyframes slideUp { from { transform: translateY(20px); opacity: 0; } to { transform: translateY(0); opacity: 1; } }

.result-title { font-size: 1.1rem; color: #333; margin-bottom: 1rem; display: flex; align-items: center; gap: 8px; }
.count { background: #e3f2fd; color: #007bff; font-size: 0.8rem; padding: 2px 8px; border-radius: 10px; }

.card-list { display: flex; flex-direction: column; gap: 1rem; }
.match-card {
  background: white; border-radius: 12px; padding: 1.2rem; position: relative;
  box-shadow: 0 2px 8px rgba(0,0,0,0.03); display: flex; justify-content: space-between; align-items: center;
  border: 1px solid white; transition: all 0.2s;
}
.match-card:hover { border-color: #5c6ac4; transform: translateY(-2px); }

.score-badge {
  position: absolute; top: -10px; left: 10px; font-size: 0.75rem; padding: 4px 8px;
  border-radius: 20px; color: white; font-weight: bold; box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}
.score-badge.high { background: #ff4757; } /* 70% 이상 빨강 */
.score-badge.mid { background: #2ecc71; } /* 50% 이상 초록 */
.score-badge.low { background: #ffa502; } /* 그 외 노랑 */

.card-content { flex: 1; margin-top: 5px; } /* 배지 공간 확보 */
.study-title { margin: 0 0 8px 0; font-size: 1.05rem; color: #333; }
.tags { display: flex; flex-wrap: wrap; gap: 5px; margin-bottom: 8px; }
.tag { background: #f1f3f5; color: #555; padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
.meta-info { font-size: 0.8rem; color: #888; display: flex; gap: 6px; align-items: center; }
.match-type { color: #5c6ac4; font-weight: 600; }
.divider { color: #ddd; }

.btn-detail {
  background: none; border: 1px solid #ddd; padding: 0.5rem 0.8rem; border-radius: 8px;
  cursor: pointer; font-size: 0.9rem; color: #555; white-space: nowrap; margin-left: 10px;
}
.btn-detail:hover { background: #f8f9fa; border-color: #ccc; }

.no-result { text-align: center; padding: 3rem; color: #888; background: white; border-radius: 12px; }
</style>