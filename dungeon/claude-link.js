/* 시험 던전 앱 ↔ Claude 연결
   - 💬 버튼: 이 앱을 만드는 Claude 채팅방 열기 · Claude 버전(AI 기능) 열기 · 수정 요청 보내기
   - 문제를 푼 뒤 「💬 Claude에게 묻기」: 문제·보기·정답·내 답·해설을 담아 새 Claude 대화를 연다(내용은 클립보드에도 복사) */
(function(){
  const CHAT = "__CHAT__", ART = "__ART__";
  const css = `
  #cl-fab{position:fixed;right:14px;bottom:calc(14px + env(safe-area-inset-bottom,0px));z-index:9998;width:52px;height:52px;border-radius:50%;border:2.5px solid #8a83ad;
    background:#ffe7a6;color:#3e3860;font-size:22px;box-shadow:3px 3px 0 #ddd4f6;cursor:pointer}
  #cl-sheet{position:fixed;inset:0;z-index:9999;background:rgba(40,36,70,.28);display:none;align-items:flex-end;justify-content:center}
  #cl-sheet.on{display:flex}
  #cl-card{width:min(520px,100%);background:#fffdf8;border:2.5px solid #8a83ad;border-bottom:0;border-radius:22px 22px 0 0;padding:18px 18px calc(18px + env(safe-area-inset-bottom,0px));
    font:14px -apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",sans-serif;color:#2b2840;box-shadow:0 -8px 30px rgba(60,50,140,.18)}
  #cl-card h3{margin:0 0 4px;font-size:17px}#cl-card p{margin:0 0 12px;color:#77738c;font-size:13px;line-height:1.5}
  .cl-row{display:flex;flex-direction:column;gap:8px}
  .cl-btn{display:flex;align-items:center;gap:10px;text-decoration:none;color:#8a83ad;border:2px solid #8a83ad;border-radius:14px;padding:12px 14px;background:#fff9ef;box-shadow:2px 2px 0 #e3dbf8;font-weight:600;cursor:pointer;font-size:14px;text-align:left}
  .cl-btn small{display:block;font-weight:400;color:#8a86a0;font-size:12px;margin-top:2px}
  .cl-btn:hover{background:#f1eefc}
  #cl-req{width:100%;box-sizing:border-box;min-height:70px;border:1px solid #e6e2f5;border-radius:12px;padding:10px;font:inherit;margin:6px 0}
  .askbtn{font:inherit;font-size:12.5px;font-weight:700;padding:5px 11px;border-radius:999px;border:2px solid #8a83ad;background:#ece4ff;color:#8a83ad;box-shadow:2px 2px 0 #e3dbf8;cursor:pointer;margin:6px 6px 0 0}
  #cl-toast{position:fixed;left:50%;bottom:84px;transform:translateX(-50%);background:#2b2840;color:#fff;padding:8px 14px;border-radius:999px;font-size:13px;z-index:10000;opacity:0;transition:opacity .2s;pointer-events:none}
  #cl-toast.on{opacity:.92}`;
  const st=document.createElement("style");st.textContent=css;document.head.appendChild(st);
  const toastEl=document.createElement("div");toastEl.id="cl-toast";document.body.appendChild(toastEl);
  const say=t=>{toastEl.textContent=t;toastEl.classList.add("on");clearTimeout(say.t);say.t=setTimeout(()=>toastEl.classList.remove("on"),2600)};
  const copy=async t=>{try{await navigator.clipboard.writeText(t);return true}catch(e){const ta=document.createElement("textarea");ta.value=t;document.body.appendChild(ta);ta.select();let ok=false;try{ok=document.execCommand("copy")}catch(_){}ta.remove();return ok}};
  const openNew=async prompt=>{await copy(prompt);window.open("https://claude.ai/new?q="+encodeURIComponent(prompt.slice(0,6000)),"_blank","noopener");say("Claude 새 대화를 열었어요 · 내용은 클립보드에도 복사됨")};

  const fab=document.createElement("button");fab.id="cl-fab";fab.title="Claude와 연결";fab.textContent="💬";document.body.appendChild(fab);
  const sheet=document.createElement("div");sheet.id="cl-sheet";
  sheet.innerHTML=`<div id="cl-card" role="dialog" aria-label="Claude 연결">
    <h3>💬 Claude와 연결</h3><p>이 앱은 Claude 채팅에서 만들고 고쳐요. 수정 요청은 채팅방에 남기면 다음 동기화 때 앱에 반영돼요.</p>
    <div class="cl-row">
      <a class="cl-btn" href="${CHAT}" target="_blank" rel="noopener">🗨️ <span>시험 던전 채팅방 열기<small>앱을 만들고 고치는 Claude 대화</small></span></a>
      <a class="cl-btn" href="${ART}" target="_blank" rel="noopener">✨ <span>Claude 버전 열기<small>문제 생성 · 심화 해설 · 기억 고리 · Drive 동기화</small></span></a>
      <div><textarea id="cl-req" placeholder="예: 유체역학 보스전에 경계층 그림 문제를 더 넣어 줘"></textarea>
      <button class="cl-btn" id="cl-send" style="width:100%">📨 <span>수정 요청 보내기<small>요청을 복사하고 채팅방을 열어요 — 붙여넣기만 하면 돼요</small></span></button></div>
    </div></div>`;
  document.body.appendChild(sheet);
  fab.onclick=()=>sheet.classList.add("on");
  sheet.onclick=e=>{if(e.target===sheet)sheet.classList.remove("on")};
  sheet.querySelector("#cl-send").onclick=async()=>{
    const v=sheet.querySelector("#cl-req").value.trim();if(!v){say("요청 내용을 먼저 적어 주세요");return}
    const ok=await copy("[시험 던전 앱에서 보낸 수정 요청]\n"+v);window.open(CHAT,"_blank","noopener");
    say(ok?"복사했어요 · 채팅방에 붙여넣기 하세요":"채팅방을 열었어요 · 요청을 직접 붙여 주세요")};

  /* 문제별 「Claude에게 묻기」 */
  const txt=el=>el?el.textContent.replace(/\s+/g," ").trim():"";
  function context(root){
    const card=root.closest("#stage")||document;
    const q=txt(card.querySelector(".qtext"));if(!q)return null;
    const scene=txt(card.querySelector(".scene"));
    const opts=[...card.querySelectorAll(".opt,.ropt")].map(o=>({t:txt(o.querySelector("span:last-child"))||txt(o),r:o.classList.contains("right"),w:o.classList.contains("wrong")}));
    const right=opts.find(o=>o.r),mine=opts.find(o=>o.w);
    const exp=txt(root.querySelector(".exp"));const why=txt(root.querySelector(".mywhy"));
    const boss=txt(document.querySelector(".bn"))||txt(document.querySelector(".bossname"));
    return ["시험 던전(대학 전공 시험 대비)에서 푼 문제야. 원리부터 이해되게 설명해 줘. 내가 헷갈린 지점을 짚고, 비슷한 문제를 하나 내 줘.",
      boss&&("자료: "+boss), scene&&("상황: "+scene), "문제: "+q,
      opts.length?("보기:\n"+opts.map((o,i)=>`${"abcd"[i]}) ${o.t}`).join("\n")):"",
      right&&("정답: "+right.t), mine&&("내 답: "+mine.t), why&&why.replace(/^내가 쓴 이유\s*/,"내 추측: "), exp&&("해설: "+exp)].filter(Boolean).join("\n");
  }
  function addAsk(root){
    if(root.querySelector(".askbtn"))return;
    const anchor=root.querySelector(".deepbtn")||root.querySelector(".exp");if(!anchor)return;
    const b=document.createElement("button");b.className="askbtn";b.type="button";b.textContent="💬 Claude에게 묻기";
    b.onclick=()=>{const c=context(root);if(c)openNew(c);else say("문제를 찾지 못했어요")};
    (anchor.classList.contains("deepbtn")?anchor.parentNode:anchor.parentNode).insertBefore(b,anchor.nextSibling);
  }
  new MutationObserver(()=>{document.querySelectorAll("#after").forEach(addAsk)}).observe(document.body,{childList:true,subtree:true});
})();
