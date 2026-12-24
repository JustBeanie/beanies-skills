// Turns the list of example requests into buttons that show one answer at a time.
const picker = document.querySelector(".picker");
const turns = [...picker.querySelectorAll(".turn")];
const asks = document.createElement("div");
const stage = document.createElement("div");
asks.className = "picker-asks";
stage.className = "picker-stage";
stage.setAttribute("aria-live", "polite");
const answers = turns.map((turn) => turn.querySelector(".answer"));
const buttons = turns.map((turn, i) => {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = turn.querySelector(".ask").textContent;
  button.addEventListener("click", () => show(i));
  return button;
});
function show(chosen) {
  buttons.forEach((button, i) => button.setAttribute("aria-pressed", i === chosen));
  answers.forEach((answer, i) => { answer.classList.toggle("off", i !== chosen); });
}
asks.append(...buttons);
stage.append(...answers);
show(0);
picker.replaceChildren(asks, stage);
picker.classList.add("live");
