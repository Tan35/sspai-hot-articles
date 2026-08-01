# 少数派 API 备忘

## 列表接口 (已实测可用)
```
GET https://sspai.com/api/v1/article/index/page/get?limit=50&offset=0
```
- 无鉴权, GET 即可, 建议携带 `User-Agent` 头。
- 按 `released_time` 倒序返回首页文章流(主站文章 + Matrix 投稿混排)。
- 翻页: `offset` 按上一页实际返回数量递增。接口可能不按请求的 `limit`
  返回足量文章, 不能写死按 `limit` 步长翻页。
- 返回结构: `{"error":0, "msg":"", "data":[文章对象,...]}`。

## 关键字段
| 字段 | 含义 | 备注 |
|---|---|---|
| `id` | 文章 ID | 文章页链接: `https://sspai.com/post/{id}` |
| `title` | 标题 | |
| `summary` | 摘要 | 约百余字, 可用于一句话概括 |
| `like_count` | 充电数 | **热度主指标** |
| `comment_count` | 评论数 | 辅助指标 |
| `view_count` | 浏览量 | 恒为 0, 不可用 |
| `released_time` | 正式发布时间 | Unix 秒, UTC+8 |
| `created_time` | 初稿创建时间 | **勿用于判断发布日期** |
| `author.nickname` | 作者 | |
| `is_matrix` | 是否 Matrix 投稿 | `true/false` |
| `post_type` | 文章类型 | 1 为文章 |

## 陷阱
- `released_time` 与 `created_time` 可能相差数天(草稿先建、后发布),
  判断"某天发布"一律以 `released_time` 为准。
- 详情页(经 WebFetch 抓取)的评论数可能渲染异常(出现 `null 条回复`、
  数字粘连如 `8543` 分不清), 以 API 字段为准。
- 该接口是站方 web 端自用的 JSON 接口, 非官方文档化开放 API;
  仅作个人查询用途, 不要高频请求。
- 服务端可能忽略或限制 `limit`, 例如请求 `limit=50` 时实际只返回 10 条;
  翻页逻辑必须用 `len(data)` 推进 `offset`。

## 扩展思路
- 要查"一段时间内最火"(如本周), 可对多天数据按 `like_count` 全局排序。
- 列表接口不含正文; 正文在详情接口的 `body_extend` 中, 需要时另行获取。
