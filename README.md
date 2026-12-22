# 한 칸씩 — AI 학습 문제

처음 화면에서 난이도를 고른 뒤 과목과 학습 주제를 입력하면 AI가 객관식 5문제를 생성합니다. 서버가 문제 형식과 AI 난이도 검토 결과를 확인한 후 SQLite에 저장하며, 학습 화면에서 최근 생성 순으로 최대 20개 문제 세트를 카드로 확인할 수 있습니다.

## 실행

Python 3.9 이상과 [Google AI Studio에서 발급한 Gemini API 키](https://aistudio.google.com/api-keys)가 필요합니다. 별도 Python 패키지는 필요하지 않습니다. Windows PowerShell에서 이 폴더로 이동한 뒤:

이 PC에 Python이 없다면 [python.org](https://www.python.org/downloads/windows/)에서 설치하고 설치 시 **Add Python to PATH**를 선택한 후 새 PowerShell 창을 열어 주세요.

```powershell
$env:GEMINI_API_KEY = "발급받은 Gemini API 키"
python server.py
```

브라우저에서 `http://127.0.0.1:8000`을 엽니다. 서버 종료는 `Ctrl+C`를 누릅니다. API 사용에는 비용이 발생할 수 있습니다. 키를 코드에 저장하거나 공유하지 마세요.

기본 모델은 `gemini-helium`입니다. 필요한 경우 서버를 시작하기 전에 `$env:GEMINI_MODEL = "모델명"`으로 변경할 수 있습니다. 해당 모델은 Gemini GenerateContent API와 JSON Schema 구조화 출력을 지원해야 합니다. 무료 제공 여부와 할당량은 계정과 모델에 따라 다르므로 [Gemini API 요금](https://ai.google.dev/gemini-api/docs/pricing)과 Google AI Studio에서 확인하세요. 포트는 `$env:PORT = "8001"`처럼 변경할 수 있습니다.

`index.html`을 파일로 직접 열거나 정적 미리보기 서버로 열면 화면은 보일 수 있지만 문제 생성과 저장은 작동하지 않습니다. `/api/sets`를 제공하는 `server.py`를 실행한 뒤 위 주소로 접속해야 합니다.

## GitHub + Render 배포

저장소에 `server.py`, `index.html`, `app.js`, `style.css`, `render.yaml`을 올린 다음 Render에서 **New Blueprint**로 GitHub 저장소를 연결하면 설정된 무료 웹 서비스가 만들어집니다. 기존 서비스는 변경된 코드를 배포하고 Render 대시보드의 **Environment**에 `GEMINI_API_KEY`를 직접 설정해야 합니다. 기존 OpenAI 키를 Gemini 키로 바꾸는 것만으로는 동작하지 않습니다. 필요하면 `GEMINI_MODEL`도 설정하세요. 키는 채팅이나 저장소에 올리지 마세요. 배포된 사이트는 로그인 없이 누구나 이용할 수 있습니다.

모든 사용자의 생성 요청은 UTC 날짜 기준 하루 12회로 제한하며 실패한 AI 요청도 차감합니다. 한 번의 생성에 검토와 재시도까지 여러 Gemini API 호출이 필요할 수 있습니다. 무료 서비스의 SQLite 파일은 임시 저장소(`/tmp`)에 있으므로 인스턴스 재시작, 절전 또는 재배포 뒤 저장된 문제와 제한 기록이 모두 사라집니다. 따라서 제한은 비용 상한을 보장하지 않습니다. Gemini 무료 할당량은 변경될 수 있으며 유료 요금제 사용 시 비용이 발생할 수 있습니다.

## 작동 방식과 주의사항

- 쉬움은 초등학생, 보통은 중·고등학생, 어려움은 대학생 수준을 목표로 합니다.
- AI가 생성한 문제는 두 번째 AI 호출로 주제, 난이도, 정답을 검토합니다. 거절되면 한 번 재시도하며 통과하지 못하면 저장하지 않습니다.
- AI 검토는 완벽하지 않아 난이도나 정답의 정확성을 보장하지 않습니다. 중요한 교육 자료로 사용하기 전 교사가 확인해 주세요.
- 문제는 이 폴더의 `questions.db`에 저장됩니다. 입력한 과목과 주제 및 생성된 문제는 생성·검토를 위해 Google Gemini에 전송됩니다. 무료 티어의 입력과 출력은 Google 제품 개선에 사용될 수 있습니다.
- 공개 배포에서는 로그인 없이 누구나 생성하고 저장된 과목·주제·문제를 볼 수 있습니다. 개인정보를 입력하지 마세요. 로컬 실행은 `127.0.0.1`에서만 수신합니다.

## 테스트

```powershell
python -m unittest -v
```
