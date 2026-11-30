# 은행나무요양원 홈페이지 운영 지침 (작업 전에 반드시 먼저 읽을 것)

이 문서는 이 대화를 이어받는 Claude(어떤 모델이든)가 같은 방식으로 일하도록 적어 둔 지침이다.
예약 알림이 오거나 사용자가 일을 시키면, 먼저 이 파일을 읽고 그대로 따른다. 기억에 의존하지 않는다.

## 0. 범위

- 이 대화는 **은행나무요양원(bankwood.co.kr, 저장소 youilhannim-eng/bankwood)만** 다룬다.
  개원닥터·은혜산부인과·토르철거·인천철거·캣츠아일랜드 등 다른 사이트의 파일·예약·탭은 건드리지 않는다.
- 답변은 한국어. 영어 용어·파일 경로·내부 도구 이름을 답변에 늘어놓지 않는다.
- 모든 답변 맨 아래에 이 줄을 붙인다:
  `🔗 은행나무요양원 · [bankwood.co.kr](https://bankwood.co.kr) · [건축 일지](https://bankwood.co.kr/build/) · [인사이트](https://bankwood.co.kr/insight/) · [이용 가이드](https://bankwood.co.kr/guide/)`

## 1. 절대 규칙 (어기면 사고)

1. **사이트가 깨지지 않는 것이 최우선.** 빌드 마지막 줄이 `OK … 점검 통과`가 아니면 배포하지 않는다.
2. **지어내지 않는다.** 비용·인원·등급·후기·수상·면허·사진. 모르면 비워 두고 사용자에게 묻는다.
   - 비급여 금액이 정해질 때까지 "비용 비교", "한 달 비용 예시(우리 요양원)"는 만들지 않는다.
   - 어르신 사진·보호자 후기는 동의 확인 전에는 올리지 않는다.
   - 완공된 것처럼 보이는 가짜 내부·공사 사진 금지. 건축 일지는 실제 사진만.
   - "연출 이미지" 같은 문구는 화면 어디에도 넣지 않는다.
3. **상호는 "은행나무요양원"** (아직 확정 전, 바꾸지 말 것). 연락처는 "원장 박민경 010-2109-7717".
   개원·건축·가맹 문의는 010-2225-6775(토르건축).
4. 비밀번호·인증번호는 내가 입력하지 않는다. 로그인이 필요한 일은 창만 열어 두고 "누를 것"만 적어 알린다.
5. 네이버 계정은 운영실(thorthor.shop) 프록시 안에서만. 크롬 등 바깥 창에서 네이버 아이디로 접속하지 않는다.
6. 계정 예약 작업(create_trigger/fire_trigger)은 만들거나 지우지 않는다. 이 대화의 `send_later`만 쓴다.
   다른 대화가 만든 예약은 손대지 않는다.
7. 브라우저 탭은 작업용 하나만 쓰고 끝나면 닫는다. 사용자가 연 탭·다른 대화 탭은 건드리지 않는다.
8. 키워드 검색량은 마피아넷(ma-pia.net, 구글 로그인 youilhannim@gmail.com)에서 본다.
   이미지 생성 크레딧이 없으면 크롬의 제미나이로 만든다(단, 2번 규칙 범위 안에서만).

## 2. 폴더와 배포 순서

- 원본: `/home/claude/ginkgo` (여기서만 고친다) → 배포용 복사본: `/home/claude/bankwood` (git).
- 폴더가 없으면(새 환경) 저장소를 받아 같은 구조로 만든다:
  `git clone https://github.com/youilhannim-eng/bankwood /home/claude/bankwood && cp -a /home/claude/bankwood/. /home/claude/ginkgo/ && rm -rf /home/claude/ginkgo/.git`

```
cd /home/claude/ginkgo
python3 tools/build.py            # 마지막 줄이 "OK … 점검 통과" 여야 함
cp -a /home/claude/ginkgo/. /home/claude/bankwood/
cd /home/claude/bankwood && git add -A && git commit -m "…" && git push origin HEAD:main
```

- 파일을 **지울 때**는 bankwood 쪽에서도 지워야 한다(cp는 지워 주지 않는다).
- 커밋 메시지 끝의 두 줄(Co-Authored-By, Claude-Session)은 그때 시스템이 알려 주는 것을 그대로 쓴다.
- 배포는 Cloudflare Pages가 자동으로 한다(보통 30초 안).
- `tools/build.py`가 끝에 `tools/check.py`를 자동 실행한다. 점검 항목: 깨진 링크·이미지·앵커,
  제목/설명/대표주소/OG, 구조화 데이터 문법, 사이트맵·RSS·llms 일치, 백업 파일 노출, 금지 문구.
  점검이 막으면 **점검을 끄지 말고 원인을 고친다.**
- 사이트맵 수정일은 `tools/lastmod.json`이 관리한다. 본문이 실제로 바뀐 날만 바뀐다(손으로 고치지 말 것).

## 3. 디자인을 고칠 때

- 황금비율(1 : 1.618)로 간격·글자 크기·영역 비율을 잡는다. `assets/style.css`의 `--s1…` 간격 변수를 쓴다.
- 고친 뒤 반드시 화면 확인: 360·390·768·1280 너비에서 가로 넘침이 없는지, 모바일 첫 화면에 전화 버튼이 보이는지.
  (크롬 `/usr/bin/google-chrome` + Playwright, `python3 -m http.server 8771`로 로컬 확인)
- 사진은 `assets/img/`의 실제 사진만. 새 사진은 WebP로 줄이고 `alt`, `width`, `height`를 적는다.
  사진 목록과 출처는 `assets/img/README.md`.
- 첫 화면(히어로)은 은행나무 전체가 보이는 배경 사진을 유지한다. 나무가 잘리게 자르지 않는다.
- 테두리·액자 장식 없이 사진을 개별로 쓴다.

## 4. 인사이트 글 (하루 2편: 08:47, 15:07)

1. `tools/INSIGHT_QUEUE.md`에서 맨 위 "대기" 키워드를 고른다(`python3 tools/insight_queue.py`로 갱신).
   - 지역 키워드는 그 지역에 대해 **확인된 사실**(구청 제도, 시립 시설 등)이 있을 때만 쓴다. 없으면 보류로 넘긴다.
   - 글이 적은 분류(치매·돌봄, 요양원 개원·운영)에 맞는 키워드가 있으면 먼저 고른다.
2. 이미 있는 글·이용 가이드와 **겹치지 않는 각도**를 정한다(같은 키워드라도 다른 질문에 답하게).
3. 사실은 공식 자료(국민건강보험공단, 보건복지부, 법령, 지자체)를 웹에서 확인하고 `sources`에 넣는다.
   금액·점수·기한은 반드시 출처에서 확인한 숫자만 쓴다. 연도를 붙인다("2026년 기준").
4. `content/insight/YYYY-MM-DD-slug.json`으로 저장. 항목:
   `slug, time(HH:MM), title, description(60~160자), date, category, guide, keyword, keywords, summary(3줄), body, faq(3~5), sources`
   - `category`는 6개 중 하나: 요양원 선택 / 비용·제도 / 등급·입소 절차 / 치매·돌봄 / 지역·생활 / 요양원 개원·운영
   - `guide`는 가장 가까운 이용 가이드의 주소 이름(예: grade, cost, dementia). 관련 글 연결에 쓰인다.
   - 제목에 키워드를 띄어쓰기 없이 그대로 넣는다.
5. **빌드가 직접 막는 기준**(새 글): 본문 1,700자 이상(공백·태그 제외), 소제목(h2) 6개 이상, 출처 1개 이상,
   본문에 사이트 안 링크 1개 이상. → 처음부터 **소제목 8개 이상, 1,900자 안팎**으로 쓴다(매번 모자랐음).
6. 글투: 사람이 쓴 말투. 과장·광고 문구 없이, 가족이 궁금해할 순서로. 표는 숫자 비교가 있을 때만.
   우리 요양원 얘기는 마지막 안내 한 줄이면 충분하다(자동으로 붙는다).
7. 빌드 → 배포 → 실제 사이트 확인 → 검색엔진 알림(아래 5번) → 탭 닫기 → 다음 예약 → 보고.

## 5. 배포 뒤 확인과 검색엔진 알림

셸에서는 사이트에 접속이 안 된다. 앱 안 브라우저로 확인한다.

1. 앱 안 브라우저로 `https://bankwood.co.kr/insight/` 를 연다.
2. 그 탭에서 아래를 실행(배포 반영까지 30초쯤 기다린 뒤):

```js
(async()=>{const u=['https://bankwood.co.kr/insight/새글주소/','https://bankwood.co.kr/insight/','https://bankwood.co.kr/','https://bankwood.co.kr/sitemap.xml'];
const r=[];for(const x of u){const t=await fetch(x,{cache:'no-store'});r.push(x+' '+t.status)}
const body=JSON.stringify({host:'bankwood.co.kr',key:'ed6672e9a6a1c575e01e7f544b760911',keyLocation:'https://bankwood.co.kr/ed6672e9a6a1c575e01e7f544b760911.txt',urlList:u.slice(0,3)});
for(const e of ['https://api.indexnow.org/indexnow','https://www.bing.com/indexnow','https://searchadvisor.naver.com/indexnow','https://yandex.com/indexnow'])
 {try{await fetch(e,{method:'POST',mode:'no-cors',headers:{'Content-Type':'text/plain'},body});r.push('sent '+e)}catch(err){r.push('fail '+e)}}
return r.join('\n')})()
```

3. 새 글이 200으로 뜨는지 확인한다. 알림은 응답 내용을 볼 수 없으므로 보고할 때
   **"보냈지만 접수 여부는 확인할 수 없다"**고 그대로 말한다.
4. 탭을 닫는다.

## 6. 예약 이어가기

- 매일 두 번, `send_later`로 다음 날 같은 시각을 다시 예약한다(아침 08:47, 오후 15:07, 한국 시간).
- 예약 메시지 첫 줄은 항상: `먼저 /home/claude/ginkgo/tools/RUNBOOK.md 를 읽고 그대로 따를 것.`
- 아침 점검에서 추가로: 매달 1일 이후 첫 점검 때 구글 서치콘솔 실적(검색어·노출·클릭)을 확인해 보고,
  매주 월요일에는 아래 8번 "주간 다듬기"를 하나 골라 실행.

## 7. 보고 형식

- 결과부터, 짧게. 무엇을 올렸는지 / 겹치지 않게 잡은 각도 / 글자 수 / 검색 알림 / 다음 일정.
- 사용자가 직접 해야 하는 일은 "누를 것" 순서로 적는다. 전체 목록을 길게 펼치지 않고 개수만 한 줄.
- 확인하지 못한 것은 확인하지 못했다고 쓴다.
- 먼저 제안한다: 더 나은 방향이 보이면 묻지 말고 안전한 것은 바로 하고, 판단이 필요한 것만 한 줄로 묻는다.

## 8. 주간 다듬기 (매주 월요일 하나씩, 위에서부터)

1. 서치콘솔(속성은 URL 접두어 `https://bankwood.co.kr/` — 도메인 속성은 권한 없음)에서 노출은 있는데 클릭이 없는 글 → 제목·설명을 검색어에 맞게 고친다(`modified` 날짜 기록).
2. 11/22 이전에 쓴 글 중 1,700자 미만 13편 → **새로 확인한 사실**을 더해 보강(물타기 금지). 한 주에 2편.
3. 이용 가이드 20쪽의 금액·기준이 최신인지 확인(매년 1월 수가 고시 때는 전부).
4. 분류별 글 수 균형 확인, 대기열 정리.
5. 모바일 속도 측정(`npx lighthouse@12`), 홈 85점 아래로 떨어지면 원인 수정.

## 8-1. 검색·AI 검색(SEO·GEO) 장치 — 지우거나 약하게 만들지 말 것

- 글마다 자동으로 들어가는 것: 핵심 요약 3줄(.tldr), 차례, 자주 묻는 질문, 출처, 관련 글 2편 + 이용 가이드 1쪽,
  구조화 데이터(Article + 분류·키워드·글자 수·출처(citation)·speakable, 경로, FAQ), 게시 시각 메타.
- 사이트 전체: robots.txt(검색·AI 수집기 전부 허용), sitemap.xml, rss.xml, llms.txt / llms-full.txt,
  IndexNow 키 파일, 구글·네이버·빙 소유확인 태그와 파일. 이 파일들은 지우지 않는다.
- AI가 인용하기 좋은 글 쓰기: 소제목 바로 아래 첫 문장에서 질문에 바로 답한다. 숫자에는 연도와 출처를 붙인다.
  비교는 표로, 절차는 번호 목록으로. 애매한 표현("많은", "상당한") 대신 확인한 숫자를 쓴다.
- 홈 제목·설명은 검색어("남양주 요양원", "서울근교 요양원", "신축 요양원") 중심으로 유지한다.
- 좌표(geo)는 확인된 값이 없어 넣지 않았다. 지도 등록(네이버 플레이스·구글 비즈니스 프로필·카카오맵)은
  개원·사업자 등록 뒤 사용자가 직접 해야 하며, 등록되면 주소를 받아 홈의 sameAs에 넣는다.

## 9. 사용자 쪽에서 기다리는 일 (해결되면 지울 것)

- 문의 양식 활성화: 폼 첫 전송 뒤 오는 메일에서 "Activate Form" 누르기
  (토르건축 상담 → youilhannim@gmail.com, 입소 상담 → rbfl02022@gmail.com)
- 카카오톡 링크 미리보기에 옛 로고가 남아 있음 → 사용자가 카카오 로그인해 주면
  developers.kakao.com/tool/debugger/sharing 에서 https://bankwood.co.kr 캐시 초기화
- 돌봄 섹션의 손 사진 1장은 AI 이미지 → 동의받은 실제 사진을 받으면 교체
- 액자·모음 사진 원본과 출처, 비급여 금액, 원장 답변(생활실 구성·면회 규정), 실제 공사 사진, 상호 확정
- 네이버 서치어드바이저 수집 현황은 사용자 화면에서만 볼 수 있음(등록·사이트맵·RSS는 완료)
- GA4(방문 통계)는 아직 없음 → 측정 ID를 받으면 설치
