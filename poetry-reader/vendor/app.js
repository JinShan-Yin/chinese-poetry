(function(){
"use strict";
if (typeof Vue === "undefined"){
  document.body.insertAdjacentHTML("afterbegin",
    '<div style="padding:16px;font:14px/1.7 system-ui;color:#c00">未加载到本地 Vue 运行时（vendor/vue.global.prod.js）。请用 start.bat 启动后再访问。</div>');
  return;
}

var PAIRS = ""
+ "風风 雲云 龍龙 鳳凤 鳥鸟 馬马 魚鱼 車车 門门 見见 語语 詩诗 詞词 誰谁 歸归 聲声 書书 學学 國国 時时 東东 葉叶 開开 關关 難难 別别 無无 爲为 為为 與与 於于 萬万 億亿 兩两 雙双 對对 離离 亂乱 盡尽 斷断 絕绝 緣缘 綠绿 紅红 絲丝 線线 細细 終终 結结 給给 經经 練练 總总 續续 繼继 華华 燈灯 燒烧 煙烟 點点 熱热 愛爱 歡欢 樂乐 觀观 樓楼 臺台 軒轩 閣阁 園园 楊杨 楓枫 橋桥 樹树 蓮莲 蘭兰 霧雾 霽霁 陰阴 陽阳 晝昼 曉晓 暉晖 響响 聽听 聞闻 問问"
+ "讀读 講讲 說说 話话 談谈 論论 記记 識识 認认 許许 諾诺 謝谢 讓让 請请 諸诸 謂谓 誠诚 謹谨 謙谦 變变 邊边 遠远 還还 過过 這这 裡里 裏里 後后 從从 來来 會会 個个 們们 幾几 麼么 樣样 種种 類类 數数 計计 劃划 則则 規规 擇择 報报 據据 筆笔 紙纸 硯砚 賦赋 韻韵 調调 彈弹 飲饮 盃杯 壺壶 盤盘 飯饭 麵面 湯汤 藥药 醫医 傷伤 淚泪 憶忆 戀恋 歎叹 嘆叹 慶庆 賀贺 壽寿 願愿 夢梦 鏡镜 釵钗 鬢鬓 髮发 發发 額额 鬚须 須须 顏颜 臉脸 頰颊 脣唇 齒齿 頸颈 膽胆 腸肠 帶带 釧钏 蓀荪 澗涧 濤涛 瀟潇 漢汉 齊齐 魯鲁 衛卫 鄭郑 陳陈 陸陆 劉刘 張张 黃黄"
+ "劍剑 剛刚 劉刘 勞劳 勢势 勳勋 區区 華华 協协 單单 賣卖 買买 貴贵 費费 資资 賽赛 贊赞 趕赶 趙赵 躍跃 跡迹 踐践 蹟迹 軀躯 軍军 軒轩 軟软 較较 載载 輕轻 輛辆 輸输 轉转 辭辞 辯辩 農农 遙遥 遲迟 遷迁 選选 邊边 郵邮 鄉乡 鄰邻 釋释 針针 鈍钝 鈴铃 銀银 銅铜 鋒锋 錦锦 錯错 錢钱 鋼钢 錄录 鍾钟 鎖锁 鏡镜 鐘钟 鐵铁 鑄铸"
+ "長长 門门 閉闭 開开 閒闲 間间 閔闵 閩闽 閱阅 闆板 闊阔 闌阑 闈闱 關关 陣阵 階阶 際际 隨随 險险 隱隐 難难 雖然 雖虽 雞鸡 離离 難难 靈灵 靜静 韌韧 頁页 頂顶 項项 順顺 須须 須须 預预 頌颂 頗颇 領领 頭头 頻频 顆颗 題题 額额 顛颠 顧顾 顯显 風风 颯飒 飛飞 飢饥 飽饱 飾饰 餘余 館馆 饑饥 馬马 駕驾 騁骋 馳驰 駐驻 騰腾 驅驱 驟骤 驚惊 骨骨 體体 髮发 鬥斗 鬧闹 鬱郁 魂魂 魚鱼 魯鲁 鮮鲜 鴻鸿 鵲鹊 鶴鹤 麗丽 麥麦 黨党 齡龄 龜龟"
+ "兒儿 內内 冊册 凍冻 勁劲 動动 勝胜 醫医 匱匮 匯汇 彙汇 厲厉 參参 叢丛 吳吴 呂吕 喚唤 喪丧 喬乔 嘗尝 噴喷 圍围 圖图 團团 壓压 壞坏 壯壮 夠够 夢梦 夾夹 奪夺 奮奋 婦妇 嬰婴 孫孙 寧宁 寶宝 寫写 寵宠 屆届 層层 屬属 岡冈 島岛 嶺岭 峽峡 巒峦 幣币 帥帅 師师 帳帐 幹干 廣广 莊庄 廬庐 彥彦 徹彻 恆恒 悅悦 恆恒 惡恶 惱恼 慚惭 慣惯 憑凭 憐怜 懇恳 應应 懷怀 懸悬 懶懒 戀恋 戰战 戲戏 戶户 拋抛 掛挂 採采 換换 揮挥 搖摇 搶抢 攜携 擠挤 擔担 據据 擴扩 擺摆 攝摄 敘叙 敗败 敵敌 整個 收收"
+ "曠旷 曬晒 棟栋 條条 棄弃 殘残 殺杀 毀毁 氣气 氫氢 濃浓 灑洒 濕湿 瀉泻 瀾澜 澀涩 濱滨 潛潜 瀋沈 顧顾 滅灭 滾滚 湯汤 滯滞 滲渗 滄沧 滬沪 漲涨 澤泽 濟济 濁浊 濤涛 灣湾 瀾澜 煉炼 爛烂 爭争 牆墙 獨独 獲获 獻献 獸兽 現现 環环 瓊琼 產产 畢毕 當当 疊叠 瘋疯 療疗 癡痴 癢痒 癖癖 皺皱 盞盏 監监 蓋盖 盜盗 睜睁 瞞瞒 矯矫 礦矿 碼码 磚砖 礎础 礙碍 祿禄 禍祸 禱祷 禪禅 禮礼 稅税 稈秆 穀谷 積积 稱称 穩稳 窮穷 竄窜 競竞 笻筇 節节 範范 築筑 簡简 籃篮 類类 糧粮 糾纠 紀纪 約约 級级 純纯 紗纱 紋纹 納纳 紛纷 素素 索索 累累 紮扎 組織 綱纲 網网 維维 綿绵 緊紧 緒绪 罷罢 羨羡 義义 習习 翻翻 耀耀 老老 聯联 聰聪 肅肃 脅胁 脈脉 脆脆 腳脚 膚肤 膠胶 膩腻 艱艰 艷艳 藝艺 蘆芦 蘇苏 蘊蕴 虛虚 蚊蚊 蠟蜡 蠻蛮 補补 裝装 製制 複复 襪袜 規规 覽览 覺觉 觀观 觸触"
+ "請请 議议 護护 豐丰 豬猪 貓猫 貝贝 負负 財财 貢贡 貨货 販贩 貪贪 責责 貴贵 貸贷 貿贸 賀贺 賓宾 賜赐 賞赏 賠赔 賢贤 賦赋 質质 賬账 賭赌 賴赖 購购 贈赠 贊赞 趕赶 趨趋 踐践 蹤踪 軍军 軒轩 辛辛 辭辞 農农 邊边 郎郎 郭郭 酬酬 酸酸 醫医 釋释 釀酿 釣钓 鈔钞 鈴铃 鉤钩 銜衔 銳锐 銷销 鋤锄 鋪铺 鍊炼 鍵键 鍾钟 鎊镑 鎖锁 鎮镇 鏈链 鐮镰 閃闪 陝陕 陸陆 隊队 隸隶 雖虽 雛雏 霜霜 霽霁 靂雳 靜静 韓韩 韻韵 頒颁 頓顿 頭头 頸颈 顆颗 顧顾 顯显 飄飘 驅驱 驗验 骯肮 髒脏 鬧闹 鬆松 鬍胡 鬚须 鬱郁 鮮鲜 鯉鲤 鯨鲸 鱗鳞 鳥鸟 鳴鸣 鴉鸦 鴦鸯 鴛鸳 鴨鸭 鴻鸿 鵲鹊 鵬鹏 鶯莺 鶴鹤 鷹鹰 鷗鸥 鸞鸾 麗丽 黴霉 點点 黨党 齊齐 齒齿 齡龄 龍龙 龜龟";

var T2S = {}, S2T = {};
PAIRS.split(/\s+/).forEach(function(pair){
  if (pair.length !== 2 || pair[0] === pair[1]) return;
  T2S[pair[0]] = pair[1];
  if (!S2T[pair[1]]) S2T[pair[1]] = pair[0];
});
function convert(text, map){
  var out = "";
  for (var i = 0; i < text.length; i++){
    var ch = text.charAt(i);
    out += (map[ch] || ch);
  }
  return out;
}

var GROUPS = [
  { name: "唐诗", members: ["全唐诗", "御定全唐詩", "水墨唐诗"] },
  { name: "宋", members: ["全宋诗", "宋词"] },
  { name: "元明清", members: ["元曲", "五代诗词", "纳兰性德"] },
  { name: "经与辞", members: ["诗经", "楚辞", "论语", "四书五经"] },
  { name: "别集", members: ["曹操诗集", "幽梦影"] },
  { name: "蒙学", members: ["蒙学"] },
  { name: "索引", members: ["作者小传"] }
];

function esc(s){
  return String(s == null ? "" : s).replace(/[&<>"']/g, function(c){
    return {"&":"&amp;","<":"&lt;",">":"&gt;","\"":"&quot;","'":"&#39;"}[c];
  });
}
function num(n){ return Number(n || 0).toLocaleString("zh-CN"); }

Vue.createApp({
  data: function(){
    return {
      stats: { total: 0, collections: [] },
      facets: [],
      state: { q: "", collections: [], dynasty: "", genre: "", author: "", sort: "rel", page: 1, size: 20 },
      result: null, loading: false, error: "",
      detail: null, detailLoading: false, detailError: "",
      currentId: null, copyLabel: "复制全文",
      showDetail: false, noDetail: true, showTree: false,
      altQuery: null,
      narrow1180: false, narrow820: false,
      closed: {}, authorList: [], jumpTo: "",
      hotWords: ["明月", "春风", "黄河", "相思", "孤舟"],
      authorTimer: 0
    };
  },
  computed: {
    treeGroups: function(){
      var known = {}, buckets = {};
      GROUPS.forEach(function(g){ buckets[g.name] = []; g.members.forEach(function(m){ known[m] = g.name; }); });
      buckets["其他"] = [];
      (this.stats.collections || []).forEach(function(it){
        var g = known[it[0]] || "其他";
        buckets[g].push({ name: it[0], count: it[1] || 0 });
      });
      var order = GROUPS.map(function(g){ return g.name; }).concat(["其他"]);
      return order.filter(function(n){ return buckets[n] && buckets[n].length; }).map(function(n){
        var list = buckets[n];
        return { name: n, nodes: list, sum: list.reduce(function(a, b){ return a + b.count; }, 0) };
      });
    },
    dynastyOpts: function(){
      var m = {};
      (this.facets || []).forEach(function(f){ var d = f[2] || "其他"; m[d] = (m[d] || 0) + (f[3] || 0); });
      return Object.keys(m).map(function(k){ return { k: k, v: m[k] }; }).sort(function(a, b){ return b.v - a.v; });
    },
    genreOpts: function(){
      var m = {};
      (this.facets || []).forEach(function(f){ var g = f[1] || "其他"; m[g] = (m[g] || 0) + (f[3] || 0); });
      return Object.keys(m).map(function(k){ return { k: k, v: m[k] }; }).sort(function(a, b){ return b.v - a.v; });
    },
    condList: function(){
      if (!this.result) return [];
      var q = this.result.query, out = [];
      if (q.collections) out.push("集子：" + q.collections.split(",").join("、"));
      if (q.dynasty) out.push("朝代：" + q.dynasty);
      if (q.genre) out.push("体裁：" + q.genre);
      if (q.author) out.push("作者含「" + q.author + "」");
      return out;
    },
    pagesList: function(){
      if (!this.result) return [];
      var page = this.result.query.page, pages = this.result.pages;
      if (pages <= 1) return [];
      var start = Math.max(1, page - 3), end = Math.min(pages, start + 6);
      start = Math.max(1, end - 6);
      var out = [];
      if (start > 1) out.push({ n: 0 });
      for (var i = start; i <= end; i++) out.push({ n: i });
      if (end < pages) out.push({ n: 0 });
      return out;
    },
    detailLines: function(){
      if (!this.detail) return [];
      return String(this.detail.content || "").split(/\r?\n/).filter(function(x){ return x.trim(); });
    },
    detailRows: function(){
      var d = this.detail;
      if (!d) return [];
      var rows = [];
      rows.push({ k: "作者", v: d.author || "—" });
      rows.push({ k: "朝代", v: d.dynasty || "—" });
      rows.push({ k: "集子", v: d.collection || "—" });
      if (d.book && d.book !== d.collection) rows.push({ k: "篇目", v: d.book });
      if (d.genre) rows.push({ k: "体裁", v: d.genre });
      rows.push({ k: "字数", v: num(d.length) + " 字" });
      if (d.hot) rows.push({ k: "热度", v: num(d.hot) });
      if (d.strains) rows.push({ k: "平仄", v: d.strains, mono: true });
      rows.push({ k: "来源", v: d.source_file || "—", mono: true });
      return rows;
    },
    rawJson: function(){
      if (!this.detail || !this.detail.raw) return "";
      return JSON.stringify(this.detail.raw, null, 2);
    },
    scrimOn: function(){
      return (this.narrow820 && this.showTree) || (this.narrow1180 && this.showDetail);
    }
  },
  methods: {
    fmt: function(n){ return num(n); },
    isSel: function(name){ return this.state.collections.indexOf(name) >= 0; },
    bodyHtml: function(it){
      var s = it.snippet || { before: "", hit: "", after: "" };
      var html = esc(s.before) + (s.hit ? "<mark>" + esc(s.hit) + "</mark>" : "") + esc(s.after);
      if (!html.trim()) html = '<span class="muted">（该条目暂无正文，作者小传类条目会出现此情况）</span>';
      return html;
    },
    toggleGroup: function(name){
      var c = {};
      for (var k in this.closed) c[k] = this.closed[k];
      c[name] = !c[name];
      this.closed = c;
    },
    toggleColl: function(name){
      var i = this.state.collections.indexOf(name);
      if (i >= 0) this.state.collections.splice(i, 1);
      else this.state.collections.push(name);
      this.state.page = 1;
      this.search();
      if (this.narrow820) this.showTree = false;
    },
    selectAll: function(){
      this.state.collections = [];
      this.state.page = 1;
      this.search();
      if (this.narrow820) this.showTree = false;
    },
    applyFilter: function(){ this.state.page = 1; this.search(); },
    resetFilters: function(){
      this.state.collections = [];
      this.state.dynasty = "";
      this.state.genre = "";
      this.state.author = "";
      this.state.page = 1;
      this.search();
    },
    onAuthorInput: function(){
      var self = this;
      clearTimeout(this.authorTimer);
      this.authorTimer = setTimeout(function(){ self.state.page = 1; self.search(); }, 300);
      if (this.state.author && this.state.author.length <= 6){
        fetch("/api/authors?q=" + encodeURIComponent(this.state.author))
          .then(function(r){ return r.json(); })
          .then(function(d){ self.authorList = (d.items || []).map(function(x){ return x.name; }); })
          .catch(function(){});
      }
    },
    quickSearch: function(w){ this.state.q = w; this.state.page = 1; this.search(); },
    doSearchFromTop: function(){ this.state.page = 1; this.search(); },
    fetchSearch: function(q){
      var p = new URLSearchParams();
      p.set("q", q || "");
      p.set("collections", this.state.collections.join(","));
      p.set("dynasty", this.state.dynasty || "");
      p.set("genre", this.state.genre || "");
      p.set("author", this.state.author || "");
      p.set("sort", this.state.sort || "rel");
      p.set("page", String(this.state.page || 1));
      p.set("size", String(this.state.size || 20));
      return fetch("/api/search?" + p.toString()).then(function(r){
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      });
    },
    search: function(){
      var self = this;
      this.loading = true;
      this.error = "";
      this.altQuery = null;
      return this.fetchSearch(this.state.q).then(function(d){
        if (d.total === 0 && self.state.q){
          var alt = convert(self.state.q, S2T);
          if (alt === self.state.q) alt = convert(self.state.q, T2S);
          if (alt !== self.state.q){
            return self.fetchSearch(alt).then(function(d2){
              if (d2.total > 0){ self.altQuery = alt; return d2; }
              return d;
            });
          }
        }
        return d;
      }).then(function(d){
        self.result = d;
        self.loading = false;
      }).catch(function(e){
        self.error = "检索失败：" + e.message;
        self.result = null;
        self.loading = false;
      });
    },
    goPage: function(p){
      if (!this.result) return;
      p = parseInt(p, 10);
      if (!(p >= 1 && p <= this.result.pages) || p === this.result.query.page) return;
      this.state.page = p;
      this.search();
      var box = document.querySelector(".scrollarea");
      if (box) box.scrollTop = 0;
    },
    doJump: function(){
      var p = parseInt(this.jumpTo, 10);
      if (p >= 1 && this.result && p <= this.result.pages) this.goPage(p);
      else this.jumpTo = "";
    },
    openDetail: function(id){
      var self = this;
      this.currentId = id;
      this.showDetail = true;
      this.noDetail = false;
      this.detail = null;
      this.detailError = "";
      this.detailLoading = true;
      this.copyLabel = "复制全文";
      fetch("/api/poem?id=" + encodeURIComponent(id)).then(function(r){
        if (!r.ok) return r.json().then(function(e){ throw new Error(e.error || ("HTTP " + r.status)); });
        return r.json();
      }).then(function(d){
        self.detail = d;
        self.detailLoading = false;
      }).catch(function(e){
        self.detailError = "读取失败：" + e.message;
        self.detailLoading = false;
      });
    },
    closeDetail: function(){ this.showDetail = false; this.noDetail = true; },
    toggleTree: function(){ this.showTree = !this.showTree; },
    scrimClose: function(){
      if (this.narrow820 && this.showTree){ this.showTree = false; return; }
      if (this.narrow1180 && this.showDetail) this.closeDetail();
    },
    copyAll: function(){
      var self = this, d = this.detail;
      if (!d) return;
      var text = (d.title ? d.title + "\n" : "") + (d.author ? d.author + "\n" : "") + (d.content || "");
      function done(ok){
        self.copyLabel = ok ? "已复制" : "复制失败";
        setTimeout(function(){ self.copyLabel = "复制全文"; }, 1600);
      }
      if (navigator.clipboard && navigator.clipboard.writeText){
        navigator.clipboard.writeText(text).then(function(){ done(true); }, function(){ done(false); });
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); done(true); } catch (e){ done(false); }
        document.body.removeChild(ta);
      }
    },
    locate: function(){
      if (!this.detail) return;
      var card = document.querySelector('.card[data-cid="' + this.detail.id + '"]');
      if (card) card.scrollIntoView({ block: "center", behavior: "smooth" });
    },
    syncNarrow: function(){
      this.narrow1180 = window.matchMedia("(max-width:1180px)").matches;
      this.narrow820 = window.matchMedia("(max-width:820px)").matches;
    },
    applyUrl: function(){
      var sp = new URLSearchParams(window.location.search);
      var self = this;
      if (sp.get("q") !== null) this.state.q = sp.get("q");
      if (sp.get("collections")) this.state.collections = sp.get("collections").split(",").filter(Boolean);
      if (sp.get("dynasty")) this.state.dynasty = sp.get("dynasty");
      if (sp.get("genre")) this.state.genre = sp.get("genre");
      if (sp.get("author")) this.state.author = sp.get("author");
      if (sp.get("sort")) this.state.sort = sp.get("sort");
      if (sp.get("size")) this.state.size = parseInt(sp.get("size"), 10) || 20;
      if (sp.get("page")) this.state.page = parseInt(sp.get("page"), 10) || 1;
      var deep = sp.get("id");
      if (deep) setTimeout(function(){ self.openDetail(deep); }, 80);
    },
    loadStats: function(){
      var self = this;
      return fetch("/api/stats").then(function(r){
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      }).then(function(s){
        self.stats = { total: s.total || 0, collections: s.collections || [] };
        self.facets = s.facets || [];
        self.applyUrl();
        self.search();
      }).catch(function(e){
        self.error = "无法读取统计信息：" + e.message;
      });
    }
  },
  mounted: function(){
    this.syncNarrow();
    window.addEventListener("resize", this.syncNarrow);
    this.loadStats();
  }
}).mount("#root");
})();
