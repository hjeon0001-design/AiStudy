# 한 칸씩 — AI 학습 문제

처음 화면에서 난이도를 고른 뒤 과목과 학습 주제를 입력하면 AI가 객관식 5문제를 생성합니다. 서버가 문제 형식과 AI 난이도 검토 결과를 확인한 후 SQLite에 저장하며, 학습 화면에서 최근 생성 순으로 최대 20개 문제 세트를 카드로 확인할 수 있습니다.

## 실행

Python 3.9 이상과 OpenAI API 키가 필요합니다. 별도 Python 패키지는 필요하지 않습니다. Windows PowerShell에서 이 폴더로 이동한 뒤:

이 PC에 Python이 없다면 [python.org](https://www.python.org/downloads/windows/)에서 설치하고 설치 시 **Add Python to PATH**를 선택한 후 새 PowerShell 창을 열어 주세요.

```powershell
$env:OPENAI_API_KEY = "발급받은 API 키"
python server.py
```

브라우저에서 `http://127.0.0.1:8000`을 엽니다. 서버 종료는 `Ctrl+C`를 누릅니다. API 사용에는 비용이 발생할 수 있습니다. 키를 코드에 저장하거나 공유하지 마세요.

기본 모델은 `gpt-4.1-mini`입니다. 필요한 경우 서버를 시작하기 전에 `$env:OPENAI_MODEL = "모델명"`으로 변경할 수 있습니다. 해당 모델은 Responses API와 JSON Schema 기반 Structured Outputs를 지원해야 합니다. 포트는 `$env:PORT = "8001"`처럼 변경할 수 있습니다.

`index.html`을 파일로 직접 열거나 정적 미리보기 서버로 열면 화면은 보일 수 있지만 문제 생성과 저장은 작동하지 않습니다. `/api/sets`를 제공하는 `server.py`를 실행한 뒤 위 주소로 접속해야 합니다.

## GitHub + Render 배포

저장소에 `server.py`, `index.html`, `app.js`, `style.css`, `render.yaml`을 올린 다음 Render에서 **New Blueprint**로 GitHub 저장소를 연결하면 설정된 무료 웹 서비스가 만들어집니다. Blueprint가 요청하는 `OPENAI_API_KEY`, `APP_USERNAME`, `APP_PASSWORD`는 Render 환경변수로 설정하세요. 비밀번호는 16자 이상으로 만들고 채팅이나 저장소에 올리지 마세요. 사이트에 접속하면 브라우저가 사용자 이름과 비밀번호를 묻습니다.

무료 서비스의 SQLite 파일은 임시 저장소(`/tmp`)에 있으므로 인스턴스 재시작이나 재배포 뒤 사라질 수 있습니다. 지속적인 보관에는 유료 영구 저장소가 필요합니다. 무료 서비스는 일정 시간 사용하지 않으면 잠들 수 있으며, OpenAI API 사용료는 별도입니다. `.gitignore`가 `questions.db`를 제외하므로 문제 데이터나 비밀키를 GitHub에 올리지 마세요.

## 작동 방식과 주의사항

- 쉬움은 초등학생, 보통은 중·고등학생, 어려움은 대학생 수준을 목표로 합니다.
- AI가 생성한 문제는 두 번째 AI 호출로 주제, 난이도, 정답을 검토합니다. 거절되면 한 번 재시도하며 통과하지 못하면 저장하지 않습니다.
- AI 검토는 완벽하지 않아 난이도나 정답의 정확성을 보장하지 않습니다. 중요한 교육 자료로 사용하기 전 교사가 확인해 주세요.
- 문제는 이 폴더의 `questions.db`에 저장됩니다. 입력한 과목과 주제 및 생성된 문제는 생성·검토를 위해 OpenAI에 전송됩니다.
- 로컬 실행은 `127.0.0.1`에만 바인딩하며 인증이 없습니다. 공개 배포에서는 `APP_USERNAME`과 16자 이상 `APP_PASSWORD`가 필수이며, 서버는 설정 누락 시 시작하지 않습니다.

## 테스트

```powershell
python -m unittest -v
```
