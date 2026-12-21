---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: bec675b868f819ce99bdb8c533c77bde_311c7a8ef3ee11f195f5525400f8a581
    ReservedCode1: NB1SDjj+p4ZdqE3UUHxgEjXdhm9H1w7ZqvW2f3OH517fmnkFKNdk1L92twdT8jGof6aXGUvysxiomG0C9WsDjAheVRX3OL5shRHDbXcM/cDUWf50tihnCfKdkCr2uTZlW4yfMc3DAh+EikD9r/wuUGhHJzd3eXE1qJpmoWKgetm6IY9cdyUHtQIAoLw=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: bec675b868f819ce99bdb8c533c77bde_311c7a8ef3ee11f195f5525400f8a581
    ReservedCode2: NB1SDjj+p4ZdqE3UUHxgEjXdhm9H1w7ZqvW2f3OH517fmnkFKNdk1L92twdT8jGof6aXGUvysxiomG0C9WsDjAheVRX3OL5shRHDbXcM/cDUWf50tihnCfKdkCr2uTZlW4yfMc3DAh+EikD9r/wuUGhHJzd3eXE1qJpmoWKgetm6IY9cdyUHtQIAoLw=
---

# chinese-poetry 中文古典诗歌数据集 · 完整使用手册

> 适用对象：需要在本地读取、检索、入库或二次开发 `chinese-poetry` 数据的开发者与研究者。
> 本手册基于本机实际安装的副本（安装路径 `D:\ProgramData\chinese-poetry`）逐目录核对编写，所有记录数、文件数、字段名均为实测结果，示例代码可直接在本机运行。

---

## 一、安装位置与环境概览

### 1.1 安装位置

| 项目 | 值 |
| --- | --- |
| 数据根目录 | `D:\ProgramData\chinese-poetry` |
| 目录性质 | 纯静态 JSON 数据集（非可执行程序、非 Python 包、无需 pip 安装） |
| 仓库地址 | https://github.com/chinese-poetry/chinese-poetry |
| 许可证 | MIT |
| 版本元数据 | 目录内**没有** `.git`，无法读取 commit 号；如需精确版本，需向分发者索取或自行重新 clone |
| 总体量 | 2 285 个文件，约 354.5 MB |
| 依赖 | 无运行时依赖；仓库自带 `requirements.txt` 仅含 `pytest==5.3.2`（用于 JSON 校验测试） |

**重要认知**：这是一份"数据 + 少量脚本"的资料库，不是软件包。所谓"安装"只是把仓库文件放到磁盘上；"使用"就是直接用 JSON 解析器读取文件。因此不存在启动服务、注册环境变量之类的步骤。

### 1.2 顶层文件说明

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `README.md` | 文件 | 项目总览：数据来源、数据集清单、案例、贡献方式、License |
| `LICENSE` | 文件 | MIT 许可证全文 |
| `requirements.txt` | 文件 | 仅 `pytest==5.3.2`，供 `test_poetry.py` 使用 |
| `test_poetry.py` | 文件 | JSON 合法性校验脚本，自动遍历所有以中文命名的目录逐个 `json.loads` |
| `log.log` | 文件 | 上游生成过程中的日志（内容为乱码化的 GBK 路径），无实际用途，可忽略 |
| `_config.yml` / `.travis.yml` / `.github/` | 文件/目录 | GitHub Pages 与 CI 配置 |
| `images/` | 目录 | 9 个 README 用配图，约 2.9 MB，非数据 |
| `loader/` | 目录 | Python 数据加载器（见 3.17） |
| `rank/` | 目录 | 诗词网络搜索热度（知名度）数据（见 3.15） |
| `strains/` | 目录 | 诗词平仄格律推导数据（见 3.16） |
| 其余中文目录 | 目录 | 15 个正数据集，见下表 |

### 1.3 目录总览与数据体量

| 目录 | 文件数 | 体积 | 记录数（实测） | 主要格式 | 简/繁 |
| --- | ---: | ---: | ---: | --- | --- |
| `全唐诗` | 634 | 141.8 MB | 唐诗 57 607 + 宋诗 254 248 | 分片 JSON | 繁体 |
| `strains` | 314 | 104.1 MB | 311 861 | 分片 JSON | — |
| `rank` | 338 | 64.6 MB | 词 21 051 + 诗 311 861 | 分片 JSON | — |
| `御定全唐詩` | 901 | 19.7 MB | 43 103（900 卷） | 每卷 1 文件 | 繁体 |
| `宋词` | 29 | 15.1 MB | 21 053 + SQLite 21 050 | 分片 JSON + `ci.db` | 简体 |
| `元曲` | 1 | 4.0 MB | 11 057 | 单文件 JSON | 简体 |
| `蒙学` | 14 | 1.0 MB | 13 部蒙学读物 | 单文件 JSON | 繁体为主 |
| `五代诗词` | 16 | 0.3 MB | 花间集 498 + 南唐 45 | 分卷 JSON | 简体 |
| `四书五经` | 4 | 0.2 MB | 孟子 14 章 + 大学/中庸 各 1 对象 | 单文件 JSON | 繁体 |
| `诗经` | 2 | 0.2 MB | 305 | 单文件 JSON | 简体 |
| `楚辞` | 1 | 0.1 MB | 65 | 单文件 JSON | 简体 |
| `论语` | 2 | 0.1 MB | 20 篇 | 单文件 JSON | 简体 |
| `幽梦影` | 2 | 0.1 MB | 219 | 单文件 JSON | 简体 |
| `纳兰性德` | 2 | 0.1 MB | 258 | 单文件 JSON | 简体 |
| `水墨唐诗` | 2 | 0.1 MB | 176 | 单文件 JSON | 简体 |
| `曹操诗集` | 2 | 0.0 MB | 26 | 单文件 JSON | 简体 |
| `loader` | 2 | 0.0 MB | 14 个数据集配置 | .py + .json | — |

> 说明：`全唐诗` 目录内还包含 `唐诗三百首.json`（366 首，带 `tags`）、`唐诗补录.json`（1 首）、`表面结构字.json`（缺字构字法字典）、`authors.tang.json` / `authors.song.json`（作者小传）以及 `error/`（315 个历史上校验失败的文件备份，8.9 MB，**不要使用**）。`宋词` 目录内另有 `宋词三百首.json`（280 首，带 `tags`）。

---

## 二、通用约定（先读这一节，可省去大量重复理解）

### 2.1 编码与字符集

- 所有 JSON 文件均为 **UTF-8（无 BOM）**，读取时必须显式指定 `encoding='utf-8'`，否则在中文 Windows（默认 GBK）下会乱码或抛 `UnicodeDecodeError`。
- **简繁不统一**：`全唐诗`、`御定全唐詩`、`四书五经`、`蒙学`（部分）、`论语` 之外的多数集子为繁体；`宋词`、`元曲`、`诗经`、`楚辞`、`论语`、`幽梦影`、`纳兰性德`、`曹操诗集`、`水墨唐诗`、`五代诗词` 为简体。
- 繁体数据集**不做自动转换**，上游明确说明"转换后的字不符合上下文"。需要简体检索时应在应用层转换（见 4.8）。

### 2.2 两种顶层容器

| 形态 | 含义 | 典型文件 |
| --- | --- | --- |
| `list` | 顶层是记录数组 | `全唐诗/poet.tang.*.json`、`元曲/yuanqu.json`、`诗经/shijing.json` |
| `dict`（单对象） | 整个文件就是一条记录 | `四书五经/daxue.json`、`四书五经/zhongyong.json`、`蒙学/*.json`、`五代诗词/nantang/intro.json` |

读取代码必须先判类型，否则 `data[0]` 会得到 `KeyError: 0`。

### 2.3 分片命名规则（最容易误解的一点）

分片文件名中的数字是**该分片在全集中的起始偏移量（0-based record offset）**，不是卷号、不是编号：

```
poet.tang.0.json      -> 第 0     ~ 999   首
poet.tang.1000.json   -> 第 1000  ~ 1999  首
poet.tang.57000.json  -> 第 57000 ~ ...   首（末片，条数不足 1000）
```

- 实测：`poet.tang` 共 58 片（0 → 57000，步长 1000）；`poet.song` 共 255 片（0 → 254000，步长 1000）；`ci.song` 共 22 片（0 → 21000，步长 1000）再加一个特殊片 `ci.song.2019y.json`。
- **末片与部分分片条数可能不足 1000**，甚至为空数组（如 `全唐诗/error/poet.song.102000.json` 就是 `[]`）。统计时不能"片数 × 1000"。
- 排序时必须按数字排序：`sorted(files)` 会得到 `1000.json` 在 `0.json` 之前的字典序，需用 `int(序号)` 作 key。

### 2.4 正文字段名不统一（`tag` 概念）

同一份"正文"在不同数据集里叫不同名字，这是 `loader/datas.json` 用 `tag` 字段描述的核心原因：

| tag | 出现位置 |
| --- | --- |
| `paragraphs` | 全唐诗、宋词、元曲、御定全唐詩、论语、四书五经、蒙学（部分）、五代诗词、水墨唐诗、曹操诗集 |
| `content` | 诗经、楚辞、幽梦影、蒙学（部分，如 `dizigui.json`、`tangshisanbaishou.json`） |
| `para` | 纳兰性德（`纳兰性德/纳兰性德诗集.json` 用 `para`，**不是** `paragraphs`） |

正文类型也不统一：`paragraphs` / `content` / `para` 绝大多数是 `list[str]`（一句一段），但 `幽梦影/comments` 中的 `content` 是**单个字符串**，`comment` 是 `list[str]`。

### 2.5 `id` 字段

`全唐诗` 中每首诗都带一个 UUID 形式的 `id`（如 `3ad6d468-7ff1-4a7b-8b24-a27d70d00ed4`），`strains` 目录用**同一个 id** 关联平仄数据。这是全库唯一可靠的跨目录外键，务必保留。`rank` 目录则不提供 id，靠**数组下标一一对应**。

### 2.6 路径与中文文件名

- 目录名、文件名均为中文，Python 3 可直接处理，但请使用 `pathlib.Path` 或 `os.path.join` 拼接。
- Windows 控制台默认代码页 936，`print` 中文可能报 `UnicodeEncodeError`，建议先执行 `chcp 65001` 或改用文件输出。

---

## 三、各数据集详解

### 3.1 全唐诗 / 全宋诗（`全唐诗/`）

**定位**：体量最大、最常用的诗数据集。含《全唐诗》57 607 首与《全宋诗》254 248 首。**注意：这里没有词**，词在 `宋词/`。

**目录结构**

```
全唐诗/
├── poet.tang.0.json ~ poet.tang.57000.json     58 片，57 607 首
├── poet.song.0.json ~ poet.song.254000.json    255 片，254 248 首
├── authors.tang.json                            唐代作者小传
├── authors.song.json                            宋代作者小传（3.4 MB，最大单文件）
├── 唐诗三百首.json                               366 首，带 tags
├── 唐诗补录.json                                 1 首，带 notes
├── 表面结构字.json                               缺字/构字法字典
├── error/                                       315 个历史错误备份，勿用
└── README.md
```

**分片规则**：每片（除末片）1 000 条，文件名数字 = 起始偏移，见 2.3。

**诗记录字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `author` | str | 作者名，繁体。如 `太宗皇帝`、`駱賓王` |
| `title` | str | 诗题，多首同题用空格 + 汉字序号，如 `帝京篇十首 一` |
| `paragraphs` | list[str] | 正文，一句（一联）一个元素 |
| `id` | str | UUID，与 `strains` 对应 |
| `tags` | list[str] | **可选**，仅 `唐诗三百首.json` 等精选集有，如 `["唐诗三百首","咏物","五言律诗"]` |
| `notes` | list[str] | **可选**，仅 `唐诗补录.json` 等少部分记录有 |

> 上游 README 示例里出现的 `note`（单数）在本机数据集的 `poet.*.json` 中**不存在**，切勿按 `note` 硬编码取值；用 `.get('notes')` / `.get('note')` 双保险。

**作者文件字段**：`[{"name": "太宗皇帝", "desc": "帝姓李氏，諱世民……"}]`。

**特殊文件**

- `表面结构字.json`：`dict`，键是形如 `{上休下鳥}`、`{氵不}` 的"构字描述"，值用于校勘缺字，日常读取可忽略。
- `error/`：315 个文件（含 `authors.*.json`），是上游把校验不过的历史版本挪到这里留档，**不是补充数据**，统计时务必跳过。

### 3.2 宋词（`宋词/`）

**定位**：全宋词 21 050 首（简体），另有 2019 年补录 3 首。**词没有 `title`，标题即词牌**。

**目录结构**

```
宋词/
├── ci.song.0.json ~ ci.song.21000.json   22 片，21 050 首
├── ci.song.2019y.json                     2019 年补录，3 首（文件名以 y 结尾，特殊）
├── author.song.json                       1 564 位作者小传
├── 宋词三百首.json                         280 首，带 tags
├── ci.db                                  SQLite 版本（21 050 行）
├── main.py                                由 ci.db 反向生成 JSON 的脚本
├── UpdateCi.py                            上游更新脚本
└── README.md
```

**词记录字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `author` | str | 作者 |
| `rhythmic` | str | 词牌名，如 `清平乐`、`感皇恩` |
| `paragraphs` | list[str] | 正文，按句切分 |

**作者文件字段**：`name`、`description`（长简介，含创作风格与代表作）、`short_description`（截断版）。注意此处用 `description`，而 `全唐诗` 的作者文件用 `desc`。

**`ci.db` 结构（SQLite）**

```sql
CREATE TABLE "ci" (
  "value"    INTEGER NOT NULL PRIMARY KEY,  -- 行号，从 1 开始
  "rhythmic" VARCHAR(255) NOT NULL,         -- 词牌
  "author"   VARCHAR(255) NOT NULL,         -- 作者
  "content"  TEXT                           -- 全文，换行符 \n 分隔句
);
CREATE TABLE "ciauthor" (
  "value"      INTEGER NOT NULL PRIMARY KEY,
  "name"       VARCHAR(255) NOT NULL,
  "long_desc"  TEXT,
  "short_desc" TEXT
);
```

实测：`ci` 21 050 行、`ciauthor` 1 564 行。`main.py` 就是把 `ci.content.split('\n')` 还原成 `paragraphs` 数组再分片导出，说明 JSON 与数据库内容同源。**`ci.db` 不保证持续维护**，官方建议以 JSON 为准。

### 3.3 元曲（`元曲/`）

**定位**：元曲（散曲/杂剧唱词）11 057 条，单文件，简体。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `dynasty` | str | 固定为 `"yuan"`，无实际信息量 |
| `author` | str | 作者，如 `关汉卿` |
| `title` | str | 曲牌/折目，格式为 `剧名・宫调/曲牌`，如 `诈妮子调风月・仙吕/点绛唇` |
| `paragraphs` | list[str] | 正文 |

读取示例：`元曲/yuanqu.json`（4.0 MB，一次性 `json.load` 约占用 30–50 MB 内存，可接受）。

### 3.4 五代诗词（`五代诗词/`）

**结构**

```
五代诗词/
├── huajianji/
│   ├── huajianji-0-preface.json   序（1 条）
│   ├── huajianji-1-juan.json ~ huajianji-9-juan.json   卷一 ~ 卷九
│   ├── huajianji-x-juan.json      卷十（用字母 x 表示 10）
│   └── README.md
└── nantang/
    ├── poetrys.json   45 首
    ├── authors.json   2 位作者（李璟、李煜）
    ├── intro.json     书名与简介
    └── README.md
```

**花间集**：合计 498 条，每卷约 48–50 首。字段 `title` / `author` / `rhythmic` / `paragraphs` / `notes`（注释为带序号的赏析文字，如 `1.小山--写女子的隔夜残妆……`）。

**南唐二主词**：`poetrys.json` 字段 `title` / `author` / `rhythmic` / `paragraphs` / `notes`；`authors.json` 字段 `name` / `desc`；`intro.json` 是 `{title, desc}`，其中 `desc` 为**数组**（两段简介）而非字符串。

> 与《全唐诗》《全宋词》存在**合理重复**（五代十国跨代收录），去重时应按 `(author, title, paragraphs[0])` 判断，不要按作者去重。

### 3.5 御定全唐詩（`御定全唐詩/`）

**定位**：以《御定全唐詩》（四库全书本）为底本重新整理的版本，**按卷组织**，繁体，43 103 条，900 个文件。

**结构**：`json/001.json` ~ `json/900.json`，一个文件 = 一卷。文件名是**卷号**（不是偏移量），不足三位补零。

**记录字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | str | 诗题（同题多首可能合并为一条，如 `帝京篇十首`） |
| `author` | str | 作者 |
| `biography` | str | 作者生平，取自《全唐詩》原文；**大量为空字符串** |
| `paragraphs` | list[str] | 正文 |
| `notes` | list[str] | 注释；带括号的是原文夹注，不带括号的是整理者所加；常含空字符串 `""` |
| `volume` | str | 卷名，如 `卷一`、`卷七百九十五` |
| `no#` | str/int | 卷内序号。**键名含 `#`**，访问需 `rec["no#"]` 或 `rec.get("no#")` |

**与 `全唐诗/` 的关系**：两套数据来自不同整理源，**不是同一批数据的两种格式**——诗句断句粒度（御定本一行含两联）、分卷方式、作者小传位置都不同。做统计时**不要合并去重后当全集**，应按用途二选一。

### 3.6 诗经（`诗经/`）

单文件 `shijing.json`，305 条（含《小雅》笙诗等），简体。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | str | 篇名，如 `关雎` |
| `chapter` | str | 大类：`国风` / `小雅` / `大雅` / `周颂` / `鲁颂` / `商颂`（实测 6 类） |
| `section` | str | 小类：`周南`、`召南`……（实测 30 个） |
| `content` | list[str] | 正文，按句切分 |

### 3.7 楚辞（`楚辞/`）

单文件 `chuci.json`，65 条，简体。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | str | 篇名，如 `离骚` |
| `section` | str | 所属组，如 `离骚`、`九歌`、`天问` |
| `author` | str | 作者，如 `屈原` |
| `content` | list[str] | 正文 |

### 3.8 论语（`论语/`）

单文件 `lunyu.json`，20 条 = 20 篇，简体。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `chapter` | str | 篇名（中文），如 `学而篇`、`为政篇` |
| `paragraphs` | list[str] | 每章文字，一个元素一句 |

### 3.9 四书五经（`四书五经/`）

仅 3 部：`daxue.json`（大学）、`zhongyong.json`（中庸）、`mengzi.json`（孟子）。繁体。

**结构不一致，必须判类型**：

| 文件 | 顶层类型 | 记录数 | 字段 |
| --- | --- | --- | --- |
| `daxue.json` | `dict`（单对象） | 1 | `chapter`（`大學`）、`paragraphs` |
| `zhongyong.json` | `dict`（单对象） | 1 | `chapter`（`中庸`）、`paragraphs` |
| `mengzi.json` | `list` | 14 | `chapter`（`梁惠王上` 等）、`paragraphs` |

《诗经》《尚书》《礼记》等其余经典散落在 `诗经/`、`论语/` 等目录，本目录不重复收录（`loader/datas.json` 亦注明"其他文件不符合两层结构"）。

### 3.10 蒙学（`蒙学/`）

13 部蒙学读物，**全部为 `dict`（每个文件一个对象）**，字段最不统一：

| 文件 | 书名 | 作者 | 正文字段 | 体量 |
| --- | --- | --- | --- | --- |
| `baijiaxing.json` | 百家姓 | 佚名 | `paragraphs` | 71 行 |
| `qianziwen.json` | 千字文 | 周興嗣 | `paragraphs` | 250 行 |
| `sanzijing-new.json` | 三字經（新版） | 王應麟 | `paragraphs` | 131 行 |
| `sanzijing-traditional.json` | 三字經（傳統版） | 王應麟 | `paragraphs` | 96 行 |
| `zhuzijiaxun.json` | 朱子家訓 | 朱柏廬 | `paragraphs` | 51 行 |
| `dizigui.json` | 弟子規 | 李毓秀 | `content` | 8 段 |
| `qianjiashi.json` | 千家詩 | — | `content` | 4 段 |
| `tangshisanbaishou.json` | 唐詩三百首 | — | `content` | 7 段 |
| `guwenguanzhi.json` | 古文觀止 | — | `abstract` + `content` | 3 + 12 段 |
| `shenglvqimeng.json` | 聲律啓蒙 | 車萬育 | `abstract` + `content` | 210 + 2 段 |
| `youxueqionglin.json` | 幼學瓊林 | 程登吉 | `abstract` + `content` | 104 + 4 段 |
| `zengguangxianwen.json` | 增廣賢文 | 佚名 | `abstract` + `content` | 164 + 2 段 |
| `wenzimengqiu.json` | 文字蒙求 | 王筠 | `abstract` + `preface` + `content` | 116 + 7 + 4 段 |

字段含义：`title` 书名；`author` 作者（无则省略）；`tags` 版本/朝代标签（可省略，如 `傳統版`、`北宋`、`南北朝`）；`abstract` 篇目/纲目式摘要；`preface` 序言；`content` / `paragraphs` 正文。

> 注意 `sanzijing-new.json` 与 `sanzijing-traditional.json` 是**同一部书的新旧两版**，全量统计需去重。

### 3.11 纳兰性德（`纳兰性德/`）

单文件 `纳兰性德诗集.json`，258 条，简体。**正文字段名是 `para`，不是 `paragraphs`**：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `title` | str | 词/诗题，如 `长相思·山一程` |
| `para` | list[str] | 正文 |
| `author` | str | 固定 `纳兰性德` |

这也正是 `loader/datas.json` 中该数据集 `tag` 为 `para` 的原因。

### 3.12 曹操诗集（`曹操诗集/`）

单文件 `caocao.json`，26 条，简体。字段只有 `title` 与 `paragraphs`，**没有 `author`**（作者恒定，省略了）。读取时不要假定 `author` 一定存在。

### 3.13 水墨唐诗（`水墨唐诗/`）

单文件 `shuimotangshi.json`，176 条，简体。字段：`title`、`author`、`paragraphs`，外加 `prologue`（赏析/背景导读，字符串）。

适用场景：需要"诗 + 解读"的教学型应用；纯诗歌语料训练时应剔除 `prologue`。

### 3.14 幽梦影（`幽梦影/`）

单文件 `youmengying.json`，219 条，简体。清代张潮的格言小品集，结构特殊：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `content` | str | **单个字符串**，一条格言 |
| `comment` | list[str] | 他人评语，`姓名曰：……` 格式，可能为空数组 |

例：`{"content": "读经宜冬，其神专也；读史宜夏，其时久也……", "comment": ["曹秋岳曰：可想见其南面百城时。", ...]}`

### 3.15 rank（`rank/`）—— 诗词知名度/热度

**用途**：以"作者 + 作品名"为关键词抓取搜索引擎结果数，作为"知名度"排序依据。数据与诗歌数据**逐文件、逐下标一一对应**。

```
rank/
├── ci/    23 个文件（21 051 条），对应 宋词/ci.song.*.json
├── poet/  313 个文件（311 861 条），对应 全唐诗/poet.tang.*.json 与 poet.song.*.json
└── server.js  上游抓取脚本（Node.js），普通使用者无需运行
```

**字段**

| 字段 | 说明 |
| --- | --- |
| `author` | 作者（便于人工核对，非外键） |
| `rhythmic` / `title` | 词牌 / 诗题 |
| `baidu` | 百度结果数 |
| `so360` | 360 搜索结果数 |
| `bing` | 必应（中国版）结果数 |
| `bing_en` | 必应（国际版）结果数 |
| `google` | 谷歌结果数 |

注意：本机实测这些数值为 Python `int`（如 `"baidu": 20600`），但不同镜像或旧版本可能序列化为字符串，求和前建议统一 `int(r.get(k) or 0)`。搜索结果数随时间变化，仅作相对参考。上游 README 中亦把目录名写作 `rang`，属于笔误。

**覆盖率实测**：`rank/poet` 311 861 条、`rank/ci` 21 051 条，与诗、词数据基本一一对应（存在个位数差异，见 3.16）。

### 3.16 strains（`strains/`）—— 平仄格律

**用途**：为每首诗推导逐字平仄，便于格律校验、诗词生成、教学标注。

**结构**：`strains/json/` 下 313 个文件（311 861 条），文件与 `全唐诗` 的诗分片一一对应（如 `strains/json/poet.tang.0.json` ↔ `全唐诗/poet.tang.0.json`）。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `id` | str | UUID，**与诗记录的 `id` 直接相等**，可靠外键 |
| `strains` | list[str] | 与 `paragraphs` **逐行对应**的平仄串，如 `"平平平仄仄，平仄仄平平。"` |

符号说明（实测观察）：`平`=平声、`仄`=仄声；正文中的标点原样保留；另出现 `○` 与 `？`，用于标注读音无法判定或多音字位置——上游 README 未给出正式符号表，**业务中如需严格判定，建议只信 `平` / `仄`，把其它符号视为"未知"**。

**覆盖率实测**：诗侧共 311 855 条唯一 `id`，`strains` 侧 311 861 条，多出 6 条在诗数据中找不到对应 `id`（无"诗缺平仄"的情况）。因此用 `id` 建索引后，`strains` 里可能有少量孤儿记录，反查诗时必须容错。

因 `id` 可直接关联，取某首诗平仄的最稳写法是建 `id → strains` 字典，而不是依赖下标。

### 3.17 loader（`loader/`）—— 官方数据加载器

两个文件：`data_loader.py`（74 行）与 `datas.json`（配置，95 行）。

`datas.json` 结构：

```json
{
  "cp_path": "./",
  "datasets": {
    "tangsong": {
      "name": "全唐诗全宋诗",
      "id": 3,
      "path": "全唐诗/",
      "excludes": ["README.md", "表面结构字.json", "error", "authors.song.json", "authors.tang.json"],
      "tag": "paragraphs"
    }
  }
}
```

- `path` 指向**文件**则按单文件读取，指向**目录**则遍历（`excludes` 为跳过名单）。
- `tag` 指定取哪个字段作为正文（`paragraphs` / `content` / `para`）。
- `id` 是稳定编号（0–13），`PlainDataLoader.extract_with_ids([0,1,2])` 可按编号取数。

已内置的 14 个数据集（编号即 `id`）：

| id | key | 名称 |
| ---: | --- | --- |
| 0 | `wudai-huajianji` | 五代-花间集 |
| 1 | `wudai-nantang` | 五代-南唐 |
| 2 | `yuanqu` | 元曲 |
| 3 | `tangsong` | 全唐诗全宋诗 |
| 4 | `mengzi` | 四书五经-孟子 |
| 5 | `songci` | 宋词 |
| 6 | `youmengying` | 幽梦影 |
| 7 | `yudingquantangshi` | 御定全唐詩 |
| 8 | `caocao` | 曹操诗集 |
| 9 | `chuci` | 楚辞 |
| 10 | `shuimotangshi` | 水墨唐诗 |
| 11 | `nalanxingde` | 纳兰性德 |
| 12 | `lunyu` | 论语 |
| 13 | `shijing` | 诗经 |

`data_loader.py` 的关键约束：

- `DATAS_CONFIG = "./loader/datas.json"`、`cp_path: "./"` 都是**相对路径**，因此必须在仓库根目录下运行，或用 `PlainDataLoader(config_path=...)` 传入绝对路径，同时把 `datas.json` 的 `cp_path` 改成绝对路径（例如 `D:/ProgramData/chinese-poetry/`），否则 `FileNotFoundError`。
- `extract_from_multiple` 会把整个数据集正文拼成**一个巨大 list**（全唐诗约 30 万行），内存占用高，建议只取需要的子集。
- 该 loader 未覆盖 `蒙学`、`诗经` 之外的多数单文件集，也未覆盖 `rank` / `strains`，属于最小示例。

---

## 四、Python 读取与检索示例

以下代码均在 Python 3.8+ 下可直接运行，路径按本机安装位置写死，如换机器只需改 `ROOT`。

### 4.0 统一入口与工具函数

```python
import json, os, glob, re
from pathlib import Path

ROOT = Path(r"D:\ProgramData\chinese-poetry")

def load_json(path):
    """读取单个 JSON，自动处理 UTF-8 与 BOM"""
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def shard_files(subdir, prefix, suffix=".json"):
    """按分片数字正确排序返回文件列表（数字=起始偏移量）"""
    files = glob.glob(str(ROOT / subdir / f"{prefix}*.json"))
    def key(fp):
        m = re.search(r"\.(\d+)", os.path.basename(fp))
        return int(m.group(1)) if m else 10 ** 9
    return sorted(files, key=key)

def iter_poems(subdir="全唐诗", prefix="poet.tang."):
    """流式遍历，内存友好"""
    for fp in shard_files(subdir, prefix):
        for poem in load_json(fp):
            yield poem

def body(rec):
    """统一取正文：兼容 paragraphs / content / para"""
    for k in ("paragraphs", "content", "para"):
        v = rec.get(k)
        if v is None:
            continue
        if isinstance(v, str):
            return [v]
        return v
    return []
```

### 4.1 读取单篇 / 单片

```python
# 读第一片唐诗的前 2 首
data = load_json(shard_files("全唐诗", "poet.tang.")[0])
for poem in data[:2]:
    print(poem["author"], "《%s》" % poem["title"])
    print("\n".join(poem["paragraphs"]))
```

### 4.2 按作者检索（全唐诗 + 全宋诗）

```python
def find_by_author(author, subdir="全唐诗", prefix="poet.tang.", limit=10):
    hits = []
    for poem in iter_poems(subdir, prefix):
        if poem.get("author") == author:
            hits.append(poem)
            if len(hits) >= limit:
                break
    return hits

for p in find_by_author("李白", limit=3):
    print(p["title"], "|", p["paragraphs"][0])
```

> 提示：作者名在唐诗中是繁体（`李白`、`杜甫` 与简体一致，但 `駱賓王`、`李商隱` 不同）。检索前建议对作者名做繁简归一（见 4.8）。

### 4.3 按标题关键词检索

```python
def search_title(keyword, subdir="全唐诗", prefix="poet.tang."):
    for poem in iter_poems(subdir, prefix):
        if keyword in poem.get("title", ""):
            yield poem

for p in list(search_title("月夜"))[:5]:
    print(p["author"], "《%s》" % p["title"])
```

### 4.4 按词牌检索（宋词）

```python
def search_by_rhythmic(rhythmic):
    for fp in shard_files("宋词", "ci.song."):
        for ci in load_json(fp):
            if ci.get("rhythmic") == rhythmic:
                yield ci

hits = list(search_by_rhythmic("水调歌头"))
print("《水调歌头》共", len(hits), "首")
for ci in hits[:5]:
    print(ci["author"], "：", "".join(ci["paragraphs"])[:30], "...")
```

> 注意 `shard_files("宋词", "ci.song.")` 会把 `ci.song.2019y.json` 排到最后（无纯数字序号），这是刻意的，保证主分片优先。

### 4.5 批量遍历并统计（全量 30 万首的稳妥写法）

```python
from collections import Counter

author_counter = Counter()
total = 0
for poem in iter_poems("全唐诗", "poet.tang."):
    author_counter[poem.get("author", "")] += 1
    total += 1

print("唐诗总数：", total)
for name, n in author_counter.most_common(10):
    print(f"{name}\t{n} 首")
```

实测输出首行应为 `唐诗总数：57607`，前三位为 `白居易 3009 / 杜甫 1489 / 李白 1207`。全量遍历约需 10–30 秒（磁盘 IO 为主）。

### 4.6 统计字词频（含停用标点）

```python
from collections import Counter
import re

PUNCT = re.compile(r"[，。；：、？！“”‘’（）《》,.;:?!\"'()\[\]\s—…·]")

def char_freq(subdir="宋词", prefix="ci.song.", topn=20):
    c = Counter()
    for fp in shard_files(subdir, prefix):
        for rec in load_json(fp):
            text = "".join(body(rec))
            c.update(PUNCT.sub("", text))
    return c.most_common(topn)

print(char_freq(topn=10))
```

若要**词频**而非字频，可接入分词：`pip install jieba` 后用 `jieba.cut(text)`；诗词短句不适合通用分词模型，建议配合自定义词典（把高频词牌、意象词加入）。

### 4.7 关联 `rank`（知名度）与 `strains`（平仄）

```python
# 1) 用 id 关联平仄：先建索引，再查询
strains_index = {}
for fp in shard_files("strains/json", "poet.tang."):
    for item in load_json(fp):
        strains_index[item["id"]] = item["strains"]

first = load_json(shard_files("全唐诗", "poet.tang.")[0])[0]
print(first["title"], "→", strains_index.get(first["id"]))
# 输出：帝京篇十首 一 → ['平平平仄仄，平仄仄平平。', ...]

# 2) 用下标关联热度：同一分片、同一位置
poems = load_json(shard_files("全唐诗", "poet.tang.")[0])
ranks = load_json(shard_files("rank/poet", "poet.tang.")[0])
merged = [
    {
        "title": p["title"],
        "author": p["author"],
        "heat": sum(int(r.get(k) or 0) for k in ("baidu", "bing", "bing_en", "google", "so360")),
    }
    for p, r in zip(poems, ranks)
]
for row in sorted(merged, key=lambda x: -x["heat"])[:5]:
    print(row)
```

> 关联要点：`strains` 用 `id`（强关联），`rank` 用**数组下标**（弱关联，必须保证两份文件来自同一版本，否则会错位）。

### 4.8 繁简转换

```python
# 方案一：OpenCC（推荐，词组级转换，质量最好）
# pip install opencc-python-reimplemented
from opencc import OpenCC
cc = OpenCC("t2s")          # 繁体 → 简体；s2t 为反向
print(cc.convert("雲日隱層闕，風煙出綺疎。"))   # 云日隐层阙，风烟出绮疏。

# 方案二：zhconv（轻量，逐字为主）
# pip install zhconv
import zhconv
print(zhconv.convert("綺殿千尋起，離宮百雉餘。", "zh-cn"))
```

**用法建议**：建立"繁体原文 + 简体检索列"的双列结构（见第五节），查询走简体列，展示用原文。切勿用转换结果直接覆盖原始数据——上游明确提示转换后可能不符上下文（如人名、地名的异体字）。

### 4.9 导出 CSV 供 Excel 使用

```python
import csv

with open("tang_poems.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["id", "author", "title", "content"])
    for poem in iter_poems("全唐诗", "poet.tang."):
        w.writerow([poem.get("id", ""), poem.get("author", ""),
                    poem.get("title", ""), "\n".join(body(poem))])
```

`encoding="utf-8-sig"` 是 Excel 正确识别中文的关键（带 BOM）。

---

## 五、数据入库（SQLite / MySQL）

### 5.1 表设计思路

全库数据形态差异大，建议**分表 + 统一字段命名**，而不是硬塞一张表：

| 表 | 对应数据 | 核心列 |
| --- | --- | --- |
| `poem` | 唐诗、宋诗、御定全唐詩、元曲、诗经、楚辞、纳兰、曹操、水墨唐诗 | `id, source, dynasty, author, title, rhythmic, content, tags` |
| `ci` | 宋词 | `id, author, rhythmic, content` |
| `classic` | 论语、四书五经、蒙学 | `id, book, chapter, content` |
| `author` | 作者小传 | `id, name, source, desc, short_desc` |
| `poem_rank` | rank | `poem_id, baidu, bing, bing_en, google, so360` |
| `poem_strains` | strains | `poem_id, strains` |

关键点：

1. `content` 存换行拼接后的全文，另设 `content_paragraphs`（JSON 文本）或 `first_line` 便于检索。
2. 统一加 `source`（`tang` / `song` / `yuding` / `yuanqu` / `shijing` …），便于按来源过滤。
3. 保留原始 `id`；没有 `id` 的数据集（宋词、元曲等）用 `source + 分片名 + 序号` 生成稳定主键。
4. 需要简体检索时加 `content_sim` 列（OpenCC 转换结果）。

### 5.2 SQLite 建表与导入

```python
import sqlite3, json, re, glob, os
from pathlib import Path

ROOT = Path(r"D:\ProgramData\chinese-poetry")
DB = r"D:\ProgramData\poetry.db"     # 可自行改到 output 目录

conn = sqlite3.connect(DB)
cur = conn.cursor()
cur.executescript("""
DROP TABLE IF EXISTS poem;
CREATE TABLE poem (
    id       TEXT PRIMARY KEY,
    source   TEXT NOT NULL,
    author   TEXT,
    title    TEXT,
    rhythmic TEXT,
    content  TEXT,
    n_lines  INTEGER
);
CREATE INDEX idx_poem_author ON poem(author);
CREATE INDEX idx_poem_title  ON poem(title);
CREATE INDEX idx_poem_source ON poem(source);

DROP TABLE IF EXISTS ci;
CREATE TABLE ci (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    author   TEXT,
    rhythmic TEXT,
    content  TEXT
);
CREATE INDEX idx_ci_rhythmic ON ci(rhythmic);
""")

def body(rec):
    for k in ("paragraphs", "content", "para"):
        v = rec.get(k)
        if v is not None:
            return [v] if isinstance(v, str) else v
    return []

def shards(subdir, prefix):
    fs = glob.glob(str(ROOT / subdir / f"{prefix}*.json"))
    fs.sort(key=lambda p: int(re.search(r"\.(\d+)", os.path.basename(p)).group(1))
             if re.search(r"\.(\d+)", os.path.basename(p)) else 10**9)
    return fs

rows = []
for fp in shards("全唐诗", "poet.tang."):
    src = "tang"
    for rec in json.load(open(fp, encoding="utf-8")):
        lines = body(rec)
        rows.append((rec.get("id"), src, rec.get("author"), rec.get("title"),
                     None, "\n".join(lines), len(lines)))
for fp in shards("全唐诗", "poet.song."):
    for rec in json.load(open(fp, encoding="utf-8")):
        lines = body(rec)
        rows.append((rec.get("id"), "song", rec.get("author"), rec.get("title"),
                     None, "\n".join(lines), len(lines)))

cur.executemany("INSERT OR IGNORE INTO poem VALUES (?,?,?,?,?,?,?)", rows)
print("唐诗宋诗入库：", cur.rowcount)

ci_rows = []
for fp in shards("宋词", "ci.song."):
    for rec in json.load(open(fp, encoding="utf-8")):
        ci_rows.append((rec.get("author"), rec.get("rhythmic"), "\n".join(body(rec))))
cur.executemany("INSERT INTO ci(author, rhythmic, content) VALUES (?,?,?)", ci_rows)
print("宋词入库：", cur.rowcount)

conn.commit()
print(cur.execute("SELECT source, COUNT(*) FROM poem GROUP BY source").fetchall())
print(cur.execute("SELECT COUNT(*) FROM ci").fetchone())
conn.close()
```

SQLite 的 `INSERT OR IGNORE` 依赖 `id` 主键去重；宋词无 `id`，改用自增主键。

### 5.3 MySQL 建表与导入

```sql
CREATE DATABASE IF NOT EXISTS poetry
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE poetry;

CREATE TABLE poem (
  id       CHAR(36)     NOT NULL PRIMARY KEY,
  source   VARCHAR(16)  NOT NULL,
  author   VARCHAR(64)  DEFAULT NULL,
  title    VARCHAR(255) DEFAULT NULL,
  rhythmic VARCHAR(64)  DEFAULT NULL,
  content  MEDIUMTEXT   NOT NULL,
  n_lines  INT          DEFAULT NULL,
  KEY idx_author (author),
  KEY idx_title (title(64)),
  KEY idx_source (source)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE ci (
  id       BIGINT AUTO_INCREMENT PRIMARY KEY,
  author   VARCHAR(64)  DEFAULT NULL,
  rhythmic VARCHAR(64)  DEFAULT NULL,
  content  MEDIUMTEXT   NOT NULL,
  KEY idx_rhythmic (rhythmic)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

```python
# pip install pymysql
import pymysql, json, glob, re, os
from pathlib import Path

ROOT = Path(r"D:\ProgramData\chinese-poetry")
conn = pymysql.connect(host="127.0.0.1", port=3306, user="root", password="你的密码",
                       database="poetry", charset="utf8mb4", autocommit=False)
cur = conn.cursor()

def body(rec):
    for k in ("paragraphs", "content", "para"):
        v = rec.get(k)
        if v is not None:
            return [v] if isinstance(v, str) else v
    return []

def shards(subdir, prefix):
    fs = glob.glob(str(ROOT / subdir / f"{prefix}*.json"))
    fs.sort(key=lambda p: int(re.search(r"\.(\d+)", os.path.basename(p)).group(1))
             if re.search(r"\.(\d+)", os.path.basename(p)) else 10**9)
    return fs

BATCH = 2000
buf = []
for fp in shards("全唐诗", "poet.tang."):
    for rec in json.load(open(fp, encoding="utf-8")):
        lines = body(rec)
        buf.append((rec.get("id"), "tang", rec.get("author"), rec.get("title"),
                    None, "\n".join(lines), len(lines)))
        if len(buf) >= BATCH:
            cur.executemany("INSERT IGNORE INTO poem VALUES (%s,%s,%s,%s,%s,%s,%s)", buf)
            conn.commit(); buf.clear()
if buf:
    cur.executemany("INSERT IGNORE INTO poem VALUES (%s,%s,%s,%s,%s,%s,%s)", buf)
    conn.commit()

cur.execute("SELECT source, COUNT(*) FROM poem GROUP BY source")
print(cur.fetchall())
cur.close(); conn.close()
```

**导入性能参考**：30 万条文本，SQLite `executemany` + 单事务约 5–15 秒；MySQL 用 2 000 条批提交约 1–3 分钟。务必设置 `utf8mb4`，否则生僻字（如 `𥫗`、异体字）会报 `Incorrect string value`。

### 5.4 常用查询

```sql
-- 某作者全部作品
SELECT title, content FROM poem WHERE author = '李白' ORDER BY title;

-- 标题含关键词
SELECT author, title FROM poem WHERE title LIKE '%月夜%' LIMIT 20;

-- 某词牌作品数排行
SELECT rhythmic, COUNT(*) AS n FROM ci GROUP BY rhythmic ORDER BY n DESC LIMIT 10;

-- 长诗（行数 >= 20）
SELECT author, title, n_lines FROM poem WHERE n_lines >= 20 ORDER BY n_lines DESC LIMIT 20;

-- 随机一首（SQLite）
SELECT author, title, content FROM poem ORDER BY RANDOM() LIMIT 1;
```

---

## 六、常见坑与注意事项

| # | 坑点 | 具体表现 | 规避方式 |
| ---: | --- | --- | --- |
| 1 | **繁体存储** | `全唐诗`、`御定全唐詩`、`四书五经` 为繁体，直接用简体关键词检索「李白」可命中，但「李商隐/李商隱」「骆宾王/駱賓王」查不到 | 查询前对关键词做 t2s/s2t 双向转换，或建立简体副列 |
| 2 | **字段名不统一** | `paragraphs`（多数）/`content`（诗经、楚辞、幽梦影、部分蒙学）/`para`（纳兰性德）/`desc` vs `description` vs `short_description`（作者小传） | 统一用 `body()` 兜底函数 + `.get()` 取值 |
| 3 | **`note` 与 `notes` 差异** | 上游 README 示例写 `note: []`，实际数据里多为 `notes`（御定本、花间集、南唐），且常含空字符串 | 同时兼容 key，过滤空串 |
| 4 | **空文件 / 空数组** | `全唐诗/error/poet.song.102000.json` 为 `[]`；多个分片条数不足 1000 | 遍历时判空；统计不能按"片数 × 1000" |
| 5 | **分片序号不是编号** | `poet.song.102000.json` 是"从第 102000 首开始"，不是第 102000 首；`御定全唐詩/json/795.json` 才是卷号 | 诗用偏移量语义，御定本用卷号语义，分别对待 |
| 6 | **数据未校验** | 上游自述"目前此诗集还有大量错误需要更改"；`error/` 目录即校验失败的历史备份 | 入库前做基础清洗（去空白、去重、统一切分）；不要使用 `error/` 目录 |
| 7 | **目录结构不一致** | `四书五经`：`daxue` / `zhongyong` 是 `dict`，`mengzi` 是 `list`；`蒙学` 全是 `dict` | 先 `isinstance(data, dict)` 再决定遍历方式 |
| 8 | **`no#` 键名带井号** | 御定全唐詩记录里是 `"no#"`，`rec["no"]` 会 KeyError | 用 `rec.get("no#")`；入库时映射为 `seq` |
| 9 | **`rank` 值为字符串** | `"baidu": "221000"`，直接 `sum()` 会抛 `TypeError` | 逐项 `int()`，并对 `None` / 空串兜底 |
| 10 | **`rank` / `strains` 靠位置对应** | 文件与记录按数组下标一一对应，跨版本混用会错位 | 用 `id` 关联 `strains`；`rank` 必须与诗数据同版本使用 |
| 11 | **`loader` 相对路径** | 默认 `./loader/datas.json`、`cp_path: "./"`，不在根目录运行即报错 | 以根目录为工作目录，或改用绝对路径 |
| 12 | **Excel/CSV 乱码** | 用 `utf-8` 写 CSV，Excel 打开中文乱码 | 写 CSV 用 `utf-8-sig` |
| 13 | **Windows 控制台编码** | `print` 繁体或生僻字报 `UnicodeEncodeError` | `chcp 65001` 或输出到文件 |
| 14 | **内存占用** | 一次性 `json.load` 全唐诗 141 MB，全量 30 万首约 1–2 GB | 按分片流式处理，避免全量列表 |
| 15 | **重复内容** | 花间集/南唐与全唐诗、宋词存在合理重复；`sanzijing-new` 与 `-traditional` 同书两版 | 按 `(author, title, 首句)` 去重，并保留来源标记 |
| 16 | **许可证** | MIT，允许商用与再分发，但须保留版权声明与许可文本 | 二次分发时随包附带 `LICENSE`；衍生数据建议注明来源与版本 |
| 17 | **无版本元数据** | 本机副本没有 `.git`，无法追溯 commit | 记录获取日期（如 2026-12-10）与文件总量做版本指纹；或重新 clone 保留 `.git` |
| 18 | **`ci.db` 与 JSON 同源但可能滞后** | 官方声明 `ci.sql` 版"不保证持续维护" | 以 JSON 为唯一真源，`ci.db` 仅作快速验证 |

---

## 七、数据更新与二次分发

### 7.1 仓库地址与获取方式

- 仓库：https://github.com/chinese-poetry/chinese-poetry
- 克隆：`git clone --depth 1 https://github.com/chinese-poetry/chinese-poetry.git`
- 国内网络受限时可用镜像前缀（示例，任选可用源）：`https://ghproxy.net/https://github.com/chinese-poetry/chinese-poetry.git`、`https://gitclone.com/github.com/chinese-poetry/chinese-poetry.git`
- 仅需部分数据时用稀疏检出，可把 350 MB 降到几十 MB：

```bash
git clone --filter=blob:none --sparse https://github.com/chinese-poetry/chinese-poetry.git
cd chinese-poetry
git sparse-checkout set 全唐诗 宋词 loader
```

### 7.2 当前副本的更新方式（无 `.git`）

本机目录**没有** `.git`，无法 `git pull`。推荐做法：

1. **保留现有目录只读**，另在新目录 clone 一份，用文件级对比（文件数、总体积、各数据集记录数）确认差异后再替换；
2. 若希望后续能增量更新，可把现有目录初始化为仓库：

```powershell
cd D:\ProgramData\chinese-poetry
git init
git remote add origin https://github.com/chinese-poetry/chinese-poetry.git
git fetch --depth 1 origin master
git reset --mixed origin/master   # 只改索引，不覆盖工作区文件
git status                        # 查看本地与上游差异
```

`git reset --mixed` 不会删除或改写你的文件，只会让 git 把"本地与上游的差异"列出来，适合在**已有副本**上建立版本基线。

### 7.3 内网 / 镜像场景的更新建议

- **保留一份纯净基线**：把上游快照打包（建议 `tar.gz` 或 7z），命名带日期（如 `chinese-poetry-2026-12-10.tar.gz`），每次更新前先比对基线。
- **只同步自己用到的子目录**：如只做唐诗/宋词应用，只同步 `全唐诗/`、`宋词/`、`strains/`、`rank/`，其余可裁剪。
- **校验一致性**：更新后跑一次 `python test_poetry.py`（需 `pip install pytest==5.3.2`）验证 JSON 合法性；再核对各数据集记录数是否与基线一致或按预期变化。
- **镜像内更新频率**：上游以"人工校勘 + PR"方式更新，变动不频繁；建议每季度或每次发布前同步一次，避免频繁拉取 350 MB。
- **禁止在数据目录内写入**：把索引、清洗结果、数据库放在数据目录之外（例如本次会话的 `output` 目录），便于整体替换数据版本而不影响业务产物。

### 7.4 二次分发的合规要点

- MIT 许可证要求：分发时**保留版权声明与许可文本**（随包附带 `LICENSE`）。
- 数据来自互联网整理，上游明确说明"数据未校验、仍有大量错误"，对外提供时建议标注"数据准确性与完整性不作保证"。
- 若对数据做了繁简转换、清洗、统计等衍生处理，建议在说明中区分"上游原始数据"与"本地衍生数据"，并记录处理脚本版本。

---

## 八、附录

### 8.1 字段速查表

| 数据集 | 顶层 | 正文字段 | 其他关键字段 |
| --- | --- | --- | --- |
| 全唐诗/全宋诗 | list | `paragraphs` | `author` `title` `id` `tags?` |
| 宋词 | list | `paragraphs` | `author` `rhythmic` |
| 元曲 | list | `paragraphs` | `dynasty` `author` `title` |
| 花间集 | list | `paragraphs` | `title` `author` `rhythmic` `notes` |
| 南唐二主词 | list | `paragraphs` | `title` `author` `rhythmic` `notes` |
| 御定全唐詩 | list | `paragraphs` | `title` `author` `biography` `notes` `volume` `no#` |
| 诗经 | list | `content` | `title` `chapter` `section` |
| 楚辞 | list | `content` | `title` `section` `author` |
| 论语 | list | `paragraphs` | `chapter` |
| 四书五经 | list/dict | `paragraphs` | `chapter` |
| 蒙学 | dict | `paragraphs` / `content` | `title` `author` `tags` `abstract` `preface` |
| 纳兰性德 | list | `para` | `title` `author` |
| 曹操诗集 | list | `paragraphs` | `title` |
| 水墨唐诗 | list | `paragraphs` | `title` `author` `prologue` |
| 幽梦影 | list | `content`(str) | `comment`(list) |
| rank | list | — | `author` `title`/`rhythmic` `baidu` `so360` `bing` `bing_en` `google` |
| strains | list | — | `id` `strains` |

### 8.2 快速命令清单

```powershell
# 查看总体量
Get-ChildItem -LiteralPath "D:\ProgramData\chinese-poetry" -Recurse -File | Measure-Object Length -Sum

# 校验全部 JSON 合法性（需先 pip install pytest==5.3.2）
cd D:\ProgramData\chinese-poetry; pytest test_poetry.py -q

# 以只读方式打开宋词数据库
python -c "import sqlite3;c=sqlite3.connect('file:D:/ProgramData/chinese-poetry/宋词/ci.db?mode=ro',uri=True);print(c.execute('select count(*) from ci').fetchone())"
```

### 8.3 与本次安装相关的核对结论

- 数据目录：`D:\ProgramData\chinese-poetry`，2 285 个文件、354.5 MB，无 `.git`（版本不可追溯）。
- 核心记录数：唐诗 57 607、宋诗 254 248、宋词 21 053（含 2019 年补录 3 首）、御定全唐詩 43 103、元曲 11 057、花间集 498、南唐 45、诗经 305、楚辞 65、论语 20、幽梦影 219、纳兰性德 258、曹操 26、水墨唐诗 176。
- 全库唯一可靠外键为 `全唐诗` 的 `id`（与 `strains.id` 对应）；`rank` 依赖数组下标，跨版本不可混用。

---

*文档依据 2026-12-10 本机实测数据编写，若上游数据结构变更，请以实际文件内容为准。*
*（内容由AI生成，仅供参考）*
