const form = document.querySelector("#quiz-form");
const button = document.querySelector("#generate");
const continueButton = document.querySelector("#continue");
const levelStep = document.querySelector("#level-step");
const topicSection = document.querySelector("#topic-section");
const savedSection = document.querySelector("#saved-section");
const changeLevelButton = document.querySelector("#change-level");
const selectedLevel = document.querySelector("#selected-level");
const message = document.querySelector("#form-message");
const savedContent = document.querySelector("#saved-content");
const count = document.querySelector("#set-count");
const levelNames = { easy: "쉬움", medium: "보통", hard: "어려움" };
const serverRequiredMessage = "문제 생성과 저장은 위의 온라인 앱에서 이용해 주세요.";

function isOpenedFromFile() {
  return window.location.protocol === "file:";
}

if (isOpenedFromFile()) {
  document.querySelector("#online-link").hidden = false;
}

form.querySelectorAll('input[name="level"]').forEach((input) => {
  input.addEventListener("change", () => {
    continueButton.disabled = false;
  });
});

continueButton.addEventListener("click", () => {
  const level = form.querySelector('input[name="level"]:checked');
  if (!level) return;
  selectedLevel.textContent = `선택한 난이도: ${levelNames[level.value]}`;
  levelStep.hidden = true;
  topicSection.hidden = false;
  savedSection.hidden = false;
  document.querySelector("#subject").focus();
});

changeLevelButton.addEventListener("click", () => {
  topicSection.hidden = true;
  savedSection.hidden = true;
  levelStep.hidden = false;
  form.querySelector('input[name="level"]:checked').focus();
});

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderSet(set, open) {
  const card = element("details", "set-card");
  card.open = open;
  const summary = element("summary");
  summary.append(element("span", "set-badge", levelNames[set.level] || set.level));
  const info = element("span", "set-info");
  info.append(
    element("span", "set-title", set.topic),
    element("span", "set-meta", `${set.subject} · 객관식 ${set.questions.length}문제 · ${set.created_at} UTC`),
  );
  summary.append(info, element("span", "set-arrow", "⌄"));
  card.append(summary);
  const questions = element("div", "questions");
  set.questions.forEach((question, index) => {
    const item = element("article", "question");
    const heading = element("h3");
    heading.append(element("span", "", `Q${String(index + 1).padStart(2, "0")}`), document.createTextNode(` ${question.question}`));
    const choices = element("ol", "choices");
    question.choices.forEach((choice, choiceIndex) => {
      choices.append(element("li", "", `${choiceIndex + 1}. ${choice}`));
    });
    const answer = element("p", "answer");
    answer.append(element("strong", "", `정답 ${question.answer}번`), document.createTextNode(` ${question.explanation}`));
    item.append(heading, choices, answer);
    questions.append(item);
  });
  card.append(questions);
  return card;
}

async function loadSets(openId) {
  if (isOpenedFromFile()) {
    savedContent.replaceChildren(element("p", "load-error", serverRequiredMessage));
    return;
  }
  try {
    const response = await fetch("/api/sets");
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "학습 카드를 불러오지 못했습니다.");
    count.textContent = String(result.sets.length);
    if (!result.sets.length) return;
    const list = element("div", "set-list");
    result.sets.forEach((set) => list.append(renderSet(set, set.id === openId)));
    savedContent.replaceChildren(list);
  } catch (error) {
    savedContent.replaceChildren(element("p", "load-error", error.message || "학습 카드를 불러오지 못했습니다."));
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (isOpenedFromFile()) {
    message.style.color = "#ae5346";
    message.textContent = serverRequiredMessage;
    return;
  }
  const data = new FormData(form);
  const subject = data.get("subject").trim();
  const topic = data.get("topic").trim();
  if (!subject || !topic) {
    message.style.color = "#ae5346";
    message.textContent = "과목과 학습 주제를 입력해 주세요.";
    return;
  }
  button.disabled = true;
  changeLevelButton.disabled = true;
  button.textContent = "문제 만드는 중...";
  message.style.color = "#668b64";
  message.textContent = "문제를 만들고 난이도를 검토하고 있어요. 잠시만 기다려 주세요.";
  try {
    const response = await fetch("/api/sets", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ subject, topic, level: data.get("level") }),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "문제를 만들지 못했습니다.");
    message.textContent = "문제를 저장했어요. 아래에서 학습 카드를 확인해 보세요.";
    await loadSets(result.id);
    document.querySelector("#saved-title").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (error) {
    message.style.color = "#ae5346";
    message.textContent = error.message || "문제를 만들지 못했습니다. 다시 시도해 주세요.";
  } finally {
    button.disabled = false;
    changeLevelButton.disabled = false;
    button.replaceChildren(document.createTextNode("문제 만들기 "), element("span", "", "→"));
  }
});

loadSets();
