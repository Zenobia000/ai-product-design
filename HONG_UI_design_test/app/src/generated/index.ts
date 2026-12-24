import Screen01 from './screens/Screen01'
import Screen02 from './screens/Screen02'
import Screen03 from './screens/Screen03'
import Screen04 from './screens/Screen04'
import Screen05 from './screens/Screen05'
import Screen06 from './screens/Screen06'
import Screen07 from './screens/Screen07'
import Screen08 from './screens/Screen08'
import Screen09 from './screens/Screen09'
import Screen10 from './screens/Screen10'
import Screen11 from './screens/Screen11'
import Screen12 from './screens/Screen12'
import Screen13 from './screens/Screen13'
import Screen14 from './screens/Screen14'
import Screen15 from './screens/Screen15'
import Screen16 from './screens/Screen16'
import Screen17 from './screens/Screen17'
import Screen18 from './screens/Screen18'
import Screen19 from './screens/Screen19'
import Screen20 from './screens/Screen20'
import Screen21 from './screens/Screen21'
import Screen22 from './screens/Screen22'
import Screen23 from './screens/Screen23'
import Screen24 from './screens/Screen24'
import Screen25 from './screens/Screen25'
import Screen26 from './screens/Screen26'
import Screen27 from './screens/Screen27'
import Screen28 from './screens/Screen28'
import Screen29 from './screens/Screen29'
import Screen30 from './screens/Screen30'
import Screen31 from './screens/Screen31'
import Screen32 from './screens/Screen32'
import Screen33 from './screens/Screen33'
import Screen34 from './screens/Screen34'
import Screen35 from './screens/Screen35'
import Screen36 from './screens/Screen36'
import Screen37 from './screens/Screen37'
import Screen38 from './screens/Screen38'
import Screen39 from './screens/Screen39'
import Screen40 from './screens/Screen40'
import Screen41 from './screens/Screen41'
import Screen42 from './screens/Screen42'
import Screen43 from './screens/Screen43'
import Screen44 from './screens/Screen44'

export const screens = [
  { id: "APp94", group: "0→1 找方向", title: "0→1 找方向 1. 說出想法", note: "對標 Manus、Productboard Spark 的對話入口｜超越：麥克風當主角，兩條路可選可不選，沒有設定表單。", width: 1440, Component: Screen01 },
  { id: "mkKri", group: "0→1 找方向", title: "0→1 找方向 1. 說出想法_展開側邊欄", note: "對標 Manus、Productboard Spark 的對話入口｜超越：麥克風當主角，兩條路可選可不選，沒有設定表單。", width: 1440, Component: Screen02 },
  { id: "S9bD7", group: "0→1 找方向", title: "0→1 找方向 2. 反問補齊需求", note: "對標 Synthetic Users、Figr AI 的研究設定表單｜超越：一次只問一題，AI 的假設都標成 AI 推測，機敏資料留在地端。", width: 1440, Component: Screen03 },
  { id: "JRes7", group: "0→1 找方向", title: "0→1 找方向 3. 痛點收集", note: "對標 OpView、QSearch 的聲量圖｜超越：PTT、Dcard、Mobile01 的抱怨整理成痛點分群，每群附原文，由你挑出產品要解決的痛點。", width: 1440, Component: Screen04 },
  { id: "A2wRq", group: "0→1 找方向", title: "0→1 找方向 4. Persona 辯論（第一層：報告入口）", note: "概念：這一頁只留辯論報告的入口；點「開啟報告」才跳出第二層的完整辯論。", width: 1440, Component: Screen05 },
  { id: "d6Eexs", group: "0→1 找方向", title: "0→1 找方向 4. Persona 辯論（第二層：完整報告）", note: "概念：點報告入口後跳出的彈窗。左邊是完整辯論報告，右邊是原本的右邊欄，可以邊看邊決定。", width: 1440, Component: Screen06 },
  { id: "NmTxF", group: "0→1 找方向", title: "0→1 找方向 5. 競品缺口與專家問卷", note: "概念：缺口雷達和 AI 草擬問卷併成一欄，每個缺口直接對到它的題目；證據充足的缺口標明不問。", width: 1440, Component: Screen07 },
  { id: "yXwb9", group: "0→1 找方向", title: "0→1 找方向 6. 真人證據與證言回查（第一層：報告入口）", note: "概念：這一頁只留報告入口和已上傳檔案；點「開啟報告」才跳出第二層的完整報告。", width: 1440, Component: Screen08 },
  { id: "nmV0k", group: "0→1 找方向", title: "0→1 找方向 6. 真人證據與證言回查（第二層：完整報告）", note: "概念：點報告入口後跳出的彈窗。左邊是完整報告，右邊是原本的右邊欄，可以邊看邊問。", width: 1440, Component: Screen09 },
  { id: "OtEI0", group: "0→1 找方向", title: "0→1 找方向 7. 概念書與方向決策（第一層：概念書入口）", note: "概念：這頁只放概念書入口和最重要的幾個數字。點入口才跳出第二層的完整概念書。", width: 1440, Component: Screen10 },
  { id: "uFY6n", group: "0→1 找方向", title: "0→1 找方向 7. 概念書與方向決策（第二層：完整概念書）", note: "概念：點概念書入口後跳出的彈窗。左邊是完整概念書，右邊是原本的右邊欄，可以邊看邊問、直接回答。", width: 1440, Component: Screen11 },
  { id: "TfxGa", group: "0→1 找方向", title: "0→1 找方向 8. 產出原型：選視覺提案", note: "概念：概念書定案後，一次給 3 個視覺提案，每個提案都畫同樣 3 張關鍵畫面，並排比完再選一個做成原型。", width: 1440, Component: Screen12 },
  { id: "NWiju", group: "0→1 找方向", title: "0→1 找方向 9. 產出原型：可互動 HTML", note: "概念：選好視覺提案後，產出一個完整、點得動的 HTML 檔；看得到每一頁能點哪裡、對到概念書哪個功能、哪些還是示範資料。", width: 1440, Component: Screen13 },
  { id: "ZQ8ze", group: "1→100 做測試", title: "1→100 做測試 0. 上傳產品介面", note: "概念：在初始頁直接選 1→100 進來的人，沒有在這裡做過 0→1。先上傳自己的產品介面（HTML 檔或 Figma），再用文字說明產品在做什麼。", width: 1440, Component: Screen14 },
  { id: "m4ONLF", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測（受測人設）", note: "對標 Uxia 的 AI 受測者名單｜超越：每位人設看得到出自哪些真人證據，可以直接改，也能匯入自己的資料庫校準。", width: 1440, Component: Screen15 },
  { id: "Vkjs1", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測（新增人設・手動輸入彈窗）", note: "概念：按「新增人設」後的下一層。這裡才選匯入自己的資料庫或手動輸入；這張是手動輸入的彈窗。", width: 1440, Component: Screen16 },
  { id: "j0oNS", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測（執行中）", note: "對標 Claude 的執行計時｜超越：除了已執行幾秒，還看得到總共幾位人設、現在測到哪一位、他正卡在哪。", width: 1440, Component: Screen17 },
  { id: "rpj4O", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測", note: "對標 Uxia 合成測試者、Figma AI agent｜超越：卡點明確標成 AI 推測，並預先列進真人測試的觀察表。", width: 1440, Component: Screen18 },
  { id: "krey3", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測（網頁排版）", note: "概念：受測的如果是網頁排版，舞台換成瀏覽器視窗，版面改成上下排。切換圖表和切換頁數的位置跟手機版一樣。", width: 1440, Component: Screen19 },
  { id: "D4eok", group: "1→100 做測試", title: "1→100 做測試 1. AI 內測（點擊圖分析）", note: "對標 Uxia 的點擊圖與熱點圖｜超越：點擊圖旁邊直接列出卡點、幾位人設卡住和信心高低，低信心的不直接進報告。", width: 1440, Component: Screen20 },
  { id: "P7o4j", group: "1→100 做測試", title: "1→100 做測試 2. 易用性測試訪談計畫", note: "概念：進訪談室之前先看過計畫。這頁列出目標、訪綱和場次，確認後按「進入訪談室」接到右邊的訪談頁。", width: 1440, Component: Screen21 },
  { id: "IoGgj", group: "1→100 做測試", title: "1→100 做測試 2. 真人主訪與 AI 副手", note: "概念：訪綱 A–D 一直留在畫面左邊；受訪者離題時 AI 當場提醒，並標出她其實已經答到哪一題。", width: 1440, Component: Screen22 },
  { id: "m39kHm", group: "1→100 做測試", title: "1→100 做測試 2. 真人主訪與 AI 副手（訪綱離題提醒版）", note: "概念：訪綱 A–D 一直留在畫面左邊；受訪者離題時 AI 當場提醒，並標出她其實已經答到哪一題。", width: 1440, Component: Screen23 },
  { id: "gJUbd", group: "1→100 做測試", title: "1→100 做測試 3. 轉錄與去識別化（影片對照版）", note: "對標 AI 主持訪談那種影片置中的畫面｜超越：影片、字幕和遮蔽建議放在同一個畫面，邊播邊確認；臉和藥袋上的姓名已先模糊。", width: 1440, Component: Screen24 },
  { id: "CYTZ5", group: "1→100 做測試", title: "1→100 做測試 3. 轉錄與去識別化", note: "對標 Dovetail 自動去識別化的建議模式｜超越：繁中個資在地端辨識，研究員逐一確認，遮蔽後才送去分析。", width: 1440, Component: Screen25 },
  { id: "a0RtWi", group: "1→100 做測試", title: "1→100 做測試 4. 初測報告（熱點圖與場次回看）", note: "對標 Uxia 的熱點圖、點擊圖與場次逐字稿｜超越：每個熱點連到卡住的人數、AI 內測有沒有抓到，以及那一場的影片和逐字稿。", width: 1440, Component: Screen26 },
  { id: "sC1WU", group: "1→100 做迭代", title: "1→100 做迭代 1. 改版方案比較", note: "對標 Figma AI agent 的並排版本｜超越：方案由初測報告產生，標出各自對應的問題，依據與還沒驗證的事放在採納鈕旁邊。", width: 1440, Component: Screen27 },
  { id: "llf6a", group: "1→100 做迭代", title: "1→100 做迭代 1. 改版方案比較（AI 修改介面中）", note: "概念：選完方案後不讓人乾等。看得到已經跑多久、總共要改幾項、現在改到哪一項，也可以中途停下來。", width: 1440, Component: Screen28 },
  { id: "X9dTv4", group: "1→100 做迭代", title: "1→100 做迭代 1. 改版完成（原型 v1.1）", note: "概念：介面改完先交出帶得走的原型（HTML 檔、連結），再由客戶決定要不要回去找真人測，不強迫每一輪都測。", width: 1440, Component: Screen29 },
  { id: "pkgbH", group: "1→100 做迭代", title: "1→100 做迭代 2. 複測對照 （MVP 先不做）", note: "對標 Uxia 的 AI 與真人校準｜超越：同一任務前後對照，門檻事前定，寫人數不只寫百分比，新問題照實列出。", width: 1440, Component: Screen30 },
  { id: "gUTwy", group: "1→100 做迭代", title: "1→100 做迭代 3. 決策紀錄 （MVP 先不做）", note: "對標 Productboard Spark 的決策脈絡｜超越：每次決定凍結當時的卡片與依據，隨時回查，不能事後改寫。", width: 1440, Component: Screen31 },
  { id: "DzUbI", group: "1→100 做迭代", title: "1→100 做迭代 4. 結案 PRD 與上線成效", note: "對標 Dovetail AI Docs 生成 PRD｜超越：每項需求連回複測與核可決策並附驗收條件，上線數值接回原決策開下一輪。", width: 1440, Component: Screen32 },
  { id: "jOrsw", group: "0→1 找方向", title: "0→1 找方向 7. 概念書與方向決策（Persona 版）", note: "對標 Uxia 校準、Artificial Societies 公布的準確度｜超越：概念書 7 段骨架，每段標出證據來源、AI 推測和還沒驗證的地方。", width: 1440, Component: Screen33 },
  { id: "vHnnm", group: "工作台版本（另一版）", title: "01 開始", note: "", width: 1440, Component: Screen34 },
  { id: "xs1gH", group: "工作台版本（另一版）", title: "04 設計方案比較與決策", note: "", width: 1440, Component: Screen35 },
  { id: "kHdiq", group: "工作台版本（另一版）", title: "02 產品需求｜反問取代表單", note: "", width: 1440, Component: Screen36 },
  { id: "qvkMO", group: "工作台版本（另一版）", title: "03 研究中心｜證據與證言", note: "", width: 1440, Component: Screen37 },
  { id: "p9rrt", group: "工作台版本（另一版）", title: "05 開發原型｜AI 預檢", note: "", width: 1440, Component: Screen38 },
  { id: "r77x5", group: "工作台版本（另一版）", title: "06 測試驗證｜複測對照", note: "", width: 1440, Component: Screen39 },
  { id: "dOPtM", group: "工作台版本（另一版）", title: "07 決策紀錄｜回查依據", note: "", width: 1440, Component: Screen40 },
  { id: "m4po5u", group: "工作台版本（另一版）", title: "08 交付文件｜改版 PRD 與上線成效", note: "", width: 1440, Component: Screen41 },
  { id: "z67lo", group: "概念書版面提案", title: "方案 A・一句話拆解", note: "", width: 828, Component: Screen42 },
  { id: "sfpT6", group: "概念書版面提案", title: "方案 B・情境故事線", note: "", width: 828, Component: Screen43 },
  { id: "ZVqIF", group: "概念書版面提案", title: "方案 C・證據雷達", note: "", width: 828, Component: Screen44 },
]
