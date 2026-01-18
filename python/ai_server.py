from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import firebase_admin
from firebase_admin import credentials, firestore
import numpy as np
from sentence_transformers import SentenceTransformer, util
from rank_bm25 import BM25Okapi

# 1. Firebase 초기화
try:
    # 이미 초기화되어 있으면 건너뛰기
    app_firebase = firebase_admin.get_app()
except ValueError:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()
app = FastAPI()

# 2. CORS 설정
origins = ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. 전역 변수 (데이터 캐싱용)
model = None
cached_data = []
doc_embeddings = None
bm25 = None

# 서버 시작 시 실행# 서버 시작 시 모델과 데이터를 로드하는 함수
# main.py의 startup_event 함수 전체 교체

@app.on_event("startup")
async def startup_event():
    global model, cached_data, doc_embeddings, bm25
    
    print("🚀 AI 모델 로딩 중... (시간이 좀 걸립니다)")
    model = SentenceTransformer('snunlp/KR-SBERT-V40K-klueNLI-augSTS')
    
    print("🔥 Firestore 데이터 가져오는 중...")
    docs = db.collection('studies').stream()
    
    # 🔥 [핵심] DB의 영어 카테고리를 한글로 바꿔주는 사전
    category_map = {
        "major": "전공 심화",
        "liberal-arts": "교양 인문",
        "certificate": "자격증",
        "language": "어학 외국어", # '외국어' 키워드 추가로 강화
        "coding": "코딩 프로그래밍", # '프로그래밍' 키워드 추가
        "job": "취업 면접",
        "etc": "기타"
    }

    raw_data = []
    for doc in docs:
        data = doc.to_dict()
        if 'tags' in data and isinstance(data['tags'], list) and len(data['tags']) > 0:
            # 영어 카테고리(language)를 한글(어학 외국어)로 변환
            # DB에 없는 키라면 원래 값 그대로 사용
            raw_cat = data.get('category', '')
            korean_category = category_map.get(raw_cat, raw_cat)

            raw_data.append({
                "id": doc.id,
                "title": data.get('title', '제목 없음'),
                "tags": data['tags'],
                "status": data.get('status', 'recruiting'),
                "category": raw_cat, # 결과 반환용은 원본 유지
                "region": data.get('region', ''),
                "search_text": f"{korean_category} {data.get('title', '')} {' '.join(data['tags'])}" # 학습용 텍스트
            })
            
    cached_data = raw_data
    
    # ... (위쪽 생략) ...

    if len(cached_data) > 0:
        print(f"📊 {len(cached_data)}개 스터디 데이터 임베딩 생성 중...")
        
        # 학습용 텍스트 리스트 생성
        vector_corpus = [item["search_text"] for item in cached_data]
        
        # 🔥🔥🔥 [이 줄을 꼭 추가해주세요!] 🔥🔥🔥
        print(f"👀 [확인용] AI가 학습하는 첫번째 데이터: {vector_corpus[0]}") 
        # ----------------------------------------------------

        doc_embeddings = model.encode(vector_corpus, convert_to_tensor=True)
        
        bm25_corpus = [item["tags"] for item in cached_data]
# ... (아래 생략) ...
        print("✅ 준비 완료!")
    else:
        print("⚠️ Firestore에 스터디 데이터가 없거나 tags 필드가 비어있습니다.")

# 4. [수정됨] Vue에서 보내는 형식에 맞춘 데이터 모델
class MatchRequest(BaseModel):
    query: str      # Vue에서 보내는 변수명과 일치시킴
    top_k: int = 5

# 5. 추천 로직
@app.post("/recommend")
async def recommend(req: MatchRequest):
    global cached_data, doc_embeddings, bm25
    
    if not cached_data or bm25 is None:
        return {"results": []}
        
    query = req.query
    
    # 1. 의미(Vector) 점수 계산 (0.0 ~ 1.0)
    # SBERT가 "영어"와 "토익"의 거리를 계산해주는 값입니다.
    query_embedding = model.encode(query, convert_to_tensor=True)
    vector_scores = util.cos_sim(query_embedding, doc_embeddings)[0].cpu().numpy()
    
    # 2. 토큰화
    tokenized_query = query.split()
    
    results_list = []

    for i, item in enumerate(cached_data):
        item_tags = item['tags']
        base_vector_score = float(vector_scores[i]) 
        
        final_score = 0.0
        match_type = "Vector (의미)"

        # (A) 완전 일치 (Priority 1)
        is_exact_match = any(q_word in item_tags for q_word in tokenized_query)
        
        # (B) 부분 일치 (Priority 2)
        is_partial_match = any((q_word in t) or (t in q_word) for t in item_tags for q_word in tokenized_query)

        if is_exact_match:
            # [90점 이상] 키워드가 똑같으면 무조건 최상위
            final_score = 0.9 + (base_vector_score * 0.1)
            match_type = "Exact (완전일치)"
            
        elif is_partial_match:
            # [70점 이상] 키워드가 포함되면 상위권
            final_score = 0.7 + (base_vector_score * 0.2)
            match_type = "Keyword (부분일치)"
            
        else:
            # 🔥 [여기가 핵심 수정] 의미 매칭 (Priority 3)
            # 기존에는 점수를 깎았지만, 이제는 AI가 판단한 점수를 '그대로' 씁니다.
            # "토익" <-> "영어"의 유사도가 0.6이라면 -> 60점 그대로 부여!
            final_score = base_vector_score
            match_type = "Vector (의미)"

        # 너무 뚱딴지같은 결과(유사도 15% 미만)만 제외하고 다 보여줌
        if final_score < 0.15:
            continue

        results_list.append({
            "id": item['id'],
            "title": item['title'],
            "tags": item['tags'],
            "score": round(final_score, 4),
            "match_type": match_type,
            "category": item['category'],
            "status": item['status'],
            "region": item['region']
        })

    # 점수순 정렬
    results_list.sort(key=lambda x: x["score"], reverse=True)
    final_results = results_list[:req.top_k]
        
    return {"results": final_results}