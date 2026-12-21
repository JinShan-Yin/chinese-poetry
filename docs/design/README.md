---
AIGC:
    Label: "1"
    ContentProducer: 001191440300708461136T1XGW3
    ProduceID: bec675b868f819ce99bdb8c533c77bde_77a23996fa8f11f1b4df52540072b1e8
    ReservedCode1: Md1V4kdQtGTpKlAOjk71NTKrnGPPpIMn6fpg4AgjP2ecq+yO3ICuhfq4+2bqnxfjhcVTyYtrAvQwsIHBJsuaBKEi/Fo2keIC9dtTMFZlKZOHHRYZtxH5xMS/+EeZ0XKABbKPwSOyvA0UTJRYu6Eo7/Lt2HlWv7pJ567972L3D2kTLSteoTEPeatLN54=
    ContentPropagator: 001191440300708461136T1XGW3
    PropagateID: bec675b868f819ce99bdb8c533c77bde_77a23996fa8f11f1b4df52540072b1e8
    ReservedCode2: Md1V4kdQtGTpKlAOjk71NTKrnGPPpIMn6fpg4AgjP2ecq+yO3ICuhfq4+2bqnxfjhcVTyYtrAvQwsIHBJsuaBKEi/Fo2keIC9dtTMFZlKZOHHRYZtxH5xMS/+EeZ0XKABbKPwSOyvA0UTJRYu6Eo7/Lt2HlWv7pJ567972L3D2kTLSteoTEPeatLN54=
---

# 诗词总集 · Web 界面改版设计稿（Vue 3 生态 · 三方案）

生成日期：2026-12-18
状态：**待确认**，确认后再动 poetry-reader 现有界面代码，本次未修改任何现有文件。

## 一、三套方案对照

| 方案 | 参考组件库 | 主色 | 视觉特征 | 适用定位 |
|---|---|---|---|---|
| A | Element Plus | #409EFF 蓝 | 企业级蓝白、高信息密度、4px 小圆角、标准组件视觉 | 功能继续扩展、长期维护、偏工具属性 |
| B | Naive UI | #18a058 绿 | 16px 大圆角、柔和投影、大留白、悬浮卡片位移 | 定位「诗词阅读器」，阅读体验优先 |
| C | Arco Design Vue | #165DFF 蓝 | 中性灰底、左侧数据集导航、卡片分区、克制线条 | 数据密集型后台，数据集切换频繁 |

## 二、三套均覆盖的界面要素

1. 顶部品牌栏：Logo、站名、导航、版本标注
2. 搜索区：大搜索框（支持标题/作者/诗句、繁简互查）、热门检索词
3. 筛选区：集子多选（chips）、作者、体裁、朝代、排序、每页条数
4. 结果区：命中条数与耗时统计、诗词卡片（标题/作者/朝代/所属集/正文字数/标签/热度）
5. 详情面板：标题、作者朝代、正文居中排版、平仄格律、来源文件、标签、复制全文 / 繁简转换

## 三、真实数据说明

设计稿内诗词均取自 `D:\ProgramData\chinese-poetry` 真实数据集（如《静夜思》为全唐诗原貌「牀前看月光」，非通行改本），搜索框示例、命中数、耗时均模拟真实检索结果。

## 四、待你确认的点

1. 选哪一套（或「A 的布局 + B 的圆角」这类组合）
2. 详情面板形态：右侧固定面板（当前稿）还是弹层（现状）
3. 集子筛选：chips 横排（当前稿）还是左侧导航树（方案 C）
4. 是否需要深色模式变体

## 五、文件清单

- `design-A-element-plus.html` / `.png`
- `design-B-naive-ui.html` / `.png`
- `design-C-arco-design.html` / `.png`

PNG 为 1440 CSS 像素宽、2 倍分辨率（2880px）导出，可直接在浏览器打开 HTML 查看交互细节。
*（内容由AI生成，仅供参考）*
