#!/bin/bash
# 시연용 부하 스크립트: Grafana 그래프가 움직이도록 게시판 API를 반복 호출한다.
# 사용: bash load-test.sh [주소] [반복 횟수]
#   예) bash load-test.sh http://10.0.2.4:30080 200
B=${1:-http://10.0.2.4:30080}
N=${2:-200}
for i in $(seq 1 "$N"); do
  curl -s -o /dev/null "$B/api/posts"
  if [ $((i % 10)) -eq 0 ]; then
    ID=$(curl -s -X POST "$B/api/posts" -H 'Content-Type: application/json' \
      -d "{\"title\":\"부하 테스트 $i\",\"content\":\"load test\",\"author\":\"load\"}" \
      | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')
    curl -s -o /dev/null -X PUT "$B/api/posts/$ID" -H 'Content-Type: application/json' \
      -d "{\"title\":\"부하 테스트 $i (수정)\",\"content\":\"updated\"}"
    curl -s -o /dev/null -X DELETE "$B/api/posts/$ID"
    echo "$i / $N"
  fi
  curl -s -o /dev/null "$B/api/posts/999999"   # 404 응답도 섞는다
  sleep 0.2
done
echo done
