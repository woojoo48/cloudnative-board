# cloudnative-board

클라우드네이티브와 운영기술 최종 프로젝트. 프론트엔드·백엔드가 분리된 게시판을 로컬 쿠버네티스(kubeadm 단일 노드)에 배포한다.

## 구성

| 구성요소 | 기술 | 쿠버네티스 |
|---|---|---|
| 프론트엔드 | nginx 1.25 + HTML/JS | Deployment `board-frontend` (2개) + Service |
| 백엔드 | Flask 3 + gunicorn + psycopg2 | Deployment `board-backend` (2개) + Service |
| DB | PostgreSQL 14 | 노드(myserver01, 10.0.2.4)에 직접 설치 (강의 10주차 방식), 백엔드가 5432로 접속 |
| 외부 노출 | ingress-nginx | Ingress `board-ingress` (`/api` → 백엔드, `/` → 프론트엔드) |
| CI | GitHub Actions | main push 시 이미지 빌드·push, 매니페스트 태그 갱신 |
| CD | ArgoCD | UI에서 저장소 연결·앱 등록(강의 11주차 방식), `k8s/app` 감시, Manual Sync |

## API

| 메서드 | 경로 | 설명 |
|---|---|---|
| GET | `/api/posts` | 글 목록 |
| GET | `/api/posts/<id>` | 글 하나 |
| POST | `/api/posts` | 작성 `{"title", "content", "author"}` |
| PUT | `/api/posts/<id>` | 수정 `{"title", "content"}` |
| DELETE | `/api/posts/<id>` | 삭제 |
| GET | `/api/health` | 상태·버전 |

## 배포 (수동)

```bash
kubectl apply -f k8s/app/00-namespace.yaml
# DB 비밀번호는 저장소에 두지 않고 Secret으로 넣는다
kubectl -n board create secret generic board-db --from-literal=password=<DB_PASSWORD>
kubectl apply -f k8s/app/
```

## 폴더

```
frontend/            nginx 정적 페이지 + Dockerfile
backend/             Flask API + Dockerfile
k8s/app/             네임스페이스, 백엔드, 프론트엔드, 인그레스
k8s/argocd/          ArgoCD 설치 값 (my-values.yaml)
.github/workflows/   CI (빌드·push·태그 갱신)
```
