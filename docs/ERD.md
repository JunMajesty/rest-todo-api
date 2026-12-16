# 数据库 ER 图

基于真实模型 `app/models.py`。上游用内存列表，本 fork 引入单表持久化。

```
┌──────────────────────────────────────┐
│               tasks                  │
├──────────────────────────────────────┤
│ PK  id           INTEGER             │
│     title        VARCHAR(255) NOT NULL│
│     description  VARCHAR(500) NOT NULL│
│     done         BOOLEAN NOT NULL     │
└──────────────────────────────────────┘
```

| 字段 | 类型 | 约束 | 来源 |
| --- | --- | --- | --- |
| id | Integer | primary_key | 对应上游列表项索引 |
| title | String(255) | nullable=False | 上游 title |
| description | String(500) | nullable=False, default="" | 上游 description |
| done | Boolean | nullable=False, default=False | 上游 done |

说明：`id` 主键自带索引，是 `benchmark.py` 中主键查询远快于线性扫描的基础。
