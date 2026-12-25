// 示範資料：存在瀏覽器裡，沒有後端。
const BOOKS = [
  { id: 1, title: "資料結構", author: "Weiss", department: "資工系", condition: "全新", owner: "阿傑" },
  { id: 2, title: "經濟學原理", author: "Mankiw", department: "經濟系", condition: "八成新", owner: "小華" },
  { id: 3, title: "普通物理學", author: "Halliday", department: "物理系", condition: "七成新", owner: "小美" },
  { id: 4, title: "會計學", author: "Kieso", department: "會計系", condition: "九成新", owner: "大雄" },
  { id: 5, title: "微積分（第八版）", author: "Stewart", department: "數學系", condition: "九成新", owner: "小明" },
];

function matches(book, query) {
  return [book.title, book.author, book.department].some((text) => text.includes(query.trim()));
}

function load() {
  try { return JSON.parse(localStorage.getItem("requests")) || []; } catch { return []; }
}

function add(parent, tag, text, extra = {}) {
  const el = Object.assign(document.createElement(tag), { textContent: text }, extra);
  parent.append(el);
  return el;
}

function showBooks(query) {
  const list = document.getElementById("books");
  const found = BOOKS.filter((b) => matches(b, query));
  list.replaceChildren();
  for (const b of found) {
    const card = add(list, "a", "", { href: `book.html?id=${b.id}`, className: "card" });
    add(card, "strong", b.title);
    add(card, "span", `${b.author}・${b.department}・${b.condition}`);
  }
  const empty = document.getElementById("empty");
  if (empty) empty.hidden = found.length > 0;
}

function showBook(id) {
  const box = document.getElementById("book");
  const b = BOOKS.find((x) => x.id === id);
  if (!b) return add(box, "p", "沒有這本書。");
  add(box, "h1", b.title);
  add(box, "p", `作者：${b.author}　科系：${b.department}`);
  add(box, "p", `書況：${b.condition}　持有人：${b.owner}`);
  add(box, "button", "申請交換", { type: "button", onclick: () => {
    if (!load().includes(b.id)) localStorage.setItem("requests", JSON.stringify([...load(), b.id]));
    location.href = "my.html";
  } });
}

function showMine() {
  const box = document.getElementById("mine");
  const rows = BOOKS.filter((b) => load().includes(b.id));
  if (!rows.length) add(box, "p", "還沒有申請。");
  for (const b of rows) {
    const card = add(box, "div", "", { className: "card" });
    add(card, "strong", b.title);
    add(card, "span", `待回覆：等 ${b.owner} 確認`);
  }
}

if (document.getElementById("books")) showBooks("");
if (document.getElementById("book")) showBook(Number(new URLSearchParams(location.search).get("id")));
if (document.getElementById("mine")) showMine();
document.getElementById("q")?.addEventListener("input", (e) => showBooks(e.target.value));
