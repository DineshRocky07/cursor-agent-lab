const byId = id => document.getElementById(id);
const body = byId("body");
const save = byId("save");
const run = byId("run");
const pointer = byId("pointer");
let draft = "";
save.onclick = () => {
  draft = body.value.trim();
  byId("status").textContent = draft ? "Practice draft saved in this tab." : "Write a message first.";
};
async function pointAt(element) {
  element.scrollIntoView({block: "nearest"});
  const box = element.getBoundingClientRect();
  pointer.hidden = false;
  pointer.style.transform = `translate(${box.left + 8}px, ${box.top + 4}px)`;
  await new Promise(resolve => setTimeout(resolve, 550));
}
run.onclick = async () => {
  run.disabled = true;
  try {
    await pointAt(body);
    body.focus();
    body.value = "Hello from my first browser agent!";
    await pointAt(save);
    save.click();
  } finally {
    pointer.hidden = true;
    run.disabled = false;
  }
};
