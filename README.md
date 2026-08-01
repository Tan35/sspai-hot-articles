# sspai-hot-articles

查询少数派 (sspai.com) 指定日期正式发布的文章，并按互动热度排序。

它既可以作为一个纯 Python 命令行脚本使用，也可以作为通用 Agent Skill 安装使用。

## Quick Start

```bash
git clone https://github.com/Tan35/sspai-hot-articles.git
cd sspai-hot-articles

python scripts/fetch_sspai.py --date yesterday
```

## Usage

```bash
# 查询指定日期
python scripts/fetch_sspai.py --date 2026-07-30

# 只看前 3 篇
python scripts/fetch_sspai.py --date yesterday --top 3

# JSON 输出，含摘要字段
python scripts/fetch_sspai.py --date yesterday --json

# 查询较早日期时增加翻页上限
python scripts/fetch_sspai.py --date 2026-06-01 --max-pages 80
```

示例输出：

```text
少数派 2026-06-30 当天正式发布 3 篇, 按热度排序前 3:

排名    充电    评论    发布时间            作者        标题
1       35      41      2026-06-30 11:00    scymain     100 天从创意到落地：我们做了一台可以随口问 AI 的对讲机
        -> https://sspai.com/post/111706
```

## Options

| 参数 | 说明 |
|---|---|
| `--date` | 目标日期，支持 `YYYY-MM-DD`、`today`、`yesterday`。必填。 |
| `--top` | 输出前 N 篇，默认 `10`。 |
| `--max-pages` | 最多请求页数，默认 `40`。查询较早日期时可加大。 |
| `--json` | 输出结构化 JSON，包含标题、作者、链接、热度指标和摘要。 |

## Ranking

“最火/最热”的排序规则：

1. 先按充电数 (`like_count`) 降序。
2. 充电数相同时，再按评论数 (`comment_count`) 降序。

少数派不公开阅读量，接口中的 `view_count` 通常不可用，因此不参与排序。

## Data Source

数据来自少数派前端文章流接口：

```text
GET https://sspai.com/api/v1/article/index/page/get?limit=50&offset=0
```

脚本使用 `released_time` 判断文章正式发布日期，而不是 `created_time`。后者可能只是草稿创建时间，会导致日期统计不准。

接口可能不会按请求的 `limit` 返回足量文章，所以脚本会按本页实际返回数量推进 `offset`，避免跳页漏算。

## Limitations

- 该接口是少数派 Web 前端使用的 JSON 接口，不是官方文档化开放 API。
- 查询范围以接口返回的文章流为准，包含主站文章和 Matrix 投稿。
- `view_count` 不作为热度指标。
- 查询较早日期时，如果结果为空或明显不完整，可以加大 `--max-pages`。

## Use as an Agent Skill

这个仓库根目录包含 `SKILL.md`，可以被支持 Agent Skill 的环境安装或读取。安装后，当你询问“少数派昨天最火的文章”“sspai 某天热门文章”等问题时，Agent 可以按 `SKILL.md` 的工作流运行本仓库脚本并整理结果。

## Requirements

- Python 3.7+
- 无第三方依赖，只使用 Python 标准库

## Test

```bash
python -m unittest discover -s tests -v
python -m py_compile scripts/fetch_sspai.py tests/test_fetch_sspai.py
```
