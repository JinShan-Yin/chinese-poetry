---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: bec675b868f819ce99bdb8c533c77bde_048d2cecfa8b11f191f5525400f8a581
    ReservedCode1: cYyNKMaXAqztnCsKs7ogqrsyEjRKhwIl9AButCaEXp3GejK2J5F0YwO/eRnYCBoLHUkwaXFxee7WlzglqnycE8w/EenjBXD97Ym5gmtb0uFLYWyhFDOZrP9985n5L+M5BrR9edgkzPsuzrCNO3UHQwMNdyIcV6QK9b7VjOTprhKIa2WdodWOx43hWHA=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: bec675b868f819ce99bdb8c533c77bde_048d2cecfa8b11f191f5525400f8a581
    ReservedCode2: cYyNKMaXAqztnCsKs7ogqrsyEjRKhwIl9AButCaEXp3GejK2J5F0YwO/eRnYCBoLHUkwaXFxee7WlzglqnycE8w/EenjBXD97Ym5gmtb0uFLYWyhFDOZrP9985n5L+M5BrR9edgkzPsuzrCNO3UHQwMNdyIcV6QK9b7VjOTprhKIa2WdodWOx43hWHA=
---



# 诗词总集 · 离线查询（poetry-reader）

基于本地 `chinese-poetry` 数据集构建的离线诗词检索网站，双击即用，不联网、不需要安装任何第三方库。

## 〇、安装位置

| 内容 | 路径 |
| --- | --- |
| 应用目录 | `D:\ProgramData\chinese-poetry\poetry-reader\` |
| 使用手册（Markdown / Word）与 3 张界面截图 | `D:\ProgramData\chinese-poetry\docs\` |

应用目录位于数据集根目录内部，**不会改动数据集原有文件**；索引构建脚本已自动排除应用自身目录（`poetry-reader`、`__pycache__`），不会把 `poetry.db`、`t2s_map.json` 等应用文件误当作语料。

## 一、怎么用

1. 双击目录中的 **`start.bat`**。
2. 脚本会依次完成：检测 Python → 检查索引 → 启动本地服务，并自动打开浏览器。
3. 浏览器地址为 `http://127.0.0.1:8765`（仅本机可访问，外部设备连不上）。
4. 用完后关闭黑色命令行窗口即可停止服务，也可在窗口内按 `Ctrl+C`。

要求本机已安装 Python 3.8 及以上版本（安装时勾选 "Add Python to PATH"）。

## 二、功能

| 功能 | 说明 |
| --- | --- |
| 全文检索 | 支持标题、作者、正文联合检索；简体输入可命中繁体原文（内置繁简映射，如搜「静夜思」命中「靜夜思」） |
| 左侧数据集导航树 | 16 个数据集按「唐诗 / 宋 / 元明清 / 经与辞 / 别集 / 蒙学 / 索引」分组折叠，节点显示各集条数，可任意多选叠加筛选 |
| 作者筛选 | 按作者名过滤，附作品数；支持输入联想 |
| 体裁 / 朝代筛选 | 诗、词、曲、文、小传等；唐、宋、五代等 |
| 排序 | 相关度 / 热度 / 字数等 |
| 分页 | 每页条数可选，结果附带耗时统计 |
| 右侧详情栏 | 点击任一条目即在右侧面板阅读正文（居中排版）、平仄格律、来源文件路径与原始字段 JSON，支持一键复制全文；窄屏自动改为侧滑抽屉 |
| 深链入口 | 地址栏可直接带参数进入指定状态，如 `?q=明月&collections=全唐诗&id=262374` |

## 二·五、界面结构

采用 Arco Design Vue 的设计语言（`#165DFF` 主色、中性灰阶、6px 圆角、克制线条），版面为「左侧导航树 + 中间结果列表 + 右侧详情栏」三栏：

| 区域 | 内容 |
| --- | --- |
| 左侧栏 | 品牌区、分组折叠的数据集导航树（含条数）、朝代 / 体裁 / 作者 / 排序 / 每页设置、清空筛选 |
| 中间 | 顶部检索条与热门词、命中统计行（含耗时与清空条件）、结果卡片列表、分页 |
| 右侧 | 详情面板：正文、属性表、注释题解、平仄、来源、原始 JSON、复制全文 |

响应式断点：`>1180px` 三栏常驻；`≤1180px` 详情合并为侧滑抽屉；`≤820px` 导航树改为抽屉，顶部出现「☰ 数据集」按钮。

界面用**开源 Vue 3（组合式运行时，全局构建版）**实现：`index.html` 承载模板与样式，`vendor/app.js` 承载 `createApp` 应用逻辑，`vendor/vue.global.prod.js` 为本地 Vue 运行时。全部资源经本地服务 `/vendor/` 路由下发，不使用任何 CDN，**断网、无 Node 环境、无构建步骤同样可用**。

## 三、数据规模

索引共 **406,422 条**，主要分布：

| 数据集 | 条数 |
| --- | ---: |
| 全宋诗 | 254,248 |
| 全唐诗 | 57,607 |
| 御定全唐詩 | 43,103 |
| 宋词 | 22,185 |
| 作者小传 | 15,736 |
| 元曲 | 11,057 |
| 蒙学 | 855 |
| 五代诗词 | 546 |
| 诗经 | 305 |
| 纳兰性德 | 258 |
| 幽梦影 | 219 |
| 水墨唐诗 | 176 |
| 楚辞 | 65 |
| 曹操诗集 | 26 |
| 论语 | 20 |
| 四书五经 | 16 |

## 四、文件说明

| 文件 | 作用 |
| --- | --- |
| `start.bat` | 一键启动入口 |
| `server.py` | 本地 Web 服务与检索接口（默认端口 8765，仅监听 127.0.0.1） |
| `build_index.py` | 索引构建脚本，扫描数据集生成 `poetry.db` |
| `index.html` | 查询界面（Vue 3 模板 + 样式，由 `vendor/` 提供运行时与应用脚本） |
| `vendor/vue.global.prod.js` | 本地 Vue 3 运行时（生产版，157 KB） |
| `vendor/app.js` | Vue 应用逻辑：状态、检索、导航树、详情面板、繁简兜底、深链 |
| `poetry.db` | 已构建好的 SQLite 索引库（约 641 MB），已含数据，无需重建 |
| `zhconv_lite.py` / `t2s_map.json` | 内置繁简对照表，供繁简互查使用 |
| `build.log` / `server_test.log` | 构建与自测日志，可删除 |

## 五、常见问题

**端口被占用**：先关闭已运行的命令行窗口，或修改 `server.py` 中的端口号后重启。

**换了数据集路径**：重新构建索引，执行
```
python build_index.py --data-root "D:\新路径\chinese-poetry"
```

**数据集更新后**：删除 `poetry.db` 后重新双击 `start.bat`，会自动重建（首次约需数分钟）。

**为什么同一首诗出现多次**：《全唐诗》与《御定全唐詩》是两套独立来源，内容重复属数据集本身特性，可用集子筛选只看其中一套。

**正文是繁体**：数据集原始即为繁体存储（如「牀前看月光」），属数据原貌，非乱码。

## 六、数据来源

数据集：https://github.com/chinese-poetry/chinese-poetry ，许可证 MIT。本应用仅做本地索引与检索，不修改原始数据。
*（内容由AI生成，仅供参考）*
*（内容由AI生成，仅供参考）*
