---
name: sspai-hot-articles
description: >
  查询少数派 (sspai.com) 在指定日期内最火的文章。
  当用户询问 "少数派/sspai 昨天/某天/本周最火或热门的文章"、需要按热度
  (充电数 like_count、评论数 comment_count) 排行少数派文章、或想了解某天
  少数派发布了哪些高人气内容时使用。触发词: 少数派、sspai、最火、热门、
  派友在看、某天发了什么。使用本技能时运行脚本抓取 API 数据并按热度排序。
---

# 少数派最热文章查询

## 判定口径
- "最火/最热" = 充电数 (`like_count`) 为主, 评论数 (`comment_count`) 为辅排序。
- 少数派不公开阅读量, API 的 `view_count` 恒为 0, 不可用作热度指标。

## 执行步骤
1. 运行脚本抓取目标日期数据:
   ```
   python ~/.newmax/skills/sspai-hot-articles/scripts/fetch_sspai.py --date <日期>
   ```
   - `<日期>` 支持 `YYYY-MM-DD`、`today`、`yesterday`。
   - 加 `--top 5` 只看前 5 篇; 加 `--json` 拿 JSON(含文章摘要)。
2. 将脚本输出的 tab 分隔结果整理成 markdown 表格回复用户, 字段含:
   排名 / 充电 / 评论 / 标题 / 链接。
3. 给第一名附上一句话内容概括(可取自 `--json` 输出的 `summary` 字段)。

## 关键陷阱
- **用 `released_time`, 不要用 `created_time`**: `created_time` 是初稿创建时间,
  `released_time` 才是正式发布时间(UTC+8)。误用会漏算或错算发布日期。
- 详情页(WebFetch)渲染的评论数可能不准(出现 null 或数字粘连), 一律以 API 的
  `comment_count` 为准。
- 该 API 无鉴权可直接访问, 但属站方前端接口, 请控制请求频率(脚本默认最多翻 8 页)。

## 常见用法
| 需求 | 命令 |
|---|---|
| 昨天最火 | `--date yesterday` |
| 指定日期 | `--date 2026-07-30` |
| 只看前三 | `--date yesterday --top 3` |
| 拿 JSON(含摘要) | `--date yesterday --json` |

## 参考
- API 端点、字段与细节: 见 `references/api-notes.md` (需要时再读取)。
