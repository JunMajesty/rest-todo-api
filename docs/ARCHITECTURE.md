# 系统架构简图

```
       HTTP 请求
           │
           ▼
   ┌──────────────────────┐
   │ Flask create_app()   │  应用工厂
   └──────────┬───────────┘
              ▼
   ┌──────────────────────┐
   │ flask-restful Api    │
   └──────────┬───────────┘
     ┌────────┴─────────┐
     ▼                  ▼
 TaskListAPI         TaskAPI
 (列表/新建)         (读/改/删)
     │                  │
     └────────┬─────────┘
              ▼
     HTTPBasicAuth（沿用上游）
              │
              ▼
     Flask-SQLAlchemy / Task
              │
              ▼
            SQLite
```

上游的分层（路由 + Resource + 数据）与 Basic Auth 由 Miguel Grinberg 设计。本 fork 的改动：把内存列表替换为 SQLAlchemy 模型、引入应用工厂、修正 `done` 字段类型。
