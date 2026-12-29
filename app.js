const tg=window.Telegram?.WebApp; if(tg){tg.ready();tg.expand();tg.setHeaderColor?.("#100d19");tg.setBackgroundColor?.("#0d0b15")}
const headers=()=>tg?.initData?{"X-Telegram-Init-Data":tg.initData}:{};
const $=id=>document.getElementById(id);let state=null;
function toast(s){const t=$("toast");t.textContent=s;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),2200)}
function page(name){document.querySelectorAll(".page").forEach(x=>x.classList.toggle("active",x.id===name));document.querySelectorAll("[data-page]").forEach(x=>x.classList.toggle("active",x.dataset.page===name))}
document.querySelectorAll("[data-page]").forEach(b=>b.addEventListener("click",()=>page(b.dataset.page)));
async function api(path,method="GET"){const r=await fetch(path,{method,headers:headers()});const d=await r.json();if(!r.ok)throw Error(d.detail||"Ошибка");return d}
function render(){
 $("points").textContent=state.user.points;$("profilePoints").textContent=state.user.points;
 $("username").textContent=state.user.username||"Игрок";$("itemCount").textContent=state.user.inventory.length;
 $("inventoryList").innerHTML=state.user.inventory.length?state.user.inventory.map(x=>`<div class="stat"><span>✨ ${esc(x.name)}</span><small>${esc(x.case)}</small></div>`).join(""):"Пока пусто.";
 $("caseList").innerHTML=state.cases.map(c=>`<div class="case"><div class="emoji">📦</div><b>${esc(c.name)}</b><small>Фиксированный предмет: ${esc(c.reward)}</small><small>Каталог · ${c.price} условных единиц</small><button data-collect="${c.id}">Получить предмет</button></div>`).join("");
 document.querySelectorAll("[data-collect]").forEach(b=>b.onclick=async()=>{try{const d=await api("/api/collect/"+b.dataset.collect,"POST");state=await api("/api/state");render();toast("Добавлено: "+d.item)}catch(e){toast(e.message)}});
}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
async function refresh(){state=await api("/api/state");render()}
$("dailyBtn").onclick=async()=>{try{await api("/api/daily","POST");await refresh();toast("Получена 1 виртуальная монета!")}catch(e){toast(e.message)}};
$("cowTap").onclick=()=>{$("cowScore").textContent=Number($("cowScore").textContent)+1};
let lane=1,score=0,best=Number(localStorage.getItem("luxBest")||0),running=false,obstacleLane=1,obstacleY=-45,timer=null;
$("best").textContent=best;
function drawRace(){$("player").style.left=(16.66+lane*33.33)+"%";$("obstacle").style.left=(16.66+obstacleLane*33.33)+"%";$("obstacle").style.top=obstacleY+"px";$("score").textContent=score}
function move(d){lane=Math.max(0,Math.min(2,lane+d));drawRace()}
$("left").onclick=()=>move(-1);$("right").onclick=()=>move(1);
function endRace(){running=false;clearInterval(timer);$("raceMsg").textContent="Столкновение! Итоговый счёт: "+score+". Нажми «Старт», чтобы повторить."}
$("raceStart").onclick=()=>{if(running)return;lane=1;score=0;obstacleLane=Math.floor(Math.random()*3);obstacleY=-45;running=true;$("raceMsg").textContent="Поехали!";drawRace();timer=setInterval(()=>{obstacleY+=7;if(obstacleY>250&&obstacleY<310&&lane===obstacleLane){endRace();return}if(obstacleY>350){score++;obstacleY=-45;obstacleLane=Math.floor(Math.random()*3)}drawRace()},45)};
document.addEventListener("keydown",e=>{if(e.key==="ArrowLeft")move(-1);if(e.key==="ArrowRight")move(1)});
refresh().catch(e=>toast("Не удалось загрузить данные: "+e.message));
